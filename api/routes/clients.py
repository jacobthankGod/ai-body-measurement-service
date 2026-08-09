"""
Client Routes | Client Management
=================================
Handles client listing, details, updates, and management.
Clients are derived from measurements but can also be managed independently.
"""
from fastapi import APIRouter, HTTPException, Header, Depends, Query
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger("KORRA_CLIENTS")

router = APIRouter()

from api.services.database_service import DatabaseService


class ClientUpdateRequest(BaseModel):
    """Request to update client information"""
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    gender: Optional[str] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = None
    preferences: Optional[Dict[str, Any]] = None
    measurements_id: Optional[str] = None


async def get_current_user(
    x_api_key: str = Header(None),
    authorization: str = Header(None)
):
    """Dependency to validate authentication (API Key or Bearer Token)."""
    from middleware.subscription_check import validate_subscription
    
    # 1. API Key Auth
    if x_api_key:
        result = validate_subscription(x_api_key)
        if result.get('valid'):
            return {'api_key': x_api_key, 'user_id': result.get('user_id'), 'is_admin': result.get('is_admin', False)}

    # 2. Bearer Token Auth (Supabase JWT)
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ", 1)[1]
        from api.routes.auth import verify_supabase_token
        user = await verify_supabase_token(token)
        if user:
            return {'api_key': None, 'user_id': user.get('id'), 'is_admin': False}

    raise HTTPException(status_code=401, detail="Authentication required (API Key or Bearer Token)")


@router.get("/clients")
async def list_clients(
    limit: int = 20,
    offset: int = 0,
    search: Optional[str] = None,
    gender: Optional[str] = None,
    user: dict = Depends(get_current_user)
):
    """
    List all clients for the authenticated merchant.
    Clients are derived from measurements but can be enriched with additional data.
    
    Supports:
    - Pagination via limit and offset
    - Search by client name
    - Filter by gender
    """
    db_client = DatabaseService.get_client()
    if not db_client:
        raise HTTPException(status_code=500, detail="Database unavailable")

    user_id = user.get('user_id')
    if not user_id:
        raise HTTPException(status_code=401, detail="User not authenticated")

    try:
        # Query measurements to get unique clients
        query = db_client.table("measurements").select(
            "id, client_name, height, gender, body_shape, size_recommendation, "
            "created_at, user_id"
        ).eq("user_id", user_id)

        # Apply filters
        if search:
            query = query.ilike("client_name", f"%{search}%")
        if gender:
            query = query.eq("gender", gender.lower())

        # Get all matching measurements (for client aggregation)
        result = query.order("created_at", {"ascending": False}).execute()
        measurements = result.data or []

        # Aggregate by client_name to get unique clients
        clients_map = {}
        for m in measurements:
            name = m.get("client_name", "Unknown")
            if name not in clients_map:
                clients_map[name] = {
                    "name": name,
                    "gender": m.get("gender"),
                    "latest_height": m.get("height"),
                    "latest_body_shape": m.get("body_shape"),
                    "latest_size": m.get("size_recommendation"),
                    "scan_count": 0,
                    "first_scan": m.get("created_at"),
                    "last_scan": m.get("created_at"),
                    "measurement_ids": []
                }
            clients_map[name]["scan_count"] += 1
            clients_map[name]["measurement_ids"].append(m.get("id"))
            if m.get("created_at") and m.get("created_at") > clients_map[name]["last_scan"]:
                clients_map[name]["last_scan"] = m.get("created_at")

        # Convert to list and sort by last scan
        clients = list(clients_map.values())
        clients.sort(key=lambda x: x.get("last_scan", ""), reverse=True)

        # Apply pagination
        total_count = len(clients)
        paginated_clients = clients[offset:offset + limit]

        return {
            "status": True,
            "data": {
                "clients": paginated_clients,
                "count": len(paginated_clients),
                "total": total_count,
                "has_more": offset + limit < total_count
            }
        }
    except Exception as e:
        logger.error(f"Failed to list clients: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve clients")


@router.get("/clients/{client_name}")
async def get_client(
    client_name: str,
    user: dict = Depends(get_current_user)
):
    """
    Get a specific client by name with all their measurements.
    """
    db_client = DatabaseService.get_client()
    if not db_client:
        raise HTTPException(status_code=500, detail="Database unavailable")

    user_id = user.get('user_id')
    if not user_id:
        raise HTTPException(status_code=401, detail="User not authenticated")

    try:
        # Get all measurements for this client
        result = db_client.table("measurements").select("*").eq(
            "user_id", user_id
        ).ilike("client_name", client_name).order("created_at", {"ascending": False}).execute()

        measurements = result.data or []

        if not measurements:
            raise HTTPException(status_code=404, detail="Client not found")

        # Get the latest measurement for primary data
        latest = measurements[0]

        # Build client profile
        client_profile = {
            "name": client_name,
            "gender": latest.get("gender"),
            "email": latest.get("email"),
            "phone": latest.get("phone"),
            "notes": latest.get("notes"),
            "tags": latest.get("tags", []),
            "preferences": latest.get("preferences", {}),
            "measurements": measurements,
            "latest_measurement": latest,
            "scan_count": len(measurements),
            "first_scan": measurements[-1].get("created_at") if measurements else None,
            "last_scan": measurements[0].get("created_at") if measurements else None
        }

        return {
            "status": True,
            "data": client_profile
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get client: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve client")


@router.put("/clients/{client_name}")
async def update_client(
    client_name: str,
    payload: ClientUpdateRequest,
    user: dict = Depends(get_current_user)
):
    """
    Update client information.
    This updates all measurements for the specified client.
    """
    db_client = DatabaseService.get_client()
    if not db_client:
        raise HTTPException(status_code=500, detail="Database unavailable")

    user_id = user.get('user_id')
    if not user_id:
        raise HTTPException(status_code=401, detail="User not authenticated")

    try:
        # Check if client exists
        result = db_client.table("measurements").select("id").eq(
            "user_id", user_id
        ).ilike("client_name", client_name).execute()

        if not result.data:
            raise HTTPException(status_code=404, detail="Client not found")

        # Build update payload (only non-None fields)
        update_data = {}
        if payload.full_name is not None:
            update_data['client_name'] = payload.full_name
        if payload.email is not None:
            update_data['email'] = payload.email
        if payload.phone is not None:
            update_data['phone'] = payload.phone
        if payload.gender is not None:
            update_data['gender'] = payload.gender.lower()
        if payload.notes is not None:
            update_data['notes'] = payload.notes
        if payload.tags is not None:
            update_data['tags'] = payload.tags
        if payload.preferences is not None:
            update_data['preferences'] = payload.preferences

        if not update_data:
            raise HTTPException(status_code=400, detail="No fields to update")

        # Update all measurements for this client
        for m in result.data:
            db_client.table("measurements").update(update_data).eq("id", m["id"]).execute()

        return {
            "status": True,
            "message": f"Client '{client_name}' updated successfully",
            "data": {
                "name": payload.full_name or client_name,
                "updated_measurements": len(result.data)
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to update client: {e}")
        raise HTTPException(status_code=500, detail="Failed to update client")


@router.delete("/clients/{client_name}")
async def delete_client(
    client_name: str,
    user: dict = Depends(get_current_user)
):
    """
    Delete a client and all their measurements.
    This is a destructive operation - use with caution.
    """
    db_client = DatabaseService.get_client()
    if not db_client:
        raise HTTPException(status_code=500, detail="Database unavailable")

    user_id = user.get('user_id')
    if not user_id:
        raise HTTPException(status_code=401, detail="User not authenticated")

    try:
        # Get all measurements for this client
        result = db_client.table("measurements").select("id").eq(
            "user_id", user_id
        ).ilike("client_name", client_name).execute()

        if not result.data:
            raise HTTPException(status_code=404, detail="Client not found")

        # Delete all measurements for this client
        measurement_ids = [m["id"] for m in result.data]
        db_client.table("measurements").delete().in_("id", measurement_ids).execute()

        return {
            "status": True,
            "message": f"Client '{client_name}' and {len(measurement_ids)} measurements deleted",
            "data": {
                "name": client_name,
                "deleted_measurements": len(measurement_ids)
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete client: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete client")


@router.get("/clients/{client_name}/measurements")
async def get_client_measurements(
    client_name: str,
    limit: int = 20,
    offset: int = 0,
    user: dict = Depends(get_current_user)
):
    """
    Get all measurements for a specific client with pagination.
    """
    db_client = DatabaseService.get_client()
    if not db_client:
        raise HTTPException(status_code=500, detail="Database unavailable")

    user_id = user.get('user_id')
    if not user_id:
        raise HTTPException(status_code=401, detail="User not authenticated")

    try:
        # Get measurements for this client
        result = db_client.table("measurements").select("*").eq(
            "user_id", user_id
        ).ilike("client_name", client_name).order("created_at", {"ascending": False}).limit(limit).offset(offset).execute()

        measurements = result.data or []

        if not measurements:
            raise HTTPException(status_code=404, detail="Client not found")

        # Get total count
        count_result = db_client.table("measurements").select("id", count="exact").eq(
            "user_id", user_id
        ).ilike("client_name", client_name).execute()
        total_count = count_result.count if hasattr(count_result, 'count') else len(measurements)

        return {
            "status": True,
            "data": {
                "client_name": client_name,
                "measurements": measurements,
                "count": len(measurements),
                "total": total_count,
                "has_more": offset + limit < total_count
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get client measurements: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve client measurements")

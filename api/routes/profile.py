"""
Profile Routes | User Profile Management
========================================
Handles user profile view and update operations.
"""
from fastapi import APIRouter, HTTPException, Header, Depends
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging
import httpx
import os

logger = logging.getLogger("KORRA_PROFILE")

router = APIRouter()

from api.services.database_service import DatabaseService


class ProfileUpdateRequest(BaseModel):
    """Request to update user profile"""
    company_name: Optional[str] = None
    full_name: Optional[str] = None
    country_code: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    bio: Optional[str] = None
    logo_url: Optional[str] = None
    brand_color: Optional[str] = None
    selected_plan: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None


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


@router.get("/profile")
async def get_profile(user: dict = Depends(get_current_user)):
    """
    Get the authenticated user's profile.
    Returns profile data from the profiles table.
    """
    db_client = DatabaseService.get_client()
    if not db_client:
        raise HTTPException(status_code=500, detail="Database unavailable")

    user_id = user.get('user_id')
    if not user_id:
        raise HTTPException(status_code=401, detail="User not authenticated")

    try:
        result = db_client.table("profiles").select("*").eq("id", user_id).single().execute()

        if not result.data:
            # Return empty profile if none exists
            return {
                "status": True,
                "data": {
                    "id": user_id,
                    "company_name": None,
                    "full_name": None,
                    "country_code": None,
                    "phone": None,
                    "website": None,
                    "bio": None,
                    "logo_url": None,
                    "brand_color": None,
                    "selected_plan": "basic",
                    "credits": 0,
                    "settings": {},
                    "created_at": None
                }
            }

        profile = result.data

        # Remove sensitive fields
        profile.pop('email', None)

        return {
            "status": True,
            "data": profile
        }
    except Exception as e:
        logger.error(f"Failed to get profile: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve profile")


@router.put("/profile")
async def update_profile(
    payload: ProfileUpdateRequest,
    user: dict = Depends(get_current_user)
):
    """
    Update the authenticated user's profile.
    Only provided fields will be updated (partial update).
    """
    db_client = DatabaseService.get_client()
    if not db_client:
        raise HTTPException(status_code=500, detail="Database unavailable")

    user_id = user.get('user_id')
    if not user_id:
        raise HTTPException(status_code=401, detail="User not authenticated")

    # Build update payload (only non-None fields)
    update_data = {}
    if payload.company_name is not None:
        update_data['company_name'] = payload.company_name
    if payload.full_name is not None:
        update_data['full_name'] = payload.full_name
    if payload.country_code is not None:
        update_data['country_code'] = payload.country_code.upper()
    if payload.phone is not None:
        update_data['phone'] = payload.phone
    if payload.website is not None:
        update_data['website'] = payload.website
    if payload.bio is not None:
        update_data['bio'] = payload.bio
    if payload.logo_url is not None:
        update_data['logo_url'] = payload.logo_url
    if payload.brand_color is not None:
        update_data['brand_color'] = payload.brand_color
    if payload.selected_plan is not None:
        update_data['selected_plan'] = payload.selected_plan
    if payload.settings is not None:
        update_data['settings'] = payload.settings

    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")

    try:
        # Check if profile exists
        existing = db_client.table("profiles").select("id").eq("id", user_id).execute()

        if existing.data:
            # Update existing profile
            db_client.table("profiles").update(update_data).eq("id", user_id).execute()
        else:
            # Create new profile
            update_data['id'] = user_id
            db_client.table("profiles").insert(update_data).execute()

        # Fetch and return updated profile
        result = db_client.table("profiles").select("*").eq("id", user_id).single().execute()

        return {
            "status": True,
            "message": "Profile updated successfully",
            "data": result.data
        }
    except Exception as e:
        logger.error(f"Failed to update profile: {e}")
        raise HTTPException(status_code=500, detail="Failed to update profile")


@router.get("/profile/public/{user_id}")
async def get_public_profile(user_id: str):
    """
    Get public profile information for a user.
    Only returns non-sensitive fields.
    """
    db_client = DatabaseService.get_client()
    if not db_client:
        raise HTTPException(status_code=500, detail="Database unavailable")

    try:
        result = db_client.table("profiles").select(
            "id, company_name, full_name, country_code, logo_url, bio, website"
        ).eq("id", user_id).single().execute()

        if not result.data:
            raise HTTPException(status_code=404, detail="Profile not found")

        return {
            "status": True,
            "data": result.data
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get public profile: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve profile")

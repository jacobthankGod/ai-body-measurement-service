"""
Widget Routes | Widget Configuration Management
===============================================
Handles widget configuration persistence and retrieval.
"""
from fastapi import APIRouter, HTTPException, Header, Depends
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger("KORRA_WIDGET")

router = APIRouter()

from api.services.database_service import DatabaseService


class WidgetConfigRequest(BaseModel):
    """Request to update widget configuration"""
    # Branding
    primary_color: Optional[str] = None
    secondary_color: Optional[str] = None
    background_color: Optional[str] = None
    text_color: Optional[str] = None
    border_radius: Optional[int] = None
    
    # Content
    welcome_text: Optional[str] = None
    button_text: Optional[str] = None
    subtext: Optional[str] = None
    footer_text: Optional[str] = None
    
    # Logo
    logo_url: Optional[str] = None
    favicon_url: Optional[str] = None
    
    # Behavior
    require_payment: Optional[bool] = None
    require_height: Optional[bool] = None
    require_name: Optional[bool] = None
    require_email: Optional[bool] = None
    require_phone: Optional[bool] = None
    
    # Display
    show_3d_preview: Optional[bool] = None
    show_size_recommendation: Optional[bool] = None
    show_measurement_chart: Optional[bool] = None
    show_pdf_download: Optional[bool] = None
    
    # Advanced
    custom_css: Optional[str] = None
    custom_js: Optional[str] = None
    redirect_url: Optional[str] = None
    webhook_url: Optional[str] = None
    
    # Settings
    allowed_countries: Optional[list] = None
    blocked_countries: Optional[list] = None
    max_scans_per_user: Optional[int] = None
    scan_cooldown_minutes: Optional[int] = None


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


@router.get("/widget/config")
async def get_widget_config(user: dict = Depends(get_current_user)):
    """
    Get the widget configuration for the authenticated merchant.
    Returns default config if none exists.
    """
    db_client = DatabaseService.get_client()
    if not db_client:
        raise HTTPException(status_code=500, detail="Database unavailable")

    user_id = user.get('user_id')
    if not user_id:
        raise HTTPException(status_code=401, detail="User not authenticated")

    try:
        result = db_client.table("widget_configs").select("*").eq("merchant_id", user_id).single().execute()

        if not result.data:
            # Return default config
            return {
                "status": True,
                "data": {
                    "merchant_id": user_id,
                    "primary_color": "#3B82F6",
                    "secondary_color": "#10B981",
                    "background_color": "#FFFFFF",
                    "text_color": "#1F2937",
                    "border_radius": 8,
                    "welcome_text": "Get Measured with AI",
                    "button_text": "Start Scan",
                    "subtext": "Take 2 photos to get your precise body measurements",
                    "footer_text": "Powered by KORRA AI",
                    "logo_url": None,
                    "favicon_url": None,
                    "require_payment": False,
                    "require_height": True,
                    "require_name": True,
                    "require_email": False,
                    "require_phone": False,
                    "show_3d_preview": True,
                    "show_size_recommendation": True,
                    "show_measurement_chart": True,
                    "show_pdf_download": True,
                    "custom_css": None,
                    "custom_js": None,
                    "redirect_url": None,
                    "webhook_url": None,
                    "allowed_countries": [],
                    "blocked_countries": [],
                    "max_scans_per_user": 0,
                    "scan_cooldown_minutes": 0,
                    "created_at": None,
                    "updated_at": None
                }
            }

        return {
            "status": True,
            "data": result.data
        }
    except Exception as e:
        logger.error(f"Failed to get widget config: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve widget config")


@router.put("/widget/config")
async def update_widget_config(
    payload: WidgetConfigRequest,
    user: dict = Depends(get_current_user)
):
    """
    Update the widget configuration for the authenticated merchant.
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
    if payload.primary_color is not None:
        update_data['primary_color'] = payload.primary_color
    if payload.secondary_color is not None:
        update_data['secondary_color'] = payload.secondary_color
    if payload.background_color is not None:
        update_data['background_color'] = payload.background_color
    if payload.text_color is not None:
        update_data['text_color'] = payload.text_color
    if payload.border_radius is not None:
        update_data['border_radius'] = payload.border_radius
    if payload.welcome_text is not None:
        update_data['welcome_text'] = payload.welcome_text
    if payload.button_text is not None:
        update_data['button_text'] = payload.button_text
    if payload.subtext is not None:
        update_data['subtext'] = payload.subtext
    if payload.footer_text is not None:
        update_data['footer_text'] = payload.footer_text
    if payload.logo_url is not None:
        update_data['logo_url'] = payload.logo_url
    if payload.favicon_url is not None:
        update_data['favicon_url'] = payload.favicon_url
    if payload.require_payment is not None:
        update_data['require_payment'] = payload.require_payment
    if payload.require_height is not None:
        update_data['require_height'] = payload.require_height
    if payload.require_name is not None:
        update_data['require_name'] = payload.require_name
    if payload.require_email is not None:
        update_data['require_email'] = payload.require_email
    if payload.require_phone is not None:
        update_data['require_phone'] = payload.require_phone
    if payload.show_3d_preview is not None:
        update_data['show_3d_preview'] = payload.show_3d_preview
    if payload.show_size_recommendation is not None:
        update_data['show_size_recommendation'] = payload.show_size_recommendation
    if payload.show_measurement_chart is not None:
        update_data['show_measurement_chart'] = payload.show_measurement_chart
    if payload.show_pdf_download is not None:
        update_data['show_pdf_download'] = payload.show_pdf_download
    if payload.custom_css is not None:
        update_data['custom_css'] = payload.custom_css
    if payload.custom_js is not None:
        update_data['custom_js'] = payload.custom_js
    if payload.redirect_url is not None:
        update_data['redirect_url'] = payload.redirect_url
    if payload.webhook_url is not None:
        update_data['webhook_url'] = payload.webhook_url
    if payload.allowed_countries is not None:
        update_data['allowed_countries'] = payload.allowed_countries
    if payload.blocked_countries is not None:
        update_data['blocked_countries'] = payload.blocked_countries
    if payload.max_scans_per_user is not None:
        update_data['max_scans_per_user'] = payload.max_scans_per_user
    if payload.scan_cooldown_minutes is not None:
        update_data['scan_cooldown_minutes'] = payload.scan_cooldown_minutes

    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")

    try:
        # Check if config exists
        existing = db_client.table("widget_configs").select("id").eq("merchant_id", user_id).execute()

        if existing.data:
            # Update existing config
            db_client.table("widget_configs").update(update_data).eq("merchant_id", user_id).execute()
        else:
            # Create new config
            update_data['merchant_id'] = user_id
            db_client.table("widget_configs").insert(update_data).execute()

        # Fetch and return updated config
        result = db_client.table("widget_configs").select("*").eq("merchant_id", user_id).single().execute()

        return {
            "status": True,
            "message": "Widget config updated successfully",
            "data": result.data
        }
    except Exception as e:
        logger.error(f"Failed to update widget config: {e}")
        raise HTTPException(status_code=500, detail="Failed to update widget config")


@router.get("/widget/config/{merchant_id}")
async def get_public_widget_config(merchant_id: str):
    """
    Get public widget configuration for a merchant.
    This endpoint is public (no auth required) for widget loading.
    Only returns safe configuration fields.
    """
    db_client = DatabaseService.get_client()
    if not db_client:
        raise HTTPException(status_code=500, detail="Database unavailable")

    try:
        result = db_client.table("widget_configs").select(
            "merchant_id, primary_color, secondary_color, background_color, text_color, "
            "border_radius, welcome_text, button_text, subtext, footer_text, "
            "logo_url, favicon_url, require_payment, require_height, require_name, "
            "require_email, require_phone, show_3d_preview, show_size_recommendation, "
            "show_measurement_chart, show_pdf_download, custom_css"
        ).eq("merchant_id", merchant_id).single().execute()

        if not result.data:
            # Return default public config
            return {
                "status": True,
                "data": {
                    "merchant_id": merchant_id,
                    "primary_color": "#3B82F6",
                    "secondary_color": "#10B981",
                    "background_color": "#FFFFFF",
                    "text_color": "#1F2937",
                    "border_radius": 8,
                    "welcome_text": "Get Measured with AI",
                    "button_text": "Start Scan",
                    "subtext": "Take 2 photos to get your precise body measurements",
                    "footer_text": "Powered by KORRA AI",
                    "logo_url": None,
                    "favicon_url": None,
                    "require_payment": False,
                    "require_height": True,
                    "require_name": True,
                    "require_email": False,
                    "require_phone": False,
                    "show_3d_preview": True,
                    "show_size_recommendation": True,
                    "show_measurement_chart": True,
                    "show_pdf_download": True,
                    "custom_css": None
                }
            }

        return {
            "status": True,
            "data": result.data
        }
    except Exception as e:
        logger.error(f"Failed to get public widget config: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve widget config")

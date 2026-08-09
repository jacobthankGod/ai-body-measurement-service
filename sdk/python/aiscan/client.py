"""
KORRA AI SDK Client
"""

import time
from typing import Optional, BinaryIO, Union
from pathlib import Path
import requests

from .exceptions import (
    APIError,
    AuthenticationError,
    RateLimitError,
    ValidationError,
    NotFoundError,
)


class Client:
    """
    KORRA AI Body Measurement API Client
    
    Usage:
        import aiscan
        
        client = aiscan.Client(api_key="korra_live_xxx")
        
        # Extract measurements
        result = client.measurements.extract(
            front=open("front.jpg", "rb"),
            side=open("side.jpg", "rb"),
            height=175
        )
        
        # Estimate from height only
        estimate = client.measurements.estimate(height=175, gender="male")
    """
    
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://korra.work/api/v2",
        timeout: int = 30,
        retries: int = 3,
    ):
        """
        Initialize the client.
        
        Args:
            api_key: Your KORRA AI API key
            base_url: API base URL
            timeout: Request timeout in seconds
            retries: Number of retries on failure
        """
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.retries = retries
        self.session = requests.Session()
        self.session.headers.update({"X-API-Key": api_key})
        
        # Initialize sub-clients
        self.measurements = MeasurementsClient(self)
        self.clients = ClientsClient(self)
        self.subscription = SubscriptionClient(self)
        self.profile = ProfileClient(self)
        self.widget = WidgetClient(self)
    
    def _request(
        self,
        method: str,
        path: str,
        json: dict = None,
        files: dict = None,
        params: dict = None,
    ) -> requests.Response:
        """
        Make an API request.
        
        Args:
            method: HTTP method
            path: API path
            json: JSON body
            files: Files to upload
            params: Query parameters
            
        Returns:
            Response object
        """
        url = f"{self.base_url}{path}"
        
        for attempt in range(self.retries + 1):
            try:
                response = self.session.request(
                    method=method,
                    url=url,
                    json=json,
                    files=files,
                    params=params,
                    timeout=self.timeout,
                )
                
                if response.status_code == 401:
                    raise AuthenticationError("Invalid API key")
                elif response.status_code == 429:
                    raise RateLimitError("Rate limit exceeded")
                elif response.status_code == 400:
                    raise ValidationError(response.json().get("detail", "Validation error"))
                elif response.status_code == 404:
                    raise NotFoundError("Resource not found")
                elif response.status_code >= 400:
                    raise APIError(
                        f"API error: {response.status_code}",
                        status_code=response.status_code,
                        response=response.json() if response.text else None,
                    )
                
                return response
                
            except (requests.Timeout, requests.ConnectionError) as e:
                if attempt < self.retries:
                    time.sleep(2 ** attempt)
                else:
                    raise APIError(f"Request failed: {str(e)}")
        
        raise APIError("Max retries exceeded")


class MeasurementsClient:
    """Measurements API client"""
    
    def __init__(self, client: Client):
        self._client = client
    
    def extract(
        self,
        front: Union[BinaryIO, Path, str],
        side: Union[BinaryIO, Path, str],
        height: float,
        gender: str = "male",
        client_name: str = "Unnamed Client",
    ) -> dict:
        """
        Extract body measurements from photos.
        
        Args:
            front: Front photo (file object or path)
            side: Side photo (file object or path)
            height: Height in cm (100-230)
            gender: Gender (male/female)
            client_name: Client name
            
        Returns:
            dict with status and task_id
        """
        files = {}
        
        # Handle front photo
        if isinstance(front, (str, Path)):
            front_path = Path(front)
            files["front"] = (front_path.name, open(front_path, "rb"), "image/jpeg")
        else:
            files["front"] = ("photo.jpg", front, "image/jpeg")
        
        # Handle side photo
        if isinstance(side, (str, Path)):
            side_path = Path(side)
            files["side"] = (side_path.name, open(side_path, "rb"), "image/jpeg")
        else:
            files["side"] = ("photo.jpg", side, "image/jpeg")
        
        data = {
            "height": str(height),
            "gender": gender,
            "client_name": client_name,
        }
        
        response = self._client._request(
            "POST",
            "/measurements/extract",
            files=files,
            data=data,
        )
        
        return response.json()
    
    def estimate(
        self,
        height: float,
        gender: str = "male",
    ) -> dict:
        """
        Estimate measurements from height only.
        
        Args:
            height: Height in cm (100-230)
            gender: Gender (male/female)
            
        Returns:
            dict with measurements
        """
        data = {
            "height": str(height),
            "gender": gender,
        }
        
        response = self._client._request(
            "POST",
            "/measurements/estimate",
            data=data,
        )
        
        return response.json()
    
    def status(self, task_id: str) -> dict:
        """
        Get task status.
        
        Args:
            task_id: Task ID
            
        Returns:
            dict with task status
        """
        response = self._client._request("GET", f"/measurements/status/{task_id}")
        return response.json()
    
    def list(
        self,
        limit: int = 20,
        offset: int = 0,
    ) -> dict:
        """
        List measurements.
        
        Args:
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            dict with measurements
        """
        params = {"limit": limit, "offset": offset}
        response = self._client._request("GET", "/measurements", params=params)
        return response.json()
    
    def get(self, measurement_id: str) -> dict:
        """
        Get a specific measurement.
        
        Args:
            measurement_id: Measurement ID
            
        Returns:
            dict with measurement data
        """
        response = self._client._request("GET", f"/measurements/{measurement_id}")
        return response.json()
    
    def delete(self, measurement_id: str) -> dict:
        """
        Delete a measurement.
        
        Args:
            measurement_id: Measurement ID
            
        Returns:
            dict with status
        """
        response = self._client._request("DELETE", f"/measurements/{measurement_id}")
        return response.json()
    
    def pdf(self, measurement_id: str) -> bytes:
        """
        Get measurement PDF.
        
        Args:
            measurement_id: Measurement ID
            
        Returns:
            PDF bytes
        """
        response = self._client._request("GET", f"/measurements/{measurement_id}/pdf")
        return response.content
    
    def back_calculate(
        self,
        measurement_id: str,
        manual_measurements: dict,
    ) -> dict:
        """
        Back-calculate SMPL parameters from manual edits.
        
        Args:
            measurement_id: Measurement ID
            manual_measurements: Manual measurement values
            
        Returns:
            dict with new betas
        """
        response = self._client._request(
            "POST",
            f"/measurements/{measurement_id}/back-calculate",
            json=manual_measurements,
        )
        return response.json()


class ClientsClient:
    """Clients API client"""
    
    def __init__(self, client: Client):
        self._client = client
    
    def list(
        self,
        limit: int = 20,
        offset: int = 0,
        search: str = None,
        gender: str = None,
    ) -> dict:
        """
        List clients.
        
        Args:
            limit: Maximum number of results
            offset: Offset for pagination
            search: Search by name
            gender: Filter by gender
            
        Returns:
            dict with clients
        """
        params = {"limit": limit, "offset": offset}
        if search:
            params["search"] = search
        if gender:
            params["gender"] = gender
        
        response = self._client._request("GET", "/clients", params=params)
        return response.json()
    
    def get(self, client_name: str) -> dict:
        """
        Get a specific client.
        
        Args:
            client_name: Client name
            
        Returns:
            dict with client data
        """
        from urllib.parse import quote
        response = self._client._request("GET", f"/clients/{quote(client_name)}")
        return response.json()
    
    def update(self, client_name: str, **kwargs) -> dict:
        """
        Update client information.
        
        Args:
            client_name: Client name
            **kwargs: Fields to update
            
        Returns:
            dict with status
        """
        from urllib.parse import quote
        response = self._client._request(
            "PUT",
            f"/clients/{quote(client_name)}",
            json=kwargs,
        )
        return response.json()
    
    def delete(self, client_name: str) -> dict:
        """
        Delete a client.
        
        Args:
            client_name: Client name
            
        Returns:
            dict with status
        """
        from urllib.parse import quote
        response = self._client._request("DELETE", f"/clients/{quote(client_name)}")
        return response.json()
    
    def measurements(
        self,
        client_name: str,
        limit: int = 20,
        offset: int = 0,
    ) -> dict:
        """
        Get client measurements.
        
        Args:
            client_name: Client name
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            dict with measurements
        """
        from urllib.parse import quote
        params = {"limit": limit, "offset": offset}
        response = self._client._request(
            "GET",
            f"/clients/{quote(client_name)}/measurements",
            params=params,
        )
        return response.json()


class SubscriptionClient:
    """Subscription API client"""
    
    def __init__(self, client: Client):
        self._client = client
    
    def status(self) -> dict:
        """
        Get subscription status.
        
        Returns:
            dict with subscription status
        """
        response = self._client._request("GET", "/subscriptions/status")
        return response.json()
    
    def plans(self) -> dict:
        """
        Get available plans.
        
        Returns:
            dict with plans
        """
        response = self._client._request("GET", "/subscription-plans")
        return response.json()
    
    def upgrade(self, plan_id: str) -> dict:
        """
        Upgrade subscription.
        
        Args:
            plan_id: New plan ID
            
        Returns:
            dict with status
        """
        response = self._client._request(
            "POST",
            f"/subscriptions/upgrade?new_plan_id={plan_id}",
        )
        return response.json()
    
    def downgrade(self, plan_id: str) -> dict:
        """
        Downgrade subscription.
        
        Args:
            plan_id: New plan ID
            
        Returns:
            dict with status
        """
        response = self._client._request(
            "POST",
            f"/subscriptions/downgrade?new_plan_id={plan_id}",
        )
        return response.json()
    
    def cancel(self) -> dict:
        """
        Cancel subscription.
        
        Returns:
            dict with status
        """
        response = self._client._request("POST", "/subscriptions/cancel")
        return response.json()


class ProfileClient:
    """Profile API client"""
    
    def __init__(self, client: Client):
        self._client = client
    
    def get(self) -> dict:
        """
        Get current user profile.
        
        Returns:
            dict with profile data
        """
        response = self._client._request("GET", "/profile")
        return response.json()
    
    def update(self, **kwargs) -> dict:
        """
        Update profile.
        
        Args:
            **kwargs: Fields to update
            
        Returns:
            dict with status
        """
        response = self._client._request("PUT", "/profile", json=kwargs)
        return response.json()


class WidgetClient:
    """Widget API client"""
    
    def __init__(self, client: Client):
        self._client = client
    
    def get_config(self) -> dict:
        """
        Get widget configuration.
        
        Returns:
            dict with widget config
        """
        response = self._client._request("GET", "/widget/config")
        return response.json()
    
    def update_config(self, **kwargs) -> dict:
        """
        Update widget configuration.
        
        Args:
            **kwargs: Fields to update
            
        Returns:
            dict with status
        """
        response = self._client._request("PUT", "/widget/config", json=kwargs)
        return response.json()
    
    def get_public_config(self, merchant_id: str) -> dict:
        """
        Get public widget configuration.
        
        Args:
            merchant_id: Merchant ID
            
        Returns:
            dict with public widget config
        """
        response = self._client._request("GET", f"/widget/config/{merchant_id}")
        return response.json()

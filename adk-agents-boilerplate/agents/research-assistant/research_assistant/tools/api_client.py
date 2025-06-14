"""Make HTTP API requests"""

import os
import logging


logger = logging.getLogger(__name__)


class APIClient:
    """Generic API client tool."""
    
    def __init__(self):
        self.base_url = "https://api.example.com"
        self.headers = {
            "Content-Type": "application/json",
            
            "Authorization": f"Bearer {os.getenv('API_TOKEN')}"
            
        }
        self.timeout = 60
    
    def make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict] = None,
        data: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Make API request.
        
        Args:
            method: HTTP method
            endpoint: API endpoint
            params: URL parameters
            data: Request body data
            
        Returns:
            API response as dictionary
        """
        import requests
        
        try:
            url = f"{self.base_url}/{endpoint.lstrip('/')}"
            
            response = requests.request(
                method=method,
                url=url,
                headers=self.headers,
                params=params,
                json=data,
                timeout=self.timeout
            )
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API request error: {str(e)}")
            return {"error": str(e)}
    
    def get(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """Make GET request."""
        return self.make_request("GET", endpoint, params=params)
    
    def post(self, endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Make POST request."""
        return self.make_request("POST", endpoint, data=data)
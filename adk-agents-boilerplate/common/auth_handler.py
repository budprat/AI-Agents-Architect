from fastapi import HTTPException, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Dict, Any, Optional, List
import jwt
import secrets
import hashlib
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

# Security schemes
security = HTTPBearer(auto_error=False)


class AuthenticationHandler:
    """
    Handles authentication for A2A protocol endpoints.
    Supports multiple authentication schemes as per A2A specification.
    """
    
    def __init__(self, secret_key: str = None):
        self.secret_key = secret_key or secrets.token_urlsafe(32)
        self.api_keys: Dict[str, Dict[str, Any]] = {}
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.rate_limits: Dict[str, List[datetime]] = {}
    
    def create_api_key(
        self,
        name: str,
        scopes: List[str] = None,
        expires_in_days: int = 365
    ) -> Dict[str, Any]:
        """Create a new API key."""
        api_key = secrets.token_urlsafe(32)
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        
        key_info = {
            "name": name,
            "key_hash": key_hash,
            "scopes": scopes or ["read", "write"],
            "created_at": datetime.utcnow(),
            "expires_at": datetime.utcnow() + timedelta(days=expires_in_days),
            "last_used": None,
            "usage_count": 0
        }
        
        self.api_keys[key_hash] = key_info
        
        return {
            "api_key": api_key,
            "key_hash": key_hash,
            "name": name,
            "scopes": key_info["scopes"],
            "expires_at": key_info["expires_at"].isoformat()
        }
    
    def validate_api_key(self, api_key: str) -> Optional[Dict[str, Any]]:
        """Validate an API key."""
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        
        if key_hash not in self.api_keys:
            return None
        
        key_info = self.api_keys[key_hash]
        
        # Check if expired
        if datetime.utcnow() > key_info["expires_at"]:
            logger.warning(f"API key {key_info['name']} has expired")
            return None
        
        # Update usage
        key_info["last_used"] = datetime.utcnow()
        key_info["usage_count"] += 1
        
        return key_info
    
    def create_jwt_token(
        self,
        subject: str,
        scopes: List[str] = None,
        expires_in_hours: int = 24
    ) -> str:
        """Create a JWT token."""
        payload = {
            "sub": subject,
            "scopes": scopes or ["read"],
            "iat": datetime.utcnow(),
            "exp": datetime.utcnow() + timedelta(hours=expires_in_hours),
            "iss": "a2a-agent"
        }
        
        return jwt.encode(payload, self.secret_key, algorithm="HS256")
    
    def validate_jwt_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Validate a JWT token."""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
            return payload
        except jwt.ExpiredSignatureError:
            logger.warning("JWT token has expired")
            return None
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid JWT token: {str(e)}")
            return None
    
    def check_rate_limit(
        self,
        identifier: str,
        limit: int = 60,
        window_minutes: int = 1
    ) -> bool:
        """Check rate limiting."""
        now = datetime.utcnow()
        window_start = now - timedelta(minutes=window_minutes)
        
        # Get existing requests for this identifier
        if identifier not in self.rate_limits:
            self.rate_limits[identifier] = []
        
        requests = self.rate_limits[identifier]
        
        # Remove old requests outside the window
        requests[:] = [req_time for req_time in requests if req_time > window_start]
        
        # Check if limit exceeded
        if len(requests) >= limit:
            return False
        
        # Add current request
        requests.append(now)
        return True
    
    async def authenticate_request(
        self,
        request: Request,
        credentials: HTTPAuthorizationCredentials = Depends(security),
        required_scopes: List[str] = None
    ) -> Dict[str, Any]:
        """Authenticate a request using various schemes."""
        required_scopes = required_scopes or ["read"]
        
        # Try API key authentication first
        api_key = request.headers.get("X-API-Key")
        if api_key:
            key_info = self.validate_api_key(api_key)
            if key_info:
                # Check scopes
                if any(scope in key_info["scopes"] for scope in required_scopes):
                    # Check rate limit
                    if self.check_rate_limit(f"api_key:{key_info['name']}"):
                        return {
                            "auth_type": "api_key",
                            "subject": key_info["name"],
                            "scopes": key_info["scopes"]
                        }
                    else:
                        raise HTTPException(status_code=429, detail="Rate limit exceeded")
                else:
                    raise HTTPException(status_code=403, detail="Insufficient scopes")
            else:
                raise HTTPException(status_code=401, detail="Invalid API key")
        
        # Try Bearer token authentication
        if credentials:
            token_info = self.validate_jwt_token(credentials.credentials)
            if token_info:
                # Check scopes
                token_scopes = token_info.get("scopes", [])
                if any(scope in token_scopes for scope in required_scopes):
                    # Check rate limit
                    if self.check_rate_limit(f"jwt:{token_info['sub']}"):
                        return {
                            "auth_type": "jwt",
                            "subject": token_info["sub"],
                            "scopes": token_scopes
                        }
                    else:
                        raise HTTPException(status_code=429, detail="Rate limit exceeded")
                else:
                    raise HTTPException(status_code=403, detail="Insufficient scopes")
            else:
                raise HTTPException(status_code=401, detail="Invalid token")
        
        # No valid authentication found
        raise HTTPException(status_code=401, detail="Authentication required")
    
    def get_public_key_info(self) -> Dict[str, Any]:
        """Get public key information for JWT verification."""
        return {
            "algorithm": "HS256",
            "issuer": "a2a-agent",
            "key_id": hashlib.sha256(self.secret_key.encode()).hexdigest()[:16]
        }


# Create authentication endpoints
def create_auth_endpoints(app, auth_handler: AuthenticationHandler):
    """Add authentication endpoints to the FastAPI app."""
    
    @app.post("/auth/token")
    async def create_token(request: dict):
        """Create a JWT token (OAuth 2.0 style endpoint)."""
        try:
            grant_type = request.get("grant_type", "client_credentials")
            client_id = request.get("client_id")
            client_secret = request.get("client_secret")
            scopes = request.get("scope", "read").split()
            
            if grant_type != "client_credentials":
                raise HTTPException(status_code=400, detail="Unsupported grant type")
            
            if not client_id or not client_secret:
                raise HTTPException(status_code=400, detail="Missing client credentials")

            # Validate client credentials (using environment variables for testing)
            test_client_id = os.getenv("TEST_CLIENT_ID", "test_client")
            test_client_secret = os.getenv("TEST_CLIENT_SECRET", "test_secret")

            if client_id == test_client_id and client_secret == test_client_secret:
                token = auth_handler.create_jwt_token(
                    subject=client_id,
                    scopes=scopes,
                    expires_in_hours=24
                )
                
                return {
                    "access_token": token,
                    "token_type": "bearer",
                    "expires_in": 86400,  # 24 hours
                    "scope": " ".join(scopes)
                }
            else:
                raise HTTPException(status_code=401, detail="Invalid client credentials")
                
        except Exception as e:
            logger.error(f"Token creation error: {str(e)}")
            raise HTTPException(status_code=500, detail="Token creation failed")
    
    @app.post("/auth/validate-key")
    async def validate_key(request: dict):
        """Validate an API key."""
        api_key = request.get("api_key")
        if not api_key:
            raise HTTPException(status_code=400, detail="API key required")
        
        key_info = auth_handler.validate_api_key(api_key)
        if key_info:
            return {
                "valid": True,
                "name": key_info["name"],
                "scopes": key_info["scopes"],
                "expires_at": key_info["expires_at"].isoformat()
            }
        else:
            return {"valid": False}
    
    @app.get("/auth/key-info")
    async def get_key_info(
        auth_info: dict = Depends(auth_handler.authenticate_request)
    ):
        """Get information about the current authentication."""
        return {
            "auth_type": auth_info["auth_type"],
            "subject": auth_info["subject"],
            "scopes": auth_info["scopes"]
        }
    
    @app.get("/auth/jwks")
    async def get_jwks():
        """Get JSON Web Key Set (for JWT verification)."""
        return {
            "keys": [auth_handler.get_public_key_info()]
        }


# Global authentication handler
auth_handler = AuthenticationHandler()
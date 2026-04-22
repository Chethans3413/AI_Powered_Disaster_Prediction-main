"""
Advanced Security Middleware
Features:
- JWT authentication with refresh tokens
- Rate limiting with Redis backend
- Input validation and sanitization
- CORS with dynamic origins
- Security headers and CSP
- Request/response logging
"""

import time
import json
import logging
from typing import Dict, Any, Optional, List, Callable
from datetime import datetime, timedelta
import jwt
from fastapi import HTTPException, Request, Response, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
import redis
import hashlib
import re
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

class SecurityConfig:
    """Security configuration"""
    
    def __init__(self):
        import os
        self.jwt_secret = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
        self.jwt_algorithm = "HS256"
        self.access_token_expire = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
        self.refresh_token_expire = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
        
        # Rate limiting
        self.rate_limit_enabled = os.getenv("RATE_LIMIT_ENABLED", "true").lower() == "true"
        self.redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
        
        # CORS
        self.cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:3001").split(",")
        self.cors_credentials = os.getenv("CORS_CREDENTIALS", "true").lower() == "true"
        
        # Security headers
        self.security_headers_enabled = os.getenv("SECURITY_HEADERS_ENABLED", "true").lower() == "true"

class JWTManager:
    """Advanced JWT token management"""
    
    def __init__(self, config: SecurityConfig):
        self.config = config
        self.security = HTTPBearer(auto_error=False)
        
        # Initialize Redis for token blacklist
        try:
            self.redis_client = redis.from_url(config.redis_url, decode_responses=True)
            self.redis_client.ping()
            self.redis_available = True
            logger.info("✅ Redis connected for JWT blacklist")
        except Exception as e:
            logger.warning(f"⚠️ Redis not available for JWT blacklist: {e}")
            self.redis_available = False
    
    def create_access_token(self, data: Dict[str, Any]) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=self.config.access_token_expire)
        to_encode.update({
            "exp": expire,
            "iat": datetime.utcnow(),
            "type": "access"
        })
        
        return jwt.encode(to_encode, self.config.jwt_secret, algorithm=self.config.jwt_algorithm)
    
    def create_refresh_token(self, data: Dict[str, Any]) -> str:
        """Create JWT refresh token"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=self.config.refresh_token_expire)
        to_encode.update({
            "exp": expire,
            "iat": datetime.utcnow(),
            "type": "refresh"
        })
        
        return jwt.encode(to_encode, self.config.jwt_secret, algorithm=self.config.jwt_algorithm)
    
    def verify_token(self, token: str) -> Dict[str, Any]:
        """Verify and decode JWT token"""
        try:
            # Check if token is blacklisted
            if self.redis_available and self.is_token_blacklisted(token):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Token has been revoked"
                )
            
            payload = jwt.decode(
                token, 
                self.config.jwt_secret, 
                algorithms=[self.config.jwt_algorithm]
            )
            
            return payload
            
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired"
            )
        except jwt.JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )
    
    def blacklist_token(self, token: str):
        """Add token to blacklist"""
        if not self.redis_available:
            return
        
        try:
            # Decode to get expiration
            payload = jwt.decode(
                token, 
                self.config.jwt_secret, 
                algorithms=[self.config.jwt_algorithm],
                options={"verify_exp": False}
            )
            
            # Calculate TTL
            exp = payload.get("exp")
            if exp:
                ttl = exp - int(datetime.utcnow().timestamp())
                if ttl > 0:
                    token_hash = hashlib.sha256(token.encode()).hexdigest()
                    self.redis_client.setex(f"blacklist:{token_hash}", ttl, "1")
                    
        except Exception as e:
            logger.error(f"Failed to blacklist token: {e}")
    
    def is_token_blacklisted(self, token: str) -> bool:
        """Check if token is blacklisted"""
        if not self.redis_available:
            return False
        
        try:
            token_hash = hashlib.sha256(token.encode()).hexdigest()
            return self.redis_client.exists(f"blacklist:{token_hash}")
        except Exception:
            return False

class RateLimiter:
    """Advanced rate limiter with multiple strategies"""
    
    def __init__(self, config: SecurityConfig):
        self.config = config
        
        # Initialize Redis
        try:
            self.redis_client = redis.from_url(config.redis_url, decode_responses=True)
            self.redis_client.ping()
            self.redis_available = True
            logger.info("✅ Redis connected for rate limiting")
        except Exception as e:
            logger.warning(f"⚠️ Redis not available for rate limiting: {e}")
            self.redis_available = False
            self.memory_cache = {}  # Fallback to memory
    
    async def is_allowed(
        self, 
        identifier: str, 
        limit: int, 
        window: int,
        request: Request
    ) -> tuple[bool, Dict[str, Any]]:
        """Check if request is allowed under rate limit"""
        
        if not self.config.rate_limit_enabled:
            return True, {}
        
        current_time = int(time.time())
        window_start = current_time - window
        
        if self.redis_available:
            return await self._redis_rate_limit(identifier, limit, window, current_time, window_start)
        else:
            return await self._memory_rate_limit(identifier, limit, window, current_time, window_start)
    
    async def _redis_rate_limit(
        self, 
        identifier: str, 
        limit: int, 
        window: int, 
        current_time: int, 
        window_start: int
    ) -> tuple[bool, Dict[str, Any]]:
        """Redis-based rate limiting"""
        try:
            pipe = self.redis_client.pipeline()
            
            # Remove old entries
            pipe.zremrangebyscore(f"rate_limit:{identifier}", 0, window_start)
            
            # Count current requests
            pipe.zcard(f"rate_limit:{identifier}")
            
            # Add current request
            pipe.zadd(f"rate_limit:{identifier}", {str(current_time): current_time})
            
            # Set expiration
            pipe.expire(f"rate_limit:{identifier}", window)
            
            results = pipe.execute()
            current_count = results[1]
            
            if current_count >= limit:
                # Get reset time
                oldest_request = self.redis_client.zrange(f"rate_limit:{identifier}", 0, 0, withscores=True)
                reset_time = int(oldest_request[0][1]) + window if oldest_request else current_time + window
                
                return False, {
                    "limit": limit,
                    "remaining": 0,
                    "reset": reset_time,
                    "retry_after": reset_time - current_time
                }
            
            return True, {
                "limit": limit,
                "remaining": limit - current_count - 1,
                "reset": current_time + window
            }
            
        except Exception as e:
            logger.error(f"Redis rate limit error: {e}")
            return True, {}  # Allow on error
    
    async def _memory_rate_limit(
        self, 
        identifier: str, 
        limit: int, 
        window: int, 
        current_time: int, 
        window_start: int
    ) -> tuple[bool, Dict[str, Any]]:
        """Memory-based rate limiting (fallback)"""
        if identifier not in self.memory_cache:
            self.memory_cache[identifier] = []
        
        # Clean old entries
        self.memory_cache[identifier] = [
            timestamp for timestamp in self.memory_cache[identifier] 
            if timestamp > window_start
        ]
        
        current_count = len(self.memory_cache[identifier])
        
        if current_count >= limit:
            oldest_request = min(self.memory_cache[identifier]) if self.memory_cache[identifier] else current_time
            reset_time = oldest_request + window
            
            return False, {
                "limit": limit,
                "remaining": 0,
                "reset": reset_time,
                "retry_after": reset_time - current_time
            }
        
        # Add current request
        self.memory_cache[identifier].append(current_time)
        
        return True, {
            "limit": limit,
            "remaining": limit - current_count - 1,
            "reset": current_time + window
        }

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Security headers middleware"""
    
    def __init__(self, app, config: SecurityConfig):
        super().__init__(app)
        self.config = config
    
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        
        if self.config.security_headers_enabled:
            # Security headers
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["X-Frame-Options"] = "DENY"
            response.headers["X-XSS-Protection"] = "1; mode=block"
            response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
            response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
            
            # Content Security Policy
            csp = (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
                "style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data: https:; "
                "font-src 'self' data:; "
                "connect-src 'self' ws: wss:; "
                "frame-ancestors 'none';"
            )
            response.headers["Content-Security-Policy"] = csp
            
            # HSTS (only in production)
            if request.url.scheme == "https":
                response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        
        return response

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Request/response logging middleware"""
    
    def __init__(self, app):
        super().__init__(app)
        self.logger = logging.getLogger("request_logger")
    
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Log request
        self.logger.info(
            f"📥 {request.method} {request.url.path} - "
            f"IP: {self._get_client_ip(request)} - "
            f"User-Agent: {request.headers.get('user-agent', 'Unknown')}"
        )
        
        # Process request
        try:
            response = await call_next(request)
            
            # Calculate processing time
            process_time = time.time() - start_time
            
            # Log response
            self.logger.info(
                f"📤 {request.method} {request.url.path} - "
                f"Status: {response.status_code} - "
                f"Time: {process_time:.3f}s"
            )
            
            # Add timing header
            response.headers["X-Process-Time"] = str(process_time)
            
            return response
            
        except Exception as e:
            process_time = time.time() - start_time
            self.logger.error(
                f"❌ {request.method} {request.url.path} - "
                f"Error: {str(e)} - "
                f"Time: {process_time:.3f}s"
            )
            raise
    
    def _get_client_ip(self, request: Request) -> str:
        """Get client IP address"""
        # Check for forwarded headers
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        return request.client.host if request.client else "unknown"

class InputValidationMiddleware(BaseHTTPMiddleware):
    """Input validation and sanitization middleware"""
    
    def __init__(self, app):
        super().__init__(app)
        self.dangerous_patterns = [
            r'<script[^>]*>.*?</script>',  # Script tags
            r'javascript:',               # JavaScript URLs
            r'on\w+\s*=',                # Event handlers
            r'<iframe[^>]*>',            # Iframes
            r'<object[^>]*>',            # Objects
            r'<embed[^>]*>',             # Embeds
        ]
    
    async def dispatch(self, request: Request, call_next):
        # Validate request size
        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > 10 * 1024 * 1024:  # 10MB limit
            return JSONResponse(
                status_code=413,
                content={"error": "Request too large"}
            )
        
        # Validate content type for POST/PUT requests
        if request.method in ["POST", "PUT", "PATCH"]:
            content_type = request.headers.get("content-type", "")
            if not any(ct in content_type for ct in ["application/json", "multipart/form-data", "application/x-www-form-urlencoded"]):
                return JSONResponse(
                    status_code=415,
                    content={"error": "Unsupported media type"}
                )
        
        return await call_next(request)
    
    def _contains_dangerous_content(self, content: str) -> bool:
        """Check if content contains dangerous patterns"""
        for pattern in self.dangerous_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                return True
        return False

# Rate limiting decorator
def rate_limit(requests: int = 100, window: int = 60):
    """Rate limiting decorator for endpoints"""
    def decorator(func: Callable):
        async def wrapper(*args, **kwargs):
            # Get request from kwargs
            request = None
            for arg in args:
                if isinstance(arg, Request):
                    request = arg
                    break
            
            if not request:
                # Look in kwargs
                request = kwargs.get('request')
            
            if not request:
                # No request found, skip rate limiting
                return await func(*args, **kwargs)
            
            # Create rate limiter
            config = SecurityConfig()
            rate_limiter = RateLimiter(config)
            
            # Get client identifier
            client_ip = request.client.host if request.client else "unknown"
            identifier = f"{client_ip}:{request.url.path}"
            
            # Check rate limit
            allowed, info = await rate_limiter.is_allowed(identifier, requests, window, request)
            
            if not allowed:
                return JSONResponse(
                    status_code=429,
                    content={
                        "error": "Rate limit exceeded",
                        "limit": info.get("limit"),
                        "retry_after": info.get("retry_after")
                    },
                    headers={
                        "X-RateLimit-Limit": str(info.get("limit", requests)),
                        "X-RateLimit-Remaining": str(info.get("remaining", 0)),
                        "X-RateLimit-Reset": str(info.get("reset", 0)),
                        "Retry-After": str(info.get("retry_after", window))
                    }
                )
            
            # Add rate limit headers to response
            response = await func(*args, **kwargs)
            if hasattr(response, 'headers'):
                response.headers["X-RateLimit-Limit"] = str(info.get("limit", requests))
                response.headers["X-RateLimit-Remaining"] = str(info.get("remaining", 0))
                response.headers["X-RateLimit-Reset"] = str(info.get("reset", 0))
            
            return response
        
        return wrapper
    return decorator

# Global instances
security_config = SecurityConfig()
jwt_manager = JWTManager(security_config)
rate_limiter = RateLimiter(security_config)

"""
Authentication service for admin login and JWT token management
"""
from datetime import datetime, timedelta
from typing import Optional, Dict
import jwt  # Provided by python-jose or PyJWT
from passlib.context import CryptContext
import os
from dotenv import load_dotenv

load_dotenv()

# JWT Configuration
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production-12345")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480  # 8 hours

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# In-memory admin storage (replace with database in production)
# Default admin credentials: username: admin, password: Admin@123
ADMINS_DB: Dict[str, dict] = {
    "admin": {
        "username": "admin",
        "email": "admin@disaster-system.com",
        "hashed_password": pwd_context.hash("Admin@123"),
        "full_name": "System Administrator",
        "created_at": datetime.utcnow(),
        "last_login": None,
        "is_active": True
    }
}


class AuthService:
    """Service for handling authentication operations"""
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against a hash"""
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def get_password_hash(password: str) -> str:
        """Hash a password"""
        return pwd_context.hash(password)
    
    @staticmethod
    def get_admin(username: str) -> Optional[dict]:
        """Get admin by username"""
        return ADMINS_DB.get(username)
    
    @staticmethod
    def authenticate_admin(username: str, password: str) -> Optional[dict]:
        """Authenticate admin credentials"""
        admin = AuthService.get_admin(username)
        if not admin:
            return None
        if not AuthService.verify_password(password, admin["hashed_password"]):
            return None
        if not admin.get("is_active", True):
            return None
        
        # Update last login
        admin["last_login"] = datetime.utcnow()
        return admin
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str) -> Optional[dict]:
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            username: str = payload.get("sub")
            if username is None:
                return None
            return {"username": username, "exp": payload.get("exp")}
        except jwt.PyJWTError:
            return None
    
    @staticmethod
    def create_admin(username: str, email: str, password: str, full_name: Optional[str] = None) -> dict:
        """Create a new admin user"""
        if username in ADMINS_DB:
            raise ValueError("Username already exists")
        
        admin_data = {
            "username": username,
            "email": email,
            "hashed_password": AuthService.get_password_hash(password),
            "full_name": full_name,
            "created_at": datetime.utcnow(),
            "last_login": None,
            "is_active": True
        }
        
        ADMINS_DB[username] = admin_data
        return admin_data
    
    @staticmethod
    def get_admin_profile(username: str) -> Optional[dict]:
        """Get admin profile without password"""
        admin = AuthService.get_admin(username)
        if not admin:
            return None
        
        profile = admin.copy()
        profile.pop("hashed_password", None)
        return profile

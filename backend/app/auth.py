import os
import secrets
import logging
from datetime import datetime, timedelta
from typing import Optional, List
from fastapi import Depends, HTTPException, status, Request, Response
from fastapi.security import APIKeyCookie
import jwt
from jwt.exceptions import PyJWTError as JWTError
import bcrypt
from passlib.context import CryptContext # keep for types if needed, but we don't need it. We will remove it.
from sqlalchemy.orm import Session
from .database import get_db
from . import models, schemas

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("auth")

# Password context for hashing
# Direct bcrypt usage, no pwd_context needed

# Security configuration
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 12  # 12 hours session duration

# SECURE SECRET RESOLUTION
# Rule: Environment -> Local File -> Ephemeral random token (warn user)
def get_jwt_secret() -> str:
    # 1. Environment Variable
    secret = os.getenv("JWT_SECRET_KEY")
    if secret:
        return secret
        
    # 2. Local File Query
    secret_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../jwt_secret.txt")
    if os.path.exists(secret_file_path):
        try:
            with open(secret_file_path, "r") as f:
                secret = f.read().strip()
                if secret:
                    return secret
        except Exception as e:
            logger.error(f"Error reading jwt_secret.txt: {e}")

    # 3. Ephemeral Secret (Fallback)
    logger.warning("Generating ephemeral JWT secret. Session will invalidate on server restart!")
    ephemeral_secret = secrets.token_hex(32)
    # Attempt to write it to local file so it is persistent between restarts if environment doesn't set it
    try:
        with open(secret_file_path, "w") as f:
            f.write(ephemeral_secret)
        logger.info(f"Successfully persisted ephemeral JWT secret to {secret_file_path}")
        return ephemeral_secret
    except Exception as e:
        logger.warning(f"Could not persist ephemeral secret: {e}. Session keys are ephemeral.")
        return ephemeral_secret

SECRET_KEY = get_jwt_secret()

# Password hashing utilities using direct bcrypt
def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception:
        return False

def get_password_hash(password: str) -> str:
    # Validate password strength: minimum 8 characters
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long.")
    # bcrypt limits password to 72 bytes
    if len(password.encode('utf-8')) > 72:
        raise ValueError("Password cannot exceed 72 bytes.")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

# JWT token generation
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# Cookie name following __Host- or __Secure- naming convention if secure, fallback to token
COOKIE_NAME = "session_token"

# Retrieve cookie
oauth2_scheme = APIKeyCookie(name=COOKIE_NAME, auto_error=False)

def get_current_user(
    request: Request,
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> models.User:
    
    # Try fetching from Authorization header first, fallback to Cookie
    if not token:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    if not token:
        raise credentials_exception

    try:
        # Explicitly verify with signature validation, rejecting 'none' algorithm
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = schemas.TokenData(username=username, role=payload.get("role"))
    except JWTError:
        raise credentials_exception
        
    user = db.query(models.User).filter(models.User.username == token_data.username).first()
    if user is None:
        raise credentials_exception
        
    return user

# Helper to verify roles
class RoleChecker:
    def __init__(self, allowed_roles: List[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: models.User = Depends(get_current_user)):
        if current_user.role not in self.allowed_roles:
            logger.warning(f"Access denied for user {current_user.username} with role {current_user.role}. Allowed: {self.allowed_roles}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource"
            )
        return current_user

# Predefined checkers
require_admin = RoleChecker(["administrator"])
require_editor = RoleChecker(["administrator", "editor"])
require_viewer = RoleChecker(["administrator", "editor", "viewer"])

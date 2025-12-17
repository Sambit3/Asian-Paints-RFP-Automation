"""
Complete JWT Authentication for RFP Automation System
Enhanced with refresh tokens, user management, and production-ready features
"""

import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from fastapi import APIRouter, Request, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
import jwt
from passlib.context import CryptContext

from database import get_db
from models import User, log_activity

# ============================================================================
# CONFIGURATION
# ============================================================================

# Get JWT secret from environment
SECRET_KEY = os.environ.get("JWT_SECRET", "dev_secret_change_this_in_production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 8  # 8 hours
REFRESH_TOKEN_EXPIRE_DAYS = 30  # 30 days for refresh tokens

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)

# Router
router = APIRouter(prefix="/auth", tags=["Authentication"])


# ============================================================================
# PASSWORD UTILITIES
# ============================================================================

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a hashed password"""
    try:
        # Safe truncation for bcrypt (72 byte limit)
        if len(plain_password.encode("utf-8")) > 72:
            plain_password = plain_password[:72]
        return pwd_context.verify(plain_password, hashed_password)
    except Exception as e:
        print(f"Password verification error: {e}")
        return False

def get_password_hash(password: str) -> str:
    """Hash a password for storage"""
    return pwd_context.hash(password)


# ============================================================================
# JWT TOKEN FUNCTIONS
# ============================================================================

def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a JWT access token
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    })
    
    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return token if isinstance(token, str) else token.decode("utf-8")

def create_refresh_token(data: Dict[str, Any]) -> str:
    """
    Create a JWT refresh token (long-lived)
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"
    })
    
    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return token if isinstance(token, str) else token.decode("utf-8")

def verify_token(token: str) -> Dict[str, Any]:
    """
    Verify and decode a JWT token
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except jwt.JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}"
        )


# ============================================================================
# AUTHENTICATION DEPENDENCIES
# ============================================================================

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """
    Dependency to get current authenticated user from token
    
    Returns None if no token provided (for optional auth endpoints)
    """
    if not token:
        return None
    
    try:
        payload = verify_token(token)
        
        # Check token type
        token_type = payload.get("type")
        if token_type != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type. Access token required."
            )
        
        # Get user from token
        username = payload.get("sub")
        if not username:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload"
            )
        
        # Find user in database
        user = db.query(User).filter(User.username == username).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        # Check if user is active
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is inactive"
            )
        
        return user
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Token verification error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )

async def get_current_active_user(
    current_user: Optional[User] = Depends(get_current_user)
) -> User:
    """
    Dependency to require authentication
    """
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    return current_user

async def get_current_admin_user(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """
    Dependency to require admin role
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required"
        )
    return current_user


# ============================================================================
# AUTHENTICATION ENDPOINTS
# ============================================================================

@router.post("/login")
async def login(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Login endpoint - Accepts both form and JSON
    
    Supports:
    - Form data (application/x-www-form-urlencoded)
    - JSON body
    - OAuth2 form (username/password)
    
    Returns:
    {
        "access_token": "...",
        "refresh_token": "...",
        "token_type": "bearer",
        "expires_in": 28800,
        "user": {...}
    }
    """
    username = None
    password = None
    ip_address = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("user-agent", "unknown")
    
    # Try multiple methods to get credentials
    try:
        # Method 1: Try form data first
        form = await request.form()
        if form:
            username = form.get("username")
            password = form.get("password")
    except Exception:
        form = None
    
    # Method 2: Try JSON body
    if not username or not password:
        try:
            body = await request.json()
            if isinstance(body, dict):
                username = username or body.get("username")
                password = password or body.get("password")
        except Exception:
            body = None
    
    # Method 3: Try OAuth2 form (standard)
    if not username or not password:
        try:
            oauth_form = await request.form()
            if oauth_form:
                username = username or oauth_form.get("username")
                password = password or oauth_form.get("password")
        except Exception:
            pass
    
    # Validate input
    if not username or not password:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="username and password are required (form-data or JSON)."
        )
    
    print(f"🔐 Login attempt from {ip_address} for user: {username}")
    
    # Authenticate user
    user = db.query(User).filter(User.username == username).first()
    
    if not user:
        print(f"❌ User not found: {username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    # Check if user is active
    if not user.is_active:
        print(f"❌ Inactive user attempt: {username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive"
        )
    
    # Verify password
    stored_hash = getattr(user, "password_hash", None)
    if not stored_hash:
        print(f"❌ No password hash for user: {username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    verify_ok = verify_password(password, stored_hash)
    
    if not verify_ok:
        print(f"❌ Invalid password for user: {username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    print(f"✅ Successful login for user: {username}")
    
    # Create tokens
    token_data = {
        "sub": user.username,
        "user_id": user.id,
        "role": getattr(user, "role", "user")
    }
    
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    
    # Update last login
    try:
        user.last_login = datetime.utcnow()
        db.add(user)
        db.commit()
    except Exception as e:
        print(f"⚠️ Failed to update last login: {e}")
        db.rollback()
    
    # Log successful login activity
    log_activity(
        db_session=db,
        action_type="LOGIN_SUCCESS",
        description=f"User '{user.username}' logged in successfully",
        user_id=user.id,
        ip_address=ip_address,
        user_agent=user_agent,
        event_data={
            "login_method": "password",
            "client_ip": ip_address,
            "user_agent": user_agent[:100]
        }
    )
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,  # seconds
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "department": user.department,
            "designation": user.designation,
            "is_active": user.is_active,
            "last_login": user.last_login.isoformat() if user.last_login else None
        }
    }

@router.post("/refresh")
async def refresh_token(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Refresh access token using refresh token
    
    Accepts:
    - JSON body with "refresh_token" field
    - Form data with "refresh_token" field
    """
    refresh_token = None
    ip_address = request.client.host if request.client else "unknown"
    
    # Try to get refresh token from request
    try:
        # Try JSON first
        body = await request.json()
        if isinstance(body, dict):
            refresh_token = body.get("refresh_token")
    except Exception:
        pass
    
    # Try form data if not found
    if not refresh_token:
        try:
            form = await request.form()
            if form:
                refresh_token = form.get("refresh_token")
        except Exception:
            pass
    
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="refresh_token is required"
        )
    
    try:
        # Verify refresh token
        payload = verify_token(refresh_token)
        
        # Check token type
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type. Refresh token required."
            )
        
        # Get user from token
        username = payload.get("sub")
        if not username:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload"
            )
        
        # Find user
        user = db.query(User).filter(User.username == username).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        # Check if user is active
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is inactive"
            )
        
        # Create new tokens
        token_data = {
            "sub": user.username,
            "user_id": user.id,
            "role": getattr(user, "role", "user")
        }
        
        new_access_token = create_access_token(token_data)
        new_refresh_token = create_refresh_token(token_data)
        
        # Log refresh activity
        log_activity(
            db_session=db,
            action_type="TOKEN_REFRESHED",
            description=f"User '{user.username}' refreshed tokens",
            user_id=user.id,
            ip_address=ip_address,
            event_data={"client_ip": ip_address}
        )
        
        return {
            "access_token": new_access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer",
            "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
        }
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has expired. Please login again."
        )
    except Exception as e:
        print(f"Token refresh error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

@router.post("/register")
async def register(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Register a new user
    
    Required JSON fields:
    - username
    - password
    - email
    - full_name
    
    Optional:
    - role (default: "user")
    - department
    - designation
    """
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="JSON body required"
        )
    
    # Validate required fields
    required_fields = ["username", "password", "email", "full_name"]
    for field in required_fields:
        if field not in data or not data[field]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Field '{field}' is required"
            )
    
    username = data["username"].strip()
    password = data["password"]
    email = data["email"].strip().lower()
    full_name = data["full_name"].strip()
    
    # Validate username
    if len(username) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username must be at least 3 characters"
        )
    
    # Validate password
    if len(password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters"
        )
    
    # Check if username already exists
    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # Check if email already exists
    existing_email = db.query(User).filter(User.email == email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Hash password
    hashed_password = get_password_hash(password)
    
    # Create user
    new_user = User(
        username=username,
        email=email,
        password_hash=hashed_password,
        full_name=full_name,
        role=data.get("role", "user"),
        department=data.get("department"),
        designation=data.get("designation"),
        is_active=True
    )
    
    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        print(f"✅ New user registered: {username} ({email})")
        
        # Log registration activity
        log_activity(
            db_session=db,
            action_type="USER_REGISTERED",
            description=f"New user '{username}' registered",
            user_id=new_user.id,
            event_data={
                "email": email,
                "role": new_user.role
            }
        )
        
        # Create tokens for immediate login
        token_data = {
            "sub": new_user.username,
            "user_id": new_user.id,
            "role": new_user.role
        }
        
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)
        
        return {
            "message": "User registered successfully",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "user": {
                "id": new_user.id,
                "username": new_user.username,
                "email": new_user.email,
                "full_name": new_user.full_name,
                "role": new_user.role,
                "department": new_user.department,
                "designation": new_user.designation,
                "is_active": new_user.is_active,
                "created_at": new_user.created_at.isoformat() if new_user.created_at else None
            }
        }
        
    except Exception as e:
        db.rollback()
        print(f"❌ User registration failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )

@router.get("/me")
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    """
    Get current authenticated user's information
    """
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role,
        "department": current_user.department,
        "designation": current_user.designation,
        "is_active": current_user.is_active,
        "created_at": current_user.created_at.isoformat() if current_user.created_at else None,
        "last_login": current_user.last_login.isoformat() if current_user.last_login else None
    }

@router.post("/change-password")
async def change_password(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Change user password
    
    Required JSON fields:
    - current_password
    - new_password
    """
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="JSON body required"
        )
    
    current_password = data.get("current_password")
    new_password = data.get("new_password")
    
    if not current_password or not new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Both current_password and new_password are required"
        )
    
    # Verify current password
    if not verify_password(current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    # Validate new password
    if len(new_password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be at least 8 characters"
        )
    
    # Hash new password
    new_hashed_password = get_password_hash(new_password)
    
    # Update password
    current_user.password_hash = new_hashed_password
    db.commit()
    
    # Log password change
    log_activity(
        db_session=db,
        action_type="PASSWORD_CHANGED",
        description=f"User '{current_user.username}' changed password",
        user_id=current_user.id,
        event_data={"password_changed_at": datetime.utcnow().isoformat()}
    )
    
    return {
        "message": "Password changed successfully",
        "user_id": current_user.id,
        "username": current_user.username
    }

@router.post("/logout")
async def logout(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Logout endpoint
    Note: In production, implement token blacklisting for immediate invalidation
    """
    # Log logout activity
    log_activity(
        db_session=db,
        action_type="LOGOUT",
        description=f"User '{current_user.username}' logged out",
        user_id=current_user.id,
        event_data={"logout_time": datetime.utcnow().isoformat()}
    )
    
    return {
        "message": "Successfully logged out",
        "user_id": current_user.id,
        "username": current_user.username,
        "note": "Client should discard tokens"
    }


# ============================================================================
# ADMIN ENDPOINTS
# ============================================================================

@router.get("/admin/users")
async def get_all_users(
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True
):
    """
    Get all users (admin only)
    """
    query = db.query(User)
    
    if active_only:
        query = query.filter(User.is_active == True)
    
    users = query.order_by(User.created_at.desc()).offset(skip).limit(limit).all()
    
    return [
        {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "department": user.department,
            "designation": user.designation,
            "is_active": user.is_active,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "last_login": user.last_login.isoformat() if user.last_login else None
        }
        for user in users
    ]

@router.put("/admin/users/{user_id}/activate")
async def activate_user(
    user_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Activate or deactivate a user (admin only)
    """
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Cannot deactivate yourself
    if target_user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate your own account"
        )
    
    # Toggle active status
    target_user.is_active = not target_user.is_active
    status_text = "activated" if target_user.is_active else "deactivated"
    
    db.commit()
    
    # Log admin action
    log_activity(
        db_session=db,
        action_type="USER_STATUS_CHANGED",
        description=f"Admin '{current_user.username}' {status_text} user '{target_user.username}'",
        user_id=current_user.id,
        event_data={
            "target_user_id": target_user.id,
            "target_username": target_user.username,
            "new_status": target_user.is_active
        }
    )
    
    return {
        "message": f"User {target_user.username} {status_text} successfully",
        "user_id": target_user.id,
        "username": target_user.username,
        "is_active": target_user.is_active
    }


# ============================================================================
# HEALTH & DEBUG ENDPOINTS
# ============================================================================

@router.get("/health")
async def auth_health():
    """
    Authentication service health check
    """
    return {
        "status": "healthy",
        "service": "Authentication",
        "jwt_secret_configured": bool(SECRET_KEY and SECRET_KEY != "dev_secret_change_this_in_production"),
        "algorithm": ALGORITHM,
        "access_token_expiry_minutes": ACCESS_TOKEN_EXPIRE_MINUTES,
        "refresh_token_expiry_days": REFRESH_TOKEN_EXPIRE_DAYS,
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/debug/token")
async def debug_token_info(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Debug endpoint to inspect token (development only)
    """
    auth_header = request.headers.get("Authorization") or request.headers.get("authorization")
    
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bearer token required"
        )
    
    token = auth_header.split(" ", 1)[1]
    
    try:
        payload = verify_token(token)
        
        # Get user info
        username = payload.get("sub")
        user = db.query(User).filter(User.username == username).first() if username else None
        
        return {
            "token_payload": payload,
            "token_type": payload.get("type", "unknown"),
            "expires_at": datetime.fromtimestamp(payload["exp"]).isoformat() if "exp" in payload else None,
            "issued_at": datetime.fromtimestamp(payload["iat"]).isoformat() if "iat" in payload else None,
            "user_found": bool(user),
            "user_info": {
                "id": user.id if user else None,
                "username": user.username if user else None,
                "role": user.role if user else None
            } if user else None
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Token error: {str(e)}"
        )
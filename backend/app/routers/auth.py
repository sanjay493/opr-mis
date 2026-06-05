from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from .. import models, schemas, auth

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=schemas.Token)
def login(
    login_data: schemas.UserLogin,
    response: Response,
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(models.User.username == login_data.username).first()
    if not user or not auth.verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = auth.create_access_token(
        data={"sub": user.username, "role": user.role}
    )
    
    # Set secure HttpOnly cookie for session management
    response.set_cookie(
        key=auth.COOKIE_NAME,
        value=access_token,
        httponly=True,
        max_age=auth.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        expires=auth.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        samesite="lax",
        secure=False,  # Set to True in production (HTTPS)
        path="/"
    )
    
    return schemas.Token(
        access_token=access_token,
        token_type="bearer",
        role=user.role,
        username=user.username
    )

@router.post("/logout")
def logout(response: Response):
    # Invalidate session cookie by setting empty string and max_age=0
    response.set_cookie(
        key=auth.COOKIE_NAME,
        value="",
        httponly=True,
        max_age=0,
        expires=0,
        samesite="lax",
        secure=False,
        path="/"
    )
    return {"detail": "Successfully logged out"}

@router.get("/me", response_model=schemas.UserResponse)
def get_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user

# --- Admin-only User Management Endpoints ---

@router.post("/register", response_model=schemas.UserResponse, dependencies=[Depends(auth.require_admin)])
def register_user(
    user_data: schemas.UserCreate,
    db: Session = Depends(get_db)
):
    # Check if username or email already exists
    existing_username = db.query(models.User).filter(models.User.username == user_data.username).first()
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
        
    existing_email = db.query(models.User).filter(models.User.email == user_data.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Hash password (hashing logic inside auth verifies password length >= 8)
    try:
        hashed = auth.get_password_hash(user_data.password)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
        
    new_user = models.User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hashed,
        role=user_data.role
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.get("/users", response_model=List[schemas.UserResponse], dependencies=[Depends(auth.require_admin)])
def list_users(db: Session = Depends(get_db)):
    return db.query(models.User).all()

@router.delete("/users/{user_id}", dependencies=[Depends(auth.require_admin)])
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    if current_user.id == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot delete your own account"
        )
        
    user_to_delete = db.query(models.User).filter(models.User.id == user_id).first()
    if not user_to_delete:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
        
    db.delete(user_to_delete)
    db.commit()
    return {"detail": f"User {user_to_delete.username} successfully deleted"}

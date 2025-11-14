from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import User
from schemas import UserCreate, UserLogin, UserOut, TokenOut
from auth.hashing import hash_password, verify_password
from auth.token_handler import create_access_token, create_refresh_token, decode_token
from utils.logger import logger

router = APIRouter(tags=["Users"])

@router.post("/register", response_model=UserOut)
def register_user(body: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    if db.query(User).filter(User.username == body.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")

    user = User(
        username=body.username,
        email=body.email,
        hashed_password=hash_password(body.password),
        role="student",  # default role
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info(f"Registered: {user.email}")
    return user

@router.post("/login", response_model=TokenOut)
def login_user(body: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    data = {"sub": user.email, "role": user.role}
    access = create_access_token(data)
    refresh = create_refresh_token(data)
    logger.info(f"Login OK: {user.email}")
    return {"access_token": access, "refresh_token": refresh, "token_type": "bearer"}

@router.post("/token/refresh", response_model=TokenOut)
def refresh_token(refresh_token: str):
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    # issue new pair (you can also issue only access if you want)
    data = {"sub": payload["sub"], "role": payload.get("role", "student")}
    access = create_access_token(data)
    new_refresh = create_refresh_token(data)
    logger.info(f"Refreshed token for: {payload['sub']}")
    return {"access_token": access, "refresh_token": new_refresh, "token_type": "bearer"}

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.limiter import limiter
from app.core.security import create_token, hash_password, verify_password
from app.db.session import get_db
from app.modules.auth.models import User
from app.modules.auth.schemas import RegisterIn, TokenOut, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="email already used")
    user = User(email=data.email, name=data.name, password_hash=hash_password(data.password))
    from app.core.config import settings
    if data.email == settings.admin_email:
        user.is_admin = True
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenOut)
@limiter.limit("5/minute")
def login(request: Request, form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form.username).first()
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="wrong email or password")
    return TokenOut(access_token=create_token(user.email, user.is_admin))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user

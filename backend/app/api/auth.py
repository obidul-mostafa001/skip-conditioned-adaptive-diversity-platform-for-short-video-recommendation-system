from sqlalchemy.exc import IntegrityError
from collections import defaultdict,deque
from threading import Lock
from time import monotonic
from fastapi import Request
from app.config import get_settings
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, get_current_user, hash_password, verify_password
from app.database import get_db
from app.models.user import User
from app.schemas.user import AuthTokenResponse, UserLoginRequest, UserRegisterRequest, UserResponse

_requests=defaultdict(deque)
_guard=Lock()

def throttle(request:Request):
    if not get_settings().PRODUCTION or request.method!="POST":
        return
    now=monotonic()
    with _guard:
        if len(_requests)>4096:
            for key in list(_requests):
                if _requests[key][-1]<now-60:
                    del _requests[key]
        key=request.client.host if request.client else "unknown"
        if len(_requests)>4096 and key not in _requests:
            raise HTTPException(429,"Retry later")
        q=_requests[key]
        while q and q[0]<now-60:
            q.popleft()
        if len(q)>=12:
            raise HTTPException(429,"Retry later",headers={"Retry-After":"60"})
        q.append(now)

router = APIRouter(prefix="/api/auth", tags=["Authentication"],dependencies=[Depends(throttle)])


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegisterRequest, db: Session = Depends(get_db)):
    if len(payload.password.encode())>72 or (get_settings().PRODUCTION and len(payload.password)<12):
        raise HTTPException(422,"Use at least 12 characters and at most 72 UTF-8 bytes")
    if db.query(User).filter(User.email == payload.email.lower()).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
    if db.query(User).filter(User.username == payload.username).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")

    user = User(
        username=payload.username,
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409,"Account already exists")
    db.refresh(user)

    token = create_access_token(user.id, user.username)
    return AuthTokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.post("/login", response_model=AuthTokenResponse)
def login(payload: UserLoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    token = create_access_token(user.id, user.username)
    return AuthTokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.get("/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)

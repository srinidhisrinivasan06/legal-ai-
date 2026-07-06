from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import verify_password, create_access_token, hash_password, decode_token
from app.models.models import User
from app.schemas.schemas import LoginRequest, TokenResponse

router = APIRouter()

# Seed mock users on first call
MOCK_USERS = [
    {"username": "judge_sharma", "password": "judge123", "role": "judge", "email": "judge@court.in"},
    {"username": "lawyer_verma", "password": "lawyer123", "role": "lawyer", "email": "lawyer@court.in"},
    {"username": "admin", "password": "admin123", "role": "admin", "email": "admin@court.in"},
]

@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == req.username).first()
    if not user:
        # Auto-seed mock users
        for mu in MOCK_USERS:
            if not db.query(User).filter(User.username == mu["username"]).first():
                db.add(User(username=mu["username"], email=mu["email"],
                            hashed_password=hash_password(mu["password"]), role=mu["role"]))
        db.commit()
        user = db.query(User).filter(User.username == req.username).first()

    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": user.username, "role": user.role, "id": user.id})
    return TokenResponse(access_token=token, role=user.role, username=user.username)

@router.get("/me")
def me(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Authorization header required")

    token = authorization.split(" ", 1)[1]
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(User).filter(User.username == payload.get("sub")).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {"username": user.username, "role": user.role, "email": user.email}

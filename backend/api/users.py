from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models.user import User

router = APIRouter(prefix="/users", tags=["users"])


class UserCreate(BaseModel):
    wallet_address: str


class UserOut(BaseModel):
    id: int
    wallet_address: str

    class Config:
        orm_mode = True


@router.post("/register", response_model=UserOut)
def register_user(payload: UserCreate, db: Session = Depends(get_db)):
    wallet = payload.wallet_address.lower()
    existing = db.query(User).filter_by(wallet_address=wallet).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")
    user = User(wallet_address=wallet)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


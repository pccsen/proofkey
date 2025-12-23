import datetime as dt
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from redis.asyncio import Redis
from backend.database import get_db
from backend.dependencies import get_redis
from backend.models.user import User
from backend.models.access_request import AccessRequest, AccessStatus
from backend.models.audit_log import AuditLog
from backend.services.pou_verifier import PoUVerifier
from backend.services.policy_engine import PolicyEngine

router = APIRouter(prefix="/access", tags=["access"])
pou_verifier = PoUVerifier()
policy_engine = PolicyEngine()


class AccessRequestCreate(BaseModel):
    wallet_address: str
    action: str = Field(..., max_length=50)
    service: str = Field(..., max_length=100)
    ttl_seconds: int = Field(..., ge=60, le=3600)


class AccessRequestOut(BaseModel):
    id: int
    status: AccessStatus
    expires_at: dt.datetime

    class Config:
        orm_mode = True


class AccessVerify(BaseModel):
    request_id: int
    proof_payload: str


@router.post("/request", response_model=AccessRequestOut)
async def create_request(
    payload: AccessRequestCreate,
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    wallet = payload.wallet_address.lower()
    user = db.query(User).filter_by(wallet_address=wallet).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    access = AccessRequest(
        user_id=user.id,
        action=payload.action,
        service=payload.service,
        ttl_seconds=payload.ttl_seconds,
        expires_at=AccessRequest.compute_expiry(payload.ttl_seconds),
    )
    db.add(access)
    db.commit()
    db.refresh(access)

    await redis.set(f"access:{access.id}:status", access.status.value, ex=payload.ttl_seconds)
    db.add(
        AuditLog(
            user_id=user.id,
            access_request_id=access.id,
            event="access_requested",
            decision="pending",
        )
    )
    db.commit()
    return access


@router.post("/verify")
async def verify_request(
    payload: AccessVerify,
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    access = db.query(AccessRequest).filter_by(id=payload.request_id).first()
    if not access:
        raise HTTPException(status_code=404, detail="Request not found")

    user = access.user
    stored_hash = access.pou_hash
    if not stored_hash:
        pou_hash = pou_verifier.generate_pou_hash(user.wallet_address, payload.proof_payload)
        access.pou_hash = pou_hash
        stored_hash = pou_hash

    pou_ok = pou_verifier.verify(stored_hash, user.wallet_address, payload.proof_payload)
    decision = policy_engine.evaluate(access, pou_ok)
    access.status = decision
    db.add(
        AuditLog(
            user_id=user.id,
            access_request_id=access.id,
            event="access_verified",
            decision=decision.value,
        )
    )
    db.commit()
    await redis.set(f"access:{access.id}:status", decision.value, ex=access.ttl_seconds)
    return {"request_id": access.id, "status": decision.value, "pou_valid": pou_ok}


@router.get("/authorize")
async def authorize(request_id: int, redis: Redis = Depends(get_redis)):
    status = await redis.get(f"access:{request_id}:status")
    if not status:
        raise HTTPException(status_code=404, detail="Unknown request")
    decoded = status.decode() if isinstance(status, (bytes, bytearray)) else str(status)
    if decoded != AccessStatus.allowed.value:
        raise HTTPException(status_code=401, detail="Access denied")
    return {"request_id": request_id, "authorized": True}


from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from .. import auth
from ..config import get_settings
from ..db import get_master_db
from ..schemas import LoginRequest, TokenResponse

router = APIRouter(tags=["admin"])
settings = get_settings()


@router.post("/login", response_model=TokenResponse)
async def admin_login(payload: LoginRequest, master_db=Depends(get_master_db)) -> TokenResponse:
    orgs = master_db["organizations"]
    admin_doc = await orgs.find_one({"admin_email": payload.email})

    if not admin_doc or not auth.verify_password(payload.password, admin_doc["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    token = auth.create_access_token(
        data={
            "org_id": str(admin_doc["_id"]),
            "organization_name": admin_doc["organization_name"],
            "admin_email": admin_doc["admin_email"],
            "iat": datetime.now(tz=timezone.utc),
        },
        expires_minutes=settings.jwt_expire_minutes,
    )

    return TokenResponse(
        access_token=token,
        expires_in_minutes=settings.jwt_expire_minutes,
    )

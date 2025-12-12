from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class OrganizationCreate(BaseModel):
    organization_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6)


class OrganizationUpdate(BaseModel):
    organization_name: str = Field(..., min_length=2, max_length=100)
    new_organization_name: Optional[str] = Field(None, min_length=2, max_length=100)
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=6)


class OrganizationDelete(BaseModel):
    organization_name: str = Field(..., min_length=2, max_length=100)


class OrganizationResponse(BaseModel):
    id: str = Field(..., alias="org_id")
    organization_name: str
    collection_name: str
    admin_email: EmailStr
    created_at: datetime
    updated_at: datetime

    class Config:
        allow_population_by_field_name = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenPayload(BaseModel):
    org_id: str
    organization_name: str
    admin_email: EmailStr
    exp: datetime

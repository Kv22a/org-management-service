from typing import Dict

from fastapi import APIRouter, Depends, status

from ..db import get_master_db
from ..deps import get_current_admin
from ..schemas import (
    OrganizationCreate,
    OrganizationDelete,
    OrganizationResponse,
    OrganizationUpdate,
    TokenPayload,
)
from ..services import OrganizationService

router = APIRouter(prefix="/org", tags=["organizations"])


@router.post("/create", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(
    payload: OrganizationCreate,
    master_db=Depends(get_master_db),
) -> OrganizationResponse:
    service = OrganizationService(master_db)
    return await service.create(payload)


@router.get("/get", response_model=OrganizationResponse)
async def get_organization(organization_name: str, master_db=Depends(get_master_db)) -> OrganizationResponse:
    service = OrganizationService(master_db)
    return await service.get_by_name(organization_name)


@router.put("/update", response_model=OrganizationResponse)
async def update_organization(
    payload: OrganizationUpdate,
    admin: TokenPayload = Depends(get_current_admin),
    master_db=Depends(get_master_db),
) -> OrganizationResponse:
    service = OrganizationService(master_db)
    return await service.update(payload, admin)


@router.delete("/delete")
async def delete_organization(
    payload: OrganizationDelete,
    admin: TokenPayload = Depends(get_current_admin),
    master_db=Depends(get_master_db),
) -> Dict[str, str]:
    service = OrganizationService(master_db)
    return await service.delete(payload, admin)

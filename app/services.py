from datetime import datetime, timezone
from typing import Dict

from fastapi import HTTPException, status
from pymongo.errors import DuplicateKeyError

from . import auth
from .schemas import (
    OrganizationCreate,
    OrganizationDelete,
    OrganizationResponse,
    OrganizationUpdate,
    TokenPayload,
)
from .utils import slugify


class OrganizationService:
    def __init__(self, master_db):
        self.master_db = master_db
        self.orgs = master_db["organizations"]

    @staticmethod
    def _serialize_org(doc: Dict) -> OrganizationResponse:
        return OrganizationResponse(
            org_id=str(doc["_id"]),
            organization_name=doc["organization_name"],
            collection_name=doc["collection_name"],
            admin_email=doc["admin_email"],
            created_at=doc["created_at"],
            updated_at=doc["updated_at"],
        )

    async def create(self, payload: OrganizationCreate) -> OrganizationResponse:
        existing = await self.orgs.find_one({"organization_name_lower": payload.organization_name.lower()})
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Organization already exists")

        collection_name = slugify(payload.organization_name)

        if collection_name in await self.master_db.list_collection_names():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Collection name already exists, choose a different organization name",
            )

        now = datetime.now(tz=timezone.utc)
        org_doc = {
            "organization_name": payload.organization_name,
            "organization_name_lower": payload.organization_name.lower(),
            "collection_name": collection_name,
            "admin_email": payload.email,
            "password_hash": auth.hash_password(payload.password),
            "created_at": now,
            "updated_at": now,
        }

        try:
            await self.master_db.create_collection(collection_name)
            insert_result = await self.orgs.insert_one(org_doc)
        except DuplicateKeyError:
            await self.master_db.drop_collection(collection_name)
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Organization already exists")

        org_doc["_id"] = insert_result.inserted_id
        return self._serialize_org(org_doc)

    async def get_by_name(self, organization_name: str) -> OrganizationResponse:
        org_doc = await self.orgs.find_one({"organization_name_lower": organization_name.lower()})
        if not org_doc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")
        return self._serialize_org(org_doc)

    async def update(self, payload: OrganizationUpdate, admin: TokenPayload) -> OrganizationResponse:
        org_doc = await self.orgs.find_one({"organization_name_lower": payload.organization_name.lower()})
        if not org_doc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")

        if str(org_doc["_id"]) != admin.org_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this organization")

        target_name = payload.new_organization_name or payload.organization_name
        update_doc: Dict = {}

        if target_name.lower() != org_doc["organization_name_lower"]:
            existing = await self.orgs.find_one({"organization_name_lower": target_name.lower()})
            if existing and existing["_id"] != org_doc["_id"]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Organization name already exists",
                )

            new_collection_name = slugify(target_name)
            if new_collection_name != org_doc["collection_name"]:
                await self.master_db[org_doc["collection_name"]].rename(new_collection_name, dropTarget=False)

            update_doc.update(
                {
                    "organization_name": target_name,
                    "organization_name_lower": target_name.lower(),
                    "collection_name": new_collection_name,
                }
            )

        if payload.email:
            update_doc["admin_email"] = payload.email

        if payload.password:
            update_doc["password_hash"] = auth.hash_password(payload.password)

        update_doc["updated_at"] = datetime.now(tz=timezone.utc)

        if update_doc:
            await self.orgs.update_one({"_id": org_doc["_id"]}, {"$set": update_doc})
            org_doc.update(update_doc)

        return self._serialize_org(org_doc)

    async def delete(self, payload: OrganizationDelete, admin: TokenPayload) -> Dict[str, str]:
        org_doc = await self.orgs.find_one({"organization_name_lower": payload.organization_name.lower()})

        if not org_doc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found")

        if str(org_doc["_id"]) != admin.org_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized for this organization")

        await self.master_db.drop_collection(org_doc["collection_name"])
        await self.orgs.delete_one({"_id": org_doc["_id"]})

        return {"message": "Organization deleted"}

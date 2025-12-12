import asyncio

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db import get_master_db
from .routers import admin, organizations

app = FastAPI(title="Organization Management Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(organizations.router)
app.include_router(admin.router, prefix="/admin")


@app.on_event("startup")
async def ensure_indexes() -> None:
    master_db = await get_master_db()
    orgs = master_db["organizations"]
    await asyncio.gather(
        orgs.create_index("organization_name_lower", unique=True),
        orgs.create_index("admin_email", unique=True),
    )


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}

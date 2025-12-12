# Organization Management Service

Backend intern assignment implementation using FastAPI, MongoDB (Motor), JWT auth, and bcrypt. Supports multi-tenant style per-organization collections plus admin login. Additional design notes and diagram included.

## Stack
- FastAPI (Python)
- MongoDB via Motor
- JWT (python-jose) and bcrypt (passlib)
- Docker Compose helper for Mongo

## Setup
1) Create env file: `cp .env.example .env` then set strong `JWT_SECRET` and Mongo connection details.
2) (Optional) Start Mongo locally: `docker compose up -d`.
3) Install deps (Python 3.10+): `python -m venv .venv && .venv\Scripts\activate && pip install -r requirements.txt`.
4) Run API: `uvicorn app.main:app --reload`.
5) Docs: visit `http://localhost:8000/docs`.

## API
- POST `/org/create` — body `{organization_name, email, password}`; creates master metadata and dynamic collection `org_<slug>`.
- GET `/org/get?organization_name=...` — fetch org metadata.
- PUT `/org/update` — auth required; body `{organization_name, new_organization_name?, email?, password?}`; supports rename (renames collection) and admin credential updates.
- DELETE `/org/delete` — auth required; body `{organization_name}`; deletes org metadata and its collection.
- POST `/admin/login` — body `{email, password}`; returns JWT with `org_id`, `organization_name`, `admin_email`.

Auth: include `Authorization: Bearer <token>` for protected routes.

### Sample requests
```sh
# create org
curl -X POST http://localhost:8000/org/create \
  -H "Content-Type: application/json" \
  -d '{"organization_name":"Acme","email":"admin@acme.com","password":"Secret123"}'

# admin login
curl -X POST http://localhost:8000/admin/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@acme.com","password":"Secret123"}'

# update org name and password
curl -X PUT http://localhost:8000/org/update \
  -H "Authorization: Bearer <token>" -H "Content-Type: application/json" \
  -d '{"organization_name":"Acme","new_organization_name":"Acme Labs","password":"NewSecret123"}'
```

## Project structure
- `app/main.py` FastAPI app, router wiring, startup indexes.
- `app/config.py` settings via env.
- `app/db.py` Motor client and DB dependency.
- `app/auth.py` password hashing and JWT helpers.
- `app/deps.py` auth dependency for protected routes.
- `app/services.py` class-based org service (CRUD, collection orchestration).
- `app/routers/organizations.py` organization routes.
- `app/routers/admin.py` admin login route.
- `app/schemas.py` Pydantic models.
- `app/utils.py` slug helper.
- `docker-compose.yml` Mongo dev service.

## High-level diagram
```mermaid
flowchart LR
    Client -->|REST| API[FastAPI]
    API -->|JWT verify| Auth[Auth utils]
    API -->|CRUD| MasterDB[(Mongo master)]
    API -->|Create/Rename/Drop| OrgCollections[(Per-org collections)]
    subgraph Mongo
        MasterDB
        OrgCollections
    end
```

## Design choices and trade-offs (additional answer)
- Multi-tenant via per-organization collections inside one database keeps ops simple and supports quick dynamic provisioning. Trade-off: namespaces can grow; noisy neighbors still share the same DB server and auth surface.
- Renaming an org triggers a collection rename to keep data intact. If stricter migrations are needed, a copy-then-swap flow or background job would be safer for very large collections.
- Single admin per org stored in master metadata. For richer RBAC, add user collections and role claims in JWT.
- JWT with short expiry and bcrypt hashing are used; for production, rotate secrets and consider token revocation lists.
- Mongo is a good fit for flexible per-tenant schemas; if stronger isolation is required, use separate databases or clusters per org and store connection metadata in the master DB.

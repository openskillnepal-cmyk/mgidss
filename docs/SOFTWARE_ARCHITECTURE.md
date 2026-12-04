# MGIDSS Software Architecture

## Architecture Style
MGIDSS is built as a **modular monolith** with clear separation of concerns:

- **Frontend (`frontend/`)**: Next.js (App Router), React, TypeScript, Tailwind CSS. Communicates with the backend via `/api/v1/*` with `credentials: "include"` for HttpOnly session cookies.
- **API Layer (`backend/app/api/v1/`)**: Versioned FastAPI routers handling request validation, authentication dependencies, rate limiting, and HTTP responses.
- **Business Services (`backend/app/services/`)**: Domain logic for auth, dashboard aggregation, and future research/intelligence/publication/commerce modules.
- **Repositories (`backend/app/repositories/`)**: SQLAlchemy data access layer.
- **Models & Schemas (`backend/app/models/`, `backend/app/schemas/`)**: PostgreSQL/PostGIS ORM models and Pydantic v2 DTOs.
- **Domain Packages (`research/`, `intelligence/`, `publications/`, `commerce/`, `workers/`)**: Reserved modular boundaries for Milestones 3–7.

## Future Extensibility
- `users` includes `role`, `is_active`, and UUID primary keys so future multi-user RBAC and institutional workspaces can be added without redesigning identity tables.
- AI and Web Search providers will sit behind abstract interfaces in Milestone 4.

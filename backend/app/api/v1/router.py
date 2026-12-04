from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.dashboard import router as dashboard_router
from app.api.v1.datasets import router as datasets_router
from app.api.v1.evidence import router as evidence_router
from app.api.v1.geographies import router as geographies_router
from app.api.v1.health import router as health_router
from app.api.v1.imports import router as imports_router
from app.api.v1.projects import router as projects_router
from app.api.v1.research_runs import router as research_runs_router
from app.api.v1.sources import router as sources_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(dashboard_router)
api_router.include_router(geographies_router)
api_router.include_router(projects_router)
api_router.include_router(sources_router)
api_router.include_router(imports_router)
api_router.include_router(datasets_router)
api_router.include_router(evidence_router)
api_router.include_router(research_runs_router)

# API routes
from app.routes.analysis import router as analysis_router
from app.routes.projects import router as projects_router
from app.routes.demo import router as demo_router
from app.routes.deployment import router as deployment_router

__all__ = ["analysis_router", "projects_router", "demo_router", "deployment_router"]

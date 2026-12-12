"""Deployment checking endpoints."""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
import logging

from app.database import get_db
from app.models import Project
from app.schemas import DeploymentCheck, DeploymentCheckRequest
from app.services.deployment_checker import DeploymentChecker

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/check-deployment", response_model=DeploymentCheck)
async def check_deployment(
    request: DeploymentCheckRequest,
    db: Session = Depends(get_db)
):
    """
    Check if a deployment URL is reachable.
    
    Args:
        request: Deployment check request
        db: Database session
        
    Returns:
        DeploymentCheck result
    """
    try:
        logger.info(f"Checking deployment URL: {request.url}")
        
        checker = DeploymentChecker()
        result = await checker.check_deployment(request.url)
        
        logger.info(f"Deployment check completed: reachable={result.reachable}, status={result.status_code}")
        return result
        
    except Exception as e:
        logger.error(f"Error checking deployment: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error checking deployment: {str(e)}"
        )


@router.post("/projects/{project_id}/deployment", response_model=DeploymentCheck)
async def check_project_deployment(
    project_id: int,
    request: DeploymentCheckRequest,
    db: Session = Depends(get_db)
):
    """
    Check deployment for a specific project and save results.
    
    Args:
        project_id: Project ID
        request: Deployment check request
        db: Database session
        
    Returns:
        DeploymentCheck result
    """
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        checker = DeploymentChecker()
        result = await checker.check_deployment(request.url)
        
        project.deployment_url = request.url
        project.deployment_status = "reachable" if result.reachable else "unreachable"
        
        analysis_result = project.get_analysis_result()
        if analysis_result:
            analysis_result["deployment_check"] = result.model_dump()
            project.set_analysis_result(analysis_result)
        
        db.commit()
        db.refresh(project)
        
        logger.info(f"Deployment check saved for project {project_id}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error checking project deployment: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error checking project deployment: {str(e)}"
        )

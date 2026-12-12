"""Project management endpoints."""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
import logging

from app.database import get_db
from app.models import Project
from app.schemas import ProjectResponse, ProjectList

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/projects", response_model=ProjectList)
async def get_projects(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get list of analyzed projects.
    
    Args:
        skip: Number of records to skip
        limit: Maximum number of records to return
        db: Database session
        
    Returns:
        List of projects
    """
    try:
        # Get total count
        total = db.query(Project).count()
        
        # Get projects with pagination
        projects = db.query(Project)\
            .order_by(Project.created_at.desc())\
            .offset(skip)\
            .limit(limit)\
            .all()
        
        # Convert to response models
        project_responses = []
        for project in projects:
            project_responses.append(ProjectResponse(
                id=project.id,
                repository_url=project.repository_url,
                repository_owner=project.repository_owner,
                repository_name=project.repository_name,
                description=project.description,
                primary_language=project.primary_language,
                deployment_url=project.deployment_url,
                deployment_status=project.deployment_status,
                analysis_result=project.get_analysis_result(),
                created_at=project.created_at,
                updated_at=project.updated_at
            ))
        
        return ProjectList(
            projects=project_responses,
            total=total
        )
        
    except Exception as e:
        logger.error(f"Error fetching projects: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching projects: {str(e)}"
        )


@router.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a specific project by ID.
    
    Args:
        project_id: Project ID
        db: Database session
        
    Returns:
        Project details
    """
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        return ProjectResponse(
            id=project.id,
            repository_url=project.repository_url,
            repository_owner=project.repository_owner,
            repository_name=project.repository_name,
            description=project.description,
            primary_language=project.primary_language,
            deployment_url=project.deployment_url,
            deployment_status=project.deployment_status,
            analysis_result=project.get_analysis_result(),
            created_at=project.created_at,
            updated_at=project.updated_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching project: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching project: {str(e)}"
        )


@router.delete("/projects/{project_id}")
async def delete_project(
    project_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a project.
    
    Args:
        project_id: Project ID
        db: Database session
        
    Returns:
        Success message
    """
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        db.delete(project)
        db.commit()
        
        logger.info(f"Deleted project: {project_id}")
        return {"message": "Project deleted successfully", "id": project_id}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting project: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error deleting project: {str(e)}"
        )

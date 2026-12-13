"""Demo script generation endpoints."""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
import logging

from app.database import get_db
from app.models import Project
from app.schemas import DemoScript, DemoScriptRequest
from app.services.gemini_service import GeminiService
from app.services.github_service import GitHubService

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/generate-demo", response_model=DemoScript)
async def generate_demo_script(
    request: DemoScriptRequest,
    db: Session = Depends(get_db)
):
    """
    Generate a 2-minute demo script for a project.
    
    Args:
        request: Demo script generation request
        db: Database session
        
    Returns:
        DemoScript object
    """
    try:
        logger.info(f"Received demo script generation request for project {request.project_id}")
        
        project = db.query(Project).filter(Project.id == request.project_id).first()
        
        if not project:
            logger.warning(f"Project {request.project_id} not found")
            raise HTTPException(status_code=404, detail="Project not found")
        
        logger.debug(f"Found project: {project.repository_owner}/{project.repository_name}")
        
        gemini_service = GeminiService()
        github_service = GitHubService()
        
        if not gemini_service.is_available():
            logger.error("Gemini API key is not configured or invalid")
            raise HTTPException(
                status_code=503,
                detail="AI service is not available. Please configure a valid GEMINI_API_KEY on the backend."
            )
        
        logger.debug("Fetching repository information from GitHub...")
        repo_info = await github_service.get_repository_info(
            project.repository_owner,
            project.repository_name
        )
        
        logger.debug("Fetching README from GitHub...")
        readme_content = await github_service.get_readme(
            project.repository_owner,
            project.repository_name
        )
        
        ai_review = None
        analysis_result = project.get_analysis_result()
        if analysis_result and analysis_result.get("ai_review"):
            from app.schemas import AIReview
            ai_review_data = analysis_result["ai_review"]
            ai_review = AIReview(**ai_review_data)
            logger.debug("Using cached AI review from analysis")
        else:
            logger.debug("No cached AI review available")
        
        logger.info("Generating demo script using Gemini API...")
        demo_script = await gemini_service.generate_demo_script(
            repo_info or {},
            readme_content,
            ai_review,
            project.repository_owner,
            project.repository_name
        )
        
        if not demo_script:
            logger.error(f"Gemini service failed to generate demo script for project {request.project_id}")
            raise HTTPException(
                status_code=500,
                detail="Failed to generate demo script. The Gemini API may be experiencing issues or the API key may not have sufficient quota. Please check the backend logs for details."
            )
        
        logger.info(f"Demo script generated successfully for project {request.project_id}")
        return demo_script
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error generating demo script: {type(e).__name__}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error generating demo script: {str(e)}"
        )

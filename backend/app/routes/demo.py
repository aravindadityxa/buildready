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
        project = db.query(Project).filter(Project.id == request.project_id).first()
        
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        gemini_service = GeminiService()
        github_service = GitHubService()
        
        if not gemini_service.is_available():
            raise HTTPException(
                status_code=503,
                detail="AI service is not available. Please configure GEMINI_API_KEY."
            )
        
        repo_info = await github_service.get_repository_info(
            project.repository_owner,
            project.repository_name
        )
        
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
        
        demo_script = await gemini_service.generate_demo_script(
            repo_info or {},
            readme_content,
            ai_review,
            project.repository_owner,
            project.repository_name
        )
        
        if not demo_script:
            raise HTTPException(
                status_code=500,
                detail="Failed to generate demo script. Please try again."
            )
        
        logger.info(f"Demo script generated for project {request.project_id}")
        return demo_script
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating demo script: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error generating demo script: {str(e)}"
        )

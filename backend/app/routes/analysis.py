"""Analysis endpoints."""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
import logging

from app.database import get_db
from app.models import Project
from app.schemas import (
    AnalyzeRequest,
    AnalysisResult,
    ProjectResponse,
    ReadmeAnalysis,
    StructureAnalysis,
    OverallSummary
)
from app.services.github_service import GitHubService
from app.services.readme_analyzer import ReadmeAnalyzer
from app.services.repository_analyzer import RepositoryAnalyzer
from app.services.report_service import ReportService
from app.services.gemini_service import GeminiService
from app.services.deployment_checker import DeploymentChecker
from app.utils.validators import validate_github_url

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/analyze", response_model=ProjectResponse)
async def analyze_repository(
    request: AnalyzeRequest,
    db: Session = Depends(get_db)
):
    """
    Analyze a GitHub repository.
    
    Args:
        request: Analysis request with repository URL
        db: Database session
        
    Returns:
        Project with analysis results
    """
    is_valid, owner, repo_name, error = validate_github_url(request.repository_url)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error)
    
    logger.info(f"Analyzing repository: {owner}/{repo_name}")
    
    github_service = GitHubService()
    readme_analyzer = ReadmeAnalyzer()
    repository_analyzer = RepositoryAnalyzer(github_service)
    report_service = ReportService()
    gemini_service = GeminiService()
    deployment_checker = DeploymentChecker()
    
    try:
        repo_info = await github_service.get_repository_info(owner, repo_name)
        if not repo_info:
            raise HTTPException(
                status_code=404,
                detail="Repository not found or access denied. Ensure the repository is public."
            )
        
        structure = await github_service.get_repository_structure(owner, repo_name)
        readme_content = await github_service.get_readme(owner, repo_name)
        
        readme_analysis = readme_analyzer.analyze(readme_content)
        
        structure_analysis = await repository_analyzer.analyze(
            owner,
            repo_name,
            repo_info,
            structure
        )
        
        ai_review = None
        if gemini_service.is_available():
            try:
                ai_review = await gemini_service.generate_project_review(
                    repo_info,
                    readme_content,
                    structure,
                    owner,
                    repo_name
                )
                if ai_review:
                    logger.info("AI review generated successfully")
                else:
                    logger.warning("AI review generation returned None")
            except Exception as e:
                logger.error(f"Error generating AI review: {str(e)}")
                ai_review = None
        else:
            logger.info("Gemini service not available, skipping AI review")
        
        deployment_check = None
        if request.deployment_url:
            try:
                deployment_check = await deployment_checker.check_deployment(request.deployment_url)
                logger.info(f"Deployment check completed: {deployment_check.reachable}")
            except Exception as e:
                logger.error(f"Error checking deployment: {str(e)}")
                deployment_check = None
        
        overall_summary = report_service.generate_overall_summary(
            readme_analysis,
            structure_analysis,
            ai_review,
            deployment_check
        )
        
        analysis_result = AnalysisResult(
            readme_analysis=readme_analysis,
            structure_analysis=structure_analysis,
            ai_review=ai_review,
            deployment_check=deployment_check,
            overall_summary=overall_summary
        )
        
        existing_project = db.query(Project).filter(
            Project.repository_url == request.repository_url
        ).first()
        
        if existing_project:
            existing_project.repository_owner = owner
            existing_project.repository_name = repo_name
            existing_project.description = repo_info.get("description")
            existing_project.primary_language = repo_info.get("language")
            if request.deployment_url:
                existing_project.deployment_url = request.deployment_url
                existing_project.deployment_status = "reachable" if (deployment_check and deployment_check.reachable) else "unreachable"
            existing_project.set_analysis_result(analysis_result.model_dump())
            db.commit()
            db.refresh(existing_project)
            
            project = existing_project
        else:
            project = Project(
                repository_url=request.repository_url,
                repository_owner=owner,
                repository_name=repo_name,
                description=repo_info.get("description"),
                primary_language=repo_info.get("language"),
                deployment_url=request.deployment_url if request.deployment_url else None,
                deployment_status="reachable" if (deployment_check and deployment_check.reachable) else None
            )
            project.set_analysis_result(analysis_result.model_dump())
            db.add(project)
            db.commit()
            db.refresh(project)
        
        response = ProjectResponse(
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
        
        logger.info(f"Analysis completed for: {owner}/{repo_name}")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing repository: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error analyzing repository: {str(e)}"
        )

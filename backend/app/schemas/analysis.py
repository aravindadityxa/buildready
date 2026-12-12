"""Pydantic schemas for analysis results."""
from pydantic import BaseModel, Field
from typing import Optional, List, Literal


class ReadmeAnalysis(BaseModel):
    """README analysis result."""
    exists: bool
    sections_found: List[str] = []
    sections_missing: List[str] = []
    suggestions: List[str] = []


class StructureIssue(BaseModel):
    """Repository structure issue."""
    title: str
    description: str
    severity: Literal["High", "Medium", "Low"]
    suggestion: str


class StructureAnalysis(BaseModel):
    """Repository structure analysis."""
    issues: List[StructureIssue] = []


class AIReview(BaseModel):
    """AI-generated project review."""
    project_understanding: str
    problem_statement: str
    main_functionality: str
    technical_strengths: List[str] = []
    missing_information: List[str] = []
    improvement_suggestions: List[str] = []
    next_steps: List[str] = []


class DeploymentCheck(BaseModel):
    """Deployment URL check result."""
    url: str
    reachable: bool
    status_code: Optional[int] = None
    response_time: Optional[float] = None
    issues: List[str] = []


class OverallSummary(BaseModel):
    """Overall project readiness summary."""
    status: Literal["Good", "Needs Improvement", "Not Verified"]
    readme_status: Literal["Good", "Needs Improvement", "Not Verified"]
    structure_status: Literal["Good", "Needs Improvement", "Not Verified"]
    deployment_status: Literal["Good", "Needs Improvement", "Not Verified"]
    priority_actions: List[str] = []


class AnalysisResult(BaseModel):
    """Complete analysis result."""
    readme_analysis: ReadmeAnalysis
    structure_analysis: StructureAnalysis
    ai_review: Optional[AIReview] = None
    deployment_check: Optional[DeploymentCheck] = None
    overall_summary: OverallSummary


class AnalyzeRequest(BaseModel):
    """Request to analyze a repository."""
    repository_url: str = Field(..., description="GitHub repository URL")
    deployment_url: Optional[str] = Field(None, description="Optional deployment URL to check")


class DeploymentCheckRequest(BaseModel):
    """Request to check deployment URL."""
    url: str = Field(..., description="Deployment URL to check")


class DemoScript(BaseModel):
    """AI-generated demo script."""
    introduction: str = Field(..., description="15-second introduction")
    problem_statement: str = Field(..., description="20-second problem statement")
    solution_overview: str = Field(..., description="25-second solution overview")
    live_demonstration: str = Field(..., description="40-second live demo")
    technology_implementation: str = Field(..., description="10-second tech overview")
    conclusion: str = Field(..., description="10-second conclusion")
    full_script: str = Field(..., description="Complete script text")


class DemoScriptRequest(BaseModel):
    """Request to generate demo script."""
    project_id: int = Field(..., description="Project ID to generate script for")

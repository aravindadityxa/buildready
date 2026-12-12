"""Pydantic schemas for projects."""
from pydantic import BaseModel, HttpUrl, Field
from typing import Optional
from datetime import datetime


class ProjectBase(BaseModel):
    """Base project schema."""
    repository_url: str
    repository_owner: str
    repository_name: str
    description: Optional[str] = None
    primary_language: Optional[str] = None
    deployment_url: Optional[str] = None


class ProjectCreate(BaseModel):
    """Schema for creating a project."""
    repository_url: str = Field(..., description="GitHub repository URL")


class ProjectResponse(ProjectBase):
    """Schema for project response."""
    id: int
    deployment_status: Optional[str] = None
    analysis_result: Optional[dict] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProjectList(BaseModel):
    """Schema for listing projects."""
    projects: list[ProjectResponse]
    total: int

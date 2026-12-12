"""Project database model."""
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from app.database import Base
import json


class Project(Base):
    """Project model for storing analyzed GitHub repositories."""
    
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    repository_url = Column(String(500), nullable=False, index=True)
    repository_owner = Column(String(255), nullable=False)
    repository_name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    primary_language = Column(String(100), nullable=True)
    deployment_url = Column(String(500), nullable=True)
    deployment_status = Column(String(50), nullable=True)
    analysis_result = Column(Text, nullable=True)  # JSON stored as text
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())
    
    def get_analysis_result(self):
        """Parse analysis_result JSON string to dict."""
        if self.analysis_result:
            try:
                return json.loads(self.analysis_result)
            except json.JSONDecodeError:
                return None
        return None
    
    def set_analysis_result(self, data: dict):
        """Convert analysis result dict to JSON string."""
        if data:
            self.analysis_result = json.dumps(data)
        else:
            self.analysis_result = None

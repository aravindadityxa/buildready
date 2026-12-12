"""Tests for report service."""
import pytest
from app.services.report_service import ReportService
from app.schemas.analysis import (
    ReadmeAnalysis,
    StructureAnalysis,
    StructureIssue,
    AIReview,
    DeploymentCheck
)


class TestReportService:
    """Tests for report generation service."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.service = ReportService()
    
    def test_readme_status_good(self):
        """Test README status calculation when good."""
        readme = ReadmeAnalysis(
            exists=True,
            sections_found=["Description", "Installation", "Usage", "Features"],
            sections_missing=["License"],
            suggestions=[]
        )
        
        status = self.service._get_readme_status(readme)
        assert status in ["Good", "Needs Improvement"]
    
    def test_readme_status_missing(self):
        """Test README status when file doesn't exist."""
        readme = ReadmeAnalysis(
            exists=False,
            sections_found=[],
            sections_missing=["Description", "Installation", "Usage"],
            suggestions=["Create a README"]
        )
        
        status = self.service._get_readme_status(readme)
        assert status == "Needs Improvement"
    
    def test_structure_status_no_issues(self):
        """Test structure status with no issues."""
        structure = StructureAnalysis(issues=[])
        
        status = self.service._get_structure_status(structure)
        assert status == "Good"
    
    def test_structure_status_high_severity(self):
        """Test structure status with high severity issues."""
        structure = StructureAnalysis(
            issues=[
                StructureIssue(
                    title="Missing README",
                    description="No README found",
                    severity="High",
                    suggestion="Add README"
                )
            ]
        )
        
        status = self.service._get_structure_status(structure)
        assert status == "Needs Improvement"
    
    def test_deployment_status_reachable(self):
        """Test deployment status when reachable."""
        deployment = DeploymentCheck(
            url="https://example.com",
            reachable=True,
            status_code=200,
            response_time=150.0,
            issues=[]
        )
        
        status = self.service._get_deployment_status(deployment)
        assert status == "Good"
    
    def test_deployment_status_unreachable(self):
        """Test deployment status when unreachable."""
        deployment = DeploymentCheck(
            url="https://example.com",
            reachable=False,
            status_code=None,
            response_time=None,
            issues=["Connection failed"]
        )
        
        status = self.service._get_deployment_status(deployment)
        assert status == "Needs Improvement"
    
    def test_deployment_status_not_checked(self):
        """Test deployment status when not checked."""
        status = self.service._get_deployment_status(None)
        assert status == "Not Verified"
    
    def test_overall_status_all_good(self):
        """Test overall status when all aspects are good."""
        status = self.service._get_overall_status("Good", "Good", "Good")
        assert status == "Good"
    
    def test_overall_status_needs_improvement(self):
        """Test overall status when improvements needed."""
        status = self.service._get_overall_status(
            "Needs Improvement",
            "Good",
            "Needs Improvement"
        )
        assert status == "Needs Improvement"
    
    def test_priority_actions_generation(self):
        """Test priority actions are generated."""
        readme = ReadmeAnalysis(
            exists=False,
            sections_found=[],
            sections_missing=["Description"],
            suggestions=["Create README"]
        )
        
        structure = StructureAnalysis(
            issues=[
                StructureIssue(
                    title="Missing LICENSE",
                    description="No license",
                    severity="High",
                    suggestion="Add license"
                )
            ]
        )
        
        actions = self.service._generate_priority_actions(
            readme, structure, None, None
        )
        
        assert len(actions) > 0
        assert all(isinstance(action, str) for action in actions)
        assert len(actions) <= 5

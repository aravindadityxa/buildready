"""Report generation service."""
import logging
from typing import Optional
from app.schemas.analysis import (
    AnalysisResult,
    ReadmeAnalysis,
    StructureAnalysis,
    AIReview,
    DeploymentCheck,
    OverallSummary
)

logger = logging.getLogger(__name__)


class ReportService:
    """Service for generating project readiness reports."""
    
    def generate_overall_summary(
        self,
        readme_analysis: ReadmeAnalysis,
        structure_analysis: StructureAnalysis,
        ai_review: Optional[AIReview],
        deployment_check: Optional[DeploymentCheck]
    ) -> OverallSummary:
        """
        Generate overall project readiness summary.
        
        Args:
            readme_analysis: README analysis result
            structure_analysis: Structure analysis result
            ai_review: AI review result (optional)
            deployment_check: Deployment check result (optional)
            
        Returns:
            OverallSummary object
        """
        readme_status = self._get_readme_status(readme_analysis)
        structure_status = self._get_structure_status(structure_analysis)
        deployment_status = self._get_deployment_status(deployment_check)
        
        overall_status = self._get_overall_status(
            readme_status,
            structure_status,
            deployment_status
        )
        
        priority_actions = self._generate_priority_actions(
            readme_analysis,
            structure_analysis,
            ai_review,
            deployment_check
        )
        
        return OverallSummary(
            status=overall_status,
            readme_status=readme_status,
            structure_status=structure_status,
            deployment_status=deployment_status,
            priority_actions=priority_actions
        )
    
    def _get_readme_status(self, readme_analysis: ReadmeAnalysis) -> str:
        """Determine README status."""
        if not readme_analysis.exists:
            return "Needs Improvement"
        
        # Count critical missing sections
        critical_sections = ["Description", "Installation", "Usage"]
        missing_critical = sum(
            1 for section in critical_sections
            if section in readme_analysis.sections_missing
        )
        
        if missing_critical >= 2:
            return "Needs Improvement"
        elif len(readme_analysis.sections_missing) > 6:
            return "Needs Improvement"
        elif len(readme_analysis.sections_missing) <= 3:
            return "Good"
        else:
            return "Needs Improvement"
    
    def _get_structure_status(self, structure_analysis: StructureAnalysis) -> str:
        """Determine structure status."""
        high_severity_issues = sum(
            1 for issue in structure_analysis.issues
            if issue.severity == "High"
        )
        
        if high_severity_issues >= 2:
            return "Needs Improvement"
        elif high_severity_issues == 1:
            return "Needs Improvement"
        elif len(structure_analysis.issues) == 0:
            return "Good"
        elif len(structure_analysis.issues) <= 2:
            return "Good"
        else:
            return "Needs Improvement"
    
    def _get_deployment_status(self, deployment_check: Optional[DeploymentCheck]) -> str:
        """Determine deployment status."""
        if not deployment_check:
            return "Not Verified"
        
        if deployment_check.reachable and deployment_check.status_code == 200:
            return "Good"
        elif deployment_check.reachable:
            return "Needs Improvement"
        else:
            return "Needs Improvement"
    
    def _get_overall_status(
        self,
        readme_status: str,
        structure_status: str,
        deployment_status: str
    ) -> str:
        """Determine overall status."""
        statuses = [readme_status, structure_status]
        
        # Only include deployment if it was checked
        if deployment_status != "Not Verified":
            statuses.append(deployment_status)
        
        needs_improvement_count = statuses.count("Needs Improvement")
        
        if needs_improvement_count >= 2:
            return "Needs Improvement"
        elif needs_improvement_count == 1:
            return "Needs Improvement"
        else:
            return "Good"
    
    def _generate_priority_actions(
        self,
        readme_analysis: ReadmeAnalysis,
        structure_analysis: StructureAnalysis,
        ai_review: Optional[AIReview],
        deployment_check: Optional[DeploymentCheck]
    ) -> list[str]:
        """Generate prioritized list of actions."""
        actions = []
        
        # High priority: Critical structure issues
        high_issues = [
            issue for issue in structure_analysis.issues
            if issue.severity == "High"
        ]
        for issue in high_issues[:2]:  # Top 2 high severity issues
            actions.append(issue.suggestion)
        
        # High priority: Missing README
        if not readme_analysis.exists:
            actions.append("Create a comprehensive README.md file")
        
        # Medium priority: Critical README sections
        if readme_analysis.exists:
            critical_missing = [
                section for section in ["Installation", "Usage", "Description"]
                if section in readme_analysis.sections_missing
            ]
            if critical_missing:
                actions.append(f"Add {', '.join(critical_missing)} sections to README")
        
        # Medium priority: Deployment issues
        if deployment_check and not deployment_check.reachable:
            actions.append("Fix deployment URL or ensure application is accessible")
        
        # Add top suggestions
        if readme_analysis.suggestions and len(actions) < 5:
            for suggestion in readme_analysis.suggestions[:2]:
                if suggestion not in actions:
                    actions.append(suggestion)
        
        # Add AI recommendations if available
        if ai_review and ai_review.next_steps and len(actions) < 5:
            for step in ai_review.next_steps[:1]:
                if step not in actions:
                    actions.append(step)
        
        return actions[:5]  # Return top 5 actions

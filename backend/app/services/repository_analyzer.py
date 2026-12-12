"""Repository structure analysis service."""
import logging
from typing import List, Dict, Any
from app.schemas.analysis import StructureAnalysis, StructureIssue
from app.services.github_service import GitHubService

logger = logging.getLogger(__name__)


class RepositoryAnalyzer:
    """Service for analyzing repository structure."""
    
    def __init__(self, github_service: GitHubService):
        self.github_service = github_service
    
    async def analyze(
        self, 
        owner: str, 
        repo: str,
        repo_info: Dict[str, Any],
        structure: Dict[str, Any]
    ) -> StructureAnalysis:
        """
        Analyze repository structure.
        
        Args:
            owner: Repository owner
            repo: Repository name
            repo_info: Repository metadata from GitHub
            structure: Repository structure info
            
        Returns:
            StructureAnalysis object
        """
        issues = []
        files = structure.get("files", [])
        directories = structure.get("directories", [])
        language = repo_info.get("language", "").lower() if repo_info else ""
        
        # Check for README
        has_readme = any(
            f.lower().startswith("readme") 
            for f in files
        )
        if not has_readme:
            issues.append(StructureIssue(
                title="Missing README",
                description="No README file found in the root directory",
                severity="High",
                suggestion="Create a README.md file to document your project"
            ))
        
        # Check for .gitignore
        has_gitignore = ".gitignore" in files
        if not has_gitignore:
            issues.append(StructureIssue(
                title="Missing .gitignore",
                description="No .gitignore file found",
                severity="Medium",
                suggestion="Add a .gitignore file to exclude unnecessary files from version control"
            ))
        
        # Check for LICENSE
        has_license = any(
            f.lower().startswith("license") or f.lower().startswith("licence")
            for f in files
        )
        if not has_license:
            issues.append(StructureIssue(
                title="Missing LICENSE",
                description="No LICENSE file found",
                severity="Medium",
                suggestion="Add a LICENSE file to specify how others can use your project"
            ))
        
        # Language-specific checks
        if language in ["python", "py"]:
            await self._check_python_structure(owner, repo, files, directories, issues)
        elif language in ["javascript", "typescript"]:
            await self._check_javascript_structure(owner, repo, files, directories, issues)
        elif language in ["java"]:
            await self._check_java_structure(owner, repo, files, directories, issues)
        
        # Check for tests
        has_test_dir = any(
            "test" in d.lower() or d.lower() == "tests" or d.lower() == "__tests__"
            for d in directories
        )
        has_test_files = any(
            "test" in f.lower() and (f.endswith(".py") or f.endswith(".js") or f.endswith(".ts"))
            for f in files
        )
        
        if not has_test_dir and not has_test_files:
            issues.append(StructureIssue(
                title="No test directory or test files found",
                description="Testing helps ensure code quality and reliability",
                severity="Low",
                suggestion="Consider adding tests for your project using an appropriate testing framework"
            ))
        
        return StructureAnalysis(issues=issues)
    
    async def _check_python_structure(
        self,
        owner: str,
        repo: str,
        files: List[str],
        directories: List[str],
        issues: List[StructureIssue]
    ):
        """Check Python-specific project structure."""
        # Check for requirements.txt or similar
        has_dependencies = any(
            f in files 
            for f in ["requirements.txt", "Pipfile", "pyproject.toml", "setup.py", "poetry.lock"]
        )
        
        if not has_dependencies:
            issues.append(StructureIssue(
                title="Missing dependency file",
                description="No requirements.txt, pyproject.toml, or Pipfile found",
                severity="High",
                suggestion="Add a requirements.txt or pyproject.toml to specify Python dependencies"
            ))
        
        # Check for virtual environment in gitignore
        if ".gitignore" in files:
            gitignore_content = await self.github_service.get_file_content(owner, repo, ".gitignore")
            if gitignore_content and "venv" not in gitignore_content and ".env" not in gitignore_content:
                issues.append(StructureIssue(
                    title="Gitignore may not exclude virtual environment",
                    description="Common Python virtual environment patterns may not be excluded",
                    severity="Low",
                    suggestion="Ensure .gitignore excludes venv/, .venv/, __pycache__/, and .env files"
                ))
    
    async def _check_javascript_structure(
        self,
        owner: str,
        repo: str,
        files: List[str],
        directories: List[str],
        issues: List[StructureIssue]
    ):
        """Check JavaScript/TypeScript-specific project structure."""
        # Check for package.json
        if "package.json" not in files:
            issues.append(StructureIssue(
                title="Missing package.json",
                description="No package.json file found",
                severity="High",
                suggestion="Add a package.json file to manage dependencies and scripts"
            ))
        
        # Check for node_modules in gitignore
        if ".gitignore" in files:
            gitignore_content = await self.github_service.get_file_content(owner, repo, ".gitignore")
            if gitignore_content and "node_modules" not in gitignore_content:
                issues.append(StructureIssue(
                    title="Gitignore may not exclude node_modules",
                    description="node_modules directory should be excluded from version control",
                    severity="Medium",
                    suggestion="Add node_modules/ to .gitignore"
                ))
    
    async def _check_java_structure(
        self,
        owner: str,
        repo: str,
        files: List[str],
        directories: List[str],
        issues: List[StructureIssue]
    ):
        """Check Java-specific project structure."""
        # Check for build files
        has_build_config = any(
            f in files 
            for f in ["pom.xml", "build.gradle", "build.gradle.kts"]
        )
        
        if not has_build_config:
            issues.append(StructureIssue(
                title="Missing build configuration",
                description="No pom.xml or build.gradle found",
                severity="High",
                suggestion="Add Maven (pom.xml) or Gradle (build.gradle) configuration"
            ))

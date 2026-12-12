"""README analysis service."""
import re
import logging
from typing import List, Optional
from app.schemas.analysis import ReadmeAnalysis

logger = logging.getLogger(__name__)


class ReadmeAnalyzer:
    """Service for analyzing README files."""
    
    # Expected README sections
    EXPECTED_SECTIONS = [
        "Project Title",
        "Description",
        "Problem Statement",
        "Features",
        "Technology Stack",
        "Installation",
        "Usage",
        "Screenshots/Demo",
        "Project Structure",
        "API Documentation",
        "Contributing",
        "License"
    ]
    
    # Section patterns to detect
    SECTION_PATTERNS = {
        "Project Title": [r"^#\s+.+", r"^#{1,2}\s*[A-Z]"],
        "Description": [r"(?i)##?\s*(?:description|about|overview)", r"(?i)##?\s*what is"],
        "Problem Statement": [r"(?i)##?\s*(?:problem|motivation|why)", r"(?i)##?\s*background"],
        "Features": [r"(?i)##?\s*(?:features|functionality|capabilities)"],
        "Technology Stack": [r"(?i)##?\s*(?:tech(?:nology)?\s*stack|built with|technologies|stack)"],
        "Installation": [r"(?i)##?\s*(?:install(?:ation)?|setup|getting started|quick start)"],
        "Usage": [r"(?i)##?\s*(?:usage|how to use|examples|running)"],
        "Screenshots/Demo": [r"(?i)##?\s*(?:screenshots?|demo|preview|images?)"],
        "Project Structure": [r"(?i)##?\s*(?:project structure|directory structure|folder structure)"],
        "API Documentation": [r"(?i)##?\s*(?:api|endpoints|routes)"],
        "Contributing": [r"(?i)##?\s*(?:contribut(?:ing|e)|development)"],
        "License": [r"(?i)##?\s*license"]
    }
    
    def analyze(self, readme_content: Optional[str]) -> ReadmeAnalysis:
        """
        Analyze README content.
        
        Args:
            readme_content: README file content (None if doesn't exist, "" if empty)
            
        Returns:
            ReadmeAnalysis object
        """
        # README doesn't exist (None)
        if readme_content is None:
            return ReadmeAnalysis(
                exists=False,
                sections_found=[],
                sections_missing=self.EXPECTED_SECTIONS,
                suggestions=[
                    "Create a README.md file in the root of your repository",
                    "Include project title, description, and installation instructions",
                    "Add usage examples and screenshots if applicable"
                ]
            )
        
        # README exists (even if empty string)
        sections_found = self._detect_sections(readme_content)
        sections_missing = [
            section for section in self.EXPECTED_SECTIONS
            if section not in sections_found
        ]
        
        suggestions = self._generate_suggestions(
            readme_content, 
            sections_found, 
            sections_missing
        )
        
        return ReadmeAnalysis(
            exists=True,
            sections_found=sections_found,
            sections_missing=sections_missing,
            suggestions=suggestions
        )
    
    def _detect_sections(self, content: str) -> List[str]:
        """
        Detect which sections are present in the README.
        
        Args:
            content: README content
            
        Returns:
            List of detected section names
        """
        found_sections = []
        
        # Check for project title (usually first heading)
        if re.search(r"^#\s+.+", content, re.MULTILINE):
            found_sections.append("Project Title")
        
        # Check for other sections
        for section_name, patterns in self.SECTION_PATTERNS.items():
            if section_name == "Project Title":
                continue
                
            for pattern in patterns:
                if re.search(pattern, content, re.MULTILINE):
                    found_sections.append(section_name)
                    break
        
        return found_sections
    
    def _generate_suggestions(
        self, 
        content: str,
        sections_found: List[str], 
        sections_missing: List[str]
    ) -> List[str]:
        """
        Generate improvement suggestions.
        
        Args:
            content: README content
            sections_found: List of found sections
            sections_missing: List of missing sections
            
        Returns:
            List of suggestions
        """
        suggestions = []
        
        # Check content length
        if len(content) < 200:
            suggestions.append("README is very brief. Consider adding more detailed information.")
        
        # Priority suggestions for missing critical sections
        if "Installation" in sections_missing:
            suggestions.append("Add installation instructions to help users set up your project")
        
        if "Usage" in sections_missing:
            suggestions.append("Include usage examples to demonstrate how to use your project")
        
        if "Description" in sections_missing:
            suggestions.append("Add a clear description explaining what your project does")
        
        if "Features" in sections_missing:
            suggestions.append("List the key features and functionality of your project")
        
        if "Technology Stack" in sections_missing:
            suggestions.append("Document the technologies and frameworks used in your project")
        
        # Check for code blocks
        if "```" not in content:
            suggestions.append("Consider adding code examples with syntax highlighting")
        
        # Check for links
        if "[" not in content or "](" not in content:
            suggestions.append("Add relevant links (documentation, demo, etc.)")
        
        # Check for images
        if "![" not in content:
            suggestions.append("Include screenshots or diagrams to visualize your project")
        
        if not suggestions:
            suggestions.append("README looks good! Consider adding more details as your project grows.")
        
        return suggestions

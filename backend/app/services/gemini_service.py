"""Google Gemini AI integration service."""
import logging
from typing import Optional, Dict, Any
import google.generativeai as genai
from app.config import get_settings
from app.schemas.analysis import AIReview, DemoScript

logger = logging.getLogger(__name__)
settings = get_settings()


class GeminiService:
    """Service for interacting with Google Gemini API."""
    
    def __init__(self):
        self.api_key = settings.gemini_api_key
        self.model_name = settings.gemini_model
        self.client = None
        
        logger.debug(f"Initializing Gemini service with model: {self.model_name}")
        
        if not self.api_key:
            logger.warning("GEMINI_API_KEY is not configured (empty or missing)")
            return
        
        if self.api_key == "PASTE_YOUR_GEMINI_API_KEY_HERE":
            logger.warning("GEMINI_API_KEY contains placeholder value - not a valid key")
            return
        
        try:
            logger.debug("Configuring Gemini API...")
            genai.configure(api_key=self.api_key)
            
            logger.debug(f"Creating GenerativeModel instance for model: {self.model_name}")
            self.client = genai.GenerativeModel(self.model_name)
            
            logger.info(f"Gemini client initialized successfully with model: {self.model_name}")
        except ValueError as e:
            logger.error(f"Invalid API key format or configuration: {str(e)}")
            self.client = None
        except Exception as e:
            logger.error(f"Failed to initialize Gemini client: {type(e).__name__}: {str(e)}", exc_info=True)
            self.client = None
    
    def is_available(self) -> bool:
        """Check if Gemini service is available."""
        available = self.client is not None and self.api_key != ""
        if not available:
            logger.debug("Gemini service is not available")
        return available
    
    async def generate_project_review(
        self,
        repo_info: Dict[str, Any],
        readme_content: Optional[str],
        structure: Dict[str, Any],
        repo_owner: str,
        repo_name: str
    ) -> Optional[AIReview]:
        """
        Generate AI-powered project review using Gemini.
        
        Args:
            repo_info: Repository metadata from GitHub
            readme_content: README file content
            structure: Repository structure information
            repo_owner: Repository owner
            repo_name: Repository name
            
        Returns:
            AIReview object or None if generation fails
        """
        if not self.is_available():
            logger.warning("Gemini service not available, skipping AI review")
            return None
        
        try:
            # Prepare project context
            project_context = self._prepare_project_context(
                repo_info,
                readme_content,
                structure,
                repo_owner,
                repo_name
            )
            
            # Create prompt
            prompt = f"""You are a senior software engineer reviewing a GitHub project for readiness.

Analyze this project and provide a structured review:

{project_context}

Provide your analysis in the following JSON format:
{{
  "project_understanding": "Brief explanation of what this project does (2-3 sentences)",
  "problem_statement": "What problem this project attempts to solve (1-2 sentences)",
  "main_functionality": "Key functionality and features (2-3 sentences)",
  "technical_strengths": ["strength1", "strength2", "strength3"],
  "missing_information": ["missing1", "missing2"],
  "improvement_suggestions": ["suggestion1", "suggestion2", "suggestion3"],
  "next_steps": ["step1", "step2", "step3"]
}}

Base your analysis ONLY on the provided information. Do not invent features or capabilities.
If information is unclear or missing, mention it in missing_information.
Be constructive and specific in your suggestions."""

            # Generate response
            logger.debug(f"Sending project review request to Gemini API (model: {self.model_name})")
            response = self.client.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=2000,
                )
            )
            
            logger.debug(f"Received response from Gemini API, parsing JSON...")
            
            # Parse response
            response_text = response.text.strip()
            
            # Extract JSON from response
            import json
            import re
            
            # Try to find JSON in the response
            json_match = re.search(r'\{[\s\S]*\}', response_text)
            if json_match:
                json_str = json_match.group(0)
                data = json.loads(json_str)
                
                # Create AIReview object
                ai_review = AIReview(
                    project_understanding=data.get("project_understanding", "Analysis not available"),
                    problem_statement=data.get("problem_statement", "Not specified in documentation"),
                    main_functionality=data.get("main_functionality", "Not clearly documented"),
                    technical_strengths=data.get("technical_strengths", []),
                    missing_information=data.get("missing_information", []),
                    improvement_suggestions=data.get("improvement_suggestions", []),
                    next_steps=data.get("next_steps", [])
                )
                
                logger.info(f"Project review generated successfully for {repo_owner}/{repo_name}")
                return ai_review
            else:
                logger.warning(f"Could not extract JSON from Gemini response: {response_text[:200]}")
                return None
                
        except Exception as e:
            logger.error(f"Error generating project review: {type(e).__name__}: {str(e)}", exc_info=True)
            return None
    
    async def generate_demo_script(
        self,
        repo_info: Dict[str, Any],
        readme_content: Optional[str],
        ai_review: Optional[AIReview],
        repo_owner: str,
        repo_name: str
    ) -> Optional[DemoScript]:
        """
        Generate a 2-minute demo script using Gemini.
        
        Args:
            repo_info: Repository metadata
            readme_content: README content
            ai_review: Previous AI review if available
            repo_owner: Repository owner
            repo_name: Repository name
            
        Returns:
            DemoScript object or None if generation fails
        """
        if not self.is_available():
            logger.warning("Gemini service not available, cannot generate demo script")
            return None
        
        try:
            # Prepare context
            context = f"""Project: {repo_name} by {repo_owner}
Description: {repo_info.get('description', 'No description provided')}
Language: {repo_info.get('language', 'Not specified')}

"""
            if readme_content:
                # Truncate README if too long
                truncated_readme = readme_content[:3000] if len(readme_content) > 3000 else readme_content
                context += f"README Content:\n{truncated_readme}\n\n"
            
            if ai_review:
                context += f"""Project Understanding: {ai_review.project_understanding}
Problem Statement: {ai_review.problem_statement}
Main Functionality: {ai_review.main_functionality}
"""
            
            prompt = f"""Create a concise 2-minute project demonstration script for a technical presentation.

{context}

The script should follow this exact structure with strict timing:
1. Introduction (15 seconds)
2. Problem Statement (20 seconds)
3. Solution Overview (25 seconds)
4. Live Demonstration (40 seconds)
5. Technology and Implementation (10 seconds)
6. Conclusion (10 seconds)

Provide the script in JSON format:
{{
  "introduction": "15-second introduction text",
  "problem_statement": "20-second problem statement text",
  "solution_overview": "25-second solution overview text",
  "live_demonstration": "40-second live demo walkthrough text",
  "technology_implementation": "10-second technology overview text",
  "conclusion": "10-second conclusion text",
  "full_script": "Complete script with all sections combined"
}}

Make it engaging, specific to this project, and suitable for a technical audience.
Base the script ONLY on verified project information."""

            logger.debug(f"Sending demo script request to Gemini API (model: {self.model_name})")
            response = self.client.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.4,
                    max_output_tokens=2000,
                )
            )
            
            logger.debug(f"Received response from Gemini API, parsing JSON...")
            response_text = response.text.strip()
            
            # Extract JSON from response
            import json
            import re
            
            json_match = re.search(r'\{[\s\S]*\}', response_text)
            if json_match:
                json_str = json_match.group(0)
                data = json.loads(json_str)
                
                # Build full script if not provided
                if not data.get("full_script"):
                    full_script = f"""Introduction (15s):
{data.get('introduction', '')}

Problem Statement (20s):
{data.get('problem_statement', '')}

Solution Overview (25s):
{data.get('solution_overview', '')}

Live Demonstration (40s):
{data.get('live_demonstration', '')}

Technology & Implementation (10s):
{data.get('technology_implementation', '')}

Conclusion (10s):
{data.get('conclusion', '')}"""
                else:
                    full_script = data.get("full_script")
                
                demo_script = DemoScript(
                    introduction=data.get("introduction", ""),
                    problem_statement=data.get("problem_statement", ""),
                    solution_overview=data.get("solution_overview", ""),
                    live_demonstration=data.get("live_demonstration", ""),
                    technology_implementation=data.get("technology_implementation", ""),
                    conclusion=data.get("conclusion", ""),
                    full_script=full_script
                )
                
                logger.info(f"Demo script generated successfully for {repo_owner}/{repo_name}")
                return demo_script
            else:
                logger.warning(f"Could not extract JSON from Gemini demo script response: {response_text[:200]}")
                return None
                
        except Exception as e:
            logger.error(f"Error generating demo script: {type(e).__name__}: {str(e)}", exc_info=True)
            return None
    
    def _prepare_project_context(
        self,
        repo_info: Dict[str, Any],
        readme_content: Optional[str],
        structure: Dict[str, Any],
        repo_owner: str,
        repo_name: str
    ) -> str:
        """Prepare project context for AI analysis."""
        context = f"""Project: {repo_name}
Owner: {repo_owner}
Description: {repo_info.get('description', 'No description provided')}
Primary Language: {repo_info.get('language', 'Not specified')}
Stars: {repo_info.get('stargazers_count', 0)}
Forks: {repo_info.get('forks_count', 0)}
Open Issues: {repo_info.get('open_issues_count', 0)}

Repository Structure:
- Files in root: {', '.join(structure.get('files', [])[:20])}
- Directories: {', '.join(structure.get('directories', [])[:20])}

"""
        
        if readme_content:
            # Truncate README if too long
            truncated_readme = readme_content[:4000] if len(readme_content) > 4000 else readme_content
            context += f"README Content:\n{truncated_readme}\n"
        else:
            context += "README: Not found\n"
        
        return context

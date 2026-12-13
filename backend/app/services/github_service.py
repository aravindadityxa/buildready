"""GitHub API integration service."""
import httpx
import logging
from typing import Dict, Any, Optional, List
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class GitHubService:
    """Service for interacting with GitHub API."""
    
    def __init__(self):
        self.base_url = settings.github_api_base_url
        self.timeout = settings.request_timeout
        self.max_files = settings.max_files_to_fetch
        self.max_file_size = settings.max_file_size
        self.github_token = settings.github_token
        self.headers = self._build_headers()
    
    def _build_headers(self) -> Dict[str, str]:
        """Build headers for GitHub API requests."""
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "BuildReady-Bot/1.0"
        }
        if self.github_token:
            headers["Authorization"] = f"token {self.github_token}"
        return headers
    
    async def get_repository_info(self, owner: str, repo: str) -> Optional[Dict[str, Any]]:
        """
        Get repository metadata from GitHub API.
        
        Args:
            owner: Repository owner
            repo: Repository name
            
        Returns:
            Repository metadata dict or None if error
        """
        try:
            url = f"{self.base_url}/repos/{owner}/{repo}"
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 404:
                    logger.warning(f"Repository not found: {owner}/{repo}")
                    return None
                
                if response.status_code == 403:
                    logger.warning(f"GitHub API rate limit or access denied: {owner}/{repo}")
                    return None
                
                response.raise_for_status()
                return response.json()
                
        except httpx.HTTPError as e:
            logger.error(f"HTTP error fetching repository info: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Error fetching repository info: {str(e)}")
            return None
    
    async def get_repository_contents(
        self, 
        owner: str, 
        repo: str, 
        path: str = ""
    ) -> Optional[List[Dict[str, Any]]]:
        """
        Get repository contents at a specific path.
        
        Args:
            owner: Repository owner
            repo: Repository name
            path: Path within repository (default: root)
            
        Returns:
            List of content items or None if error
        """
        try:
            url = f"{self.base_url}/repos/{owner}/{repo}/contents/{path}"
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 404:
                    logger.info(f"Path not found: {owner}/{repo}/{path}")
                    return None
                
                response.raise_for_status()
                return response.json()
                
        except httpx.HTTPError as e:
            logger.error(f"HTTP error fetching contents: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Error fetching contents: {str(e)}")
            return None
    
    async def get_file_content(
        self, 
        owner: str, 
        repo: str, 
        path: str
    ) -> Optional[str]:
        """
        Get content of a specific file.
        
        Args:
            owner: Repository owner
            repo: Repository name
            path: File path
            
        Returns:
            File content as string or None if error
        """
        try:
            url = f"{self.base_url}/repos/{owner}/{repo}/contents/{path}"
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url, headers=self.headers)
                
                if response.status_code == 404:
                    return None
                
                response.raise_for_status()
                data = response.json()
                
                # Check file size
                if data.get("size", 0) > self.max_file_size:
                    logger.warning(f"File too large: {path} ({data.get('size')} bytes)")
                    return None
                
                # Decode content if it's base64 encoded
                if data.get("encoding") == "base64":
                    import base64
                    content = base64.b64decode(data.get("content", "")).decode("utf-8", errors="ignore")
                    return content
                
                return data.get("content", "")
                
        except httpx.HTTPError as e:
            logger.error(f"HTTP error fetching file: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Error fetching file content: {str(e)}")
            return None
    
    async def get_readme(self, owner: str, repo: str) -> Optional[str]:
        """
        Get README.md content.
        
        Args:
            owner: Repository owner
            repo: Repository name
            
        Returns:
            README content or None
        """
        readme_names = ["README.md", "readme.md", "README", "readme"]
        
        for readme_name in readme_names:
            content = await self.get_file_content(owner, repo, readme_name)
            if content:
                return content
        
        return None
    
    async def check_file_exists(self, owner: str, repo: str, path: str) -> bool:
        """
        Check if a file exists in the repository.
        
        Args:
            owner: Repository owner
            repo: Repository name
            path: File path
            
        Returns:
            True if file exists, False otherwise
        """
        try:
            url = f"{self.base_url}/repos/{owner}/{repo}/contents/{path}"
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url, headers=self.headers)
                return response.status_code == 200
        except Exception:
            return False
    
    async def get_repository_structure(
        self, 
        owner: str, 
        repo: str
    ) -> Dict[str, Any]:
        """
        Get repository structure information.
        
        Args:
            owner: Repository owner
            repo: Repository name
            
        Returns:
            Dict with repository structure info
        """
        root_contents = await self.get_repository_contents(owner, repo, "")
        
        if not root_contents:
            return {"files": [], "directories": []}
        
        files = []
        directories = []
        
        for item in root_contents:
            if item.get("type") == "file":
                files.append(item.get("name"))
            elif item.get("type") == "dir":
                directories.append(item.get("name"))
        
        return {
            "files": files,
            "directories": directories,
            "total_items": len(root_contents)
        }

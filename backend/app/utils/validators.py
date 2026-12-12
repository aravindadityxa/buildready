"""Validation utilities for URLs and inputs."""
import re
from urllib.parse import urlparse
from typing import Tuple, Optional


def validate_github_url(url: str) -> Tuple[bool, Optional[str], Optional[str], Optional[str]]:
    """
    Validate GitHub repository URL and extract owner and repo name.
    
    Args:
        url: GitHub repository URL
        
    Returns:
        Tuple of (is_valid, owner, repo_name, error_message)
    """
    if not url:
        return False, None, None, "URL cannot be empty"
    
    # Clean up the URL
    url = url.strip().rstrip('/')
    
    # Pattern for GitHub URLs
    patterns = [
        r'^https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?$',
        r'^github\.com/([^/]+)/([^/]+?)(?:\.git)?$',
        r'^git@github\.com:([^/]+)/([^/]+?)(?:\.git)?$',
    ]
    
    for pattern in patterns:
        match = re.match(pattern, url, re.IGNORECASE)
        if match:
            owner = match.group(1)
            repo_name = match.group(2)
            
            # Validate owner and repo name
            if not owner or not repo_name:
                return False, None, None, "Invalid owner or repository name"
            
            # Check for valid characters
            if not re.match(r'^[a-zA-Z0-9._-]+$', owner):
                return False, None, None, f"Invalid owner name: {owner}"
            
            if not re.match(r'^[a-zA-Z0-9._-]+$', repo_name):
                return False, None, None, f"Invalid repository name: {repo_name}"
            
            return True, owner, repo_name, None
    
    return False, None, None, "Invalid GitHub URL format. Expected: https://github.com/owner/repo"


def validate_deployment_url(url: str) -> Tuple[bool, Optional[str]]:
    """
    Validate deployment URL for safety (SSRF protection).
    
    Args:
        url: Deployment URL to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not url:
        return False, "URL cannot be empty"
    
    try:
        parsed = urlparse(url)
        
        # Check scheme
        if parsed.scheme not in ['http', 'https']:
            return False, "Only HTTP and HTTPS protocols are allowed"
        
        # Check if hostname exists
        if not parsed.netloc:
            return False, "Invalid URL: missing hostname"
        
        hostname = parsed.hostname
        if not hostname:
            return False, "Invalid URL: could not extract hostname"
        
        # Block localhost and private IP ranges
        blocked_patterns = [
            r'^localhost$',
            r'^127\.',
            r'^0\.',
            r'^10\.',
            r'^172\.(1[6-9]|2[0-9]|3[0-1])\.',
            r'^192\.168\.',
            r'^169\.254\.',
            r'^::1$',
            r'^fc00:',
            r'^fe80:',
        ]
        
        for pattern in blocked_patterns:
            if re.match(pattern, hostname, re.IGNORECASE):
                return False, f"Access to private/local addresses is not allowed: {hostname}"
        
        # Block suspicious hostnames
        if hostname.startswith('.') or hostname.endswith('.'):
            return False, "Invalid hostname format"
        
        return True, None
        
    except Exception as e:
        return False, f"URL parsing error: {str(e)}"


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove path separators and special characters
    filename = re.sub(r'[^\w\s.-]', '', filename)
    filename = re.sub(r'\.\.+', '.', filename)
    return filename.strip()

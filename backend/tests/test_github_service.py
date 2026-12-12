"""Tests for GitHub service."""
import pytest
from unittest.mock import AsyncMock, MagicMock
from app.services.github_service import GitHubService


class TestGitHubService:
    """Tests for GitHub API integration."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.service = GitHubService()
    
    def test_initialization(self):
        """Test service initialization."""
        assert self.service.base_url == "https://api.github.com"
        assert self.service.timeout > 0
        assert self.service.max_files > 0
    
    def test_base_url_configuration(self):
        """Test that base URL is correctly configured."""
        assert self.service.base_url.startswith("https://")
        assert "github.com" in self.service.base_url
    
    def test_timeout_configuration(self):
        """Test that timeout is reasonable."""
        assert self.service.timeout >= 10
        assert self.service.timeout <= 60


class TestGitHubURLParsing:
    """Tests for GitHub URL parsing logic."""
    
    def test_owner_repo_extraction(self):
        """Test extracting owner and repo from URL."""
        # This would test the validator which we already have tests for
        from app.utils.validators import validate_github_url
        
        is_valid, owner, repo, error = validate_github_url("https://github.com/owner/repo")
        assert is_valid
        assert owner == "owner"
        assert repo == "repo"

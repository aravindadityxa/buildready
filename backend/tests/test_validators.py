"""Tests for validator utilities."""
import pytest
from app.utils.validators import validate_github_url, validate_deployment_url


class TestGitHubURLValidator:
    """Tests for GitHub URL validation."""
    
    def test_valid_https_url(self):
        """Test valid HTTPS GitHub URL."""
        is_valid, owner, repo, error = validate_github_url("https://github.com/username/project")
        assert is_valid is True
        assert owner == "username"
        assert repo == "project"
        assert error is None
    
    def test_valid_http_url(self):
        """Test valid HTTP GitHub URL."""
        is_valid, owner, repo, error = validate_github_url("http://github.com/username/project")
        assert is_valid is True
        assert owner == "username"
        assert repo == "project"
    
    def test_url_with_git_extension(self):
        """Test URL with .git extension."""
        is_valid, owner, repo, error = validate_github_url("https://github.com/username/project.git")
        assert is_valid is True
        assert owner == "username"
        assert repo == "project"
    
    def test_url_without_protocol(self):
        """Test URL without protocol."""
        is_valid, owner, repo, error = validate_github_url("github.com/username/project")
        assert is_valid is True
        assert owner == "username"
        assert repo == "project"
    
    def test_invalid_url_format(self):
        """Test invalid URL format."""
        is_valid, owner, repo, error = validate_github_url("https://gitlab.com/username/project")
        assert is_valid is False
        assert owner is None
        assert repo is None
        assert error is not None
    
    def test_empty_url(self):
        """Test empty URL."""
        is_valid, owner, repo, error = validate_github_url("")
        assert is_valid is False
        assert error == "URL cannot be empty"
    
    def test_url_with_trailing_slash(self):
        """Test URL with trailing slash."""
        is_valid, owner, repo, error = validate_github_url("https://github.com/username/project/")
        assert is_valid is True
        assert owner == "username"
        assert repo == "project"


class TestDeploymentURLValidator:
    """Tests for deployment URL validation."""
    
    def test_valid_https_url(self):
        """Test valid HTTPS URL."""
        is_valid, error = validate_deployment_url("https://example.com")
        assert is_valid is True
        assert error is None
    
    def test_valid_http_url(self):
        """Test valid HTTP URL."""
        is_valid, error = validate_deployment_url("http://example.com")
        assert is_valid is True
        assert error is None
    
    def test_localhost_blocked(self):
        """Test that localhost is blocked."""
        is_valid, error = validate_deployment_url("http://localhost:3000")
        assert is_valid is False
        assert "private/local" in error.lower()
    
    def test_private_ip_blocked(self):
        """Test that private IPs are blocked."""
        private_ips = [
            "http://127.0.0.1",
            "http://10.0.0.1",
            "http://172.16.0.1",
            "http://192.168.1.1",
        ]
        for url in private_ips:
            is_valid, error = validate_deployment_url(url)
            assert is_valid is False
            assert "private/local" in error.lower()
    
    def test_invalid_scheme(self):
        """Test that invalid schemes are rejected."""
        is_valid, error = validate_deployment_url("ftp://example.com")
        assert is_valid is False
        assert "http" in error.lower()
    
    def test_empty_url(self):
        """Test empty URL."""
        is_valid, error = validate_deployment_url("")
        assert is_valid is False
        assert error == "URL cannot be empty"


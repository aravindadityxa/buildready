"""Integration tests for API endpoints."""
import pytest


class TestHealthEndpoint:
    """Tests for health check endpoint."""
    
    def test_health_check(self, client):
        """Test health check endpoint returns 200."""
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns API info."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "BuildReady" in data["message"]


class TestProjectsEndpoint:
    """Tests for projects endpoint."""
    
    def test_get_projects_empty(self, client):
        """Test getting projects returns list."""
        response = client.get("/api/projects")
        assert response.status_code == 200
        data = response.json()
        assert "projects" in data
        assert "total" in data
        assert isinstance(data["projects"], list)
        assert isinstance(data["total"], int)
    
    def test_get_nonexistent_project(self, client):
        """Test getting non-existent project returns 404."""
        response = client.get("/api/projects/999999")
        assert response.status_code == 404


class TestAnalysisEndpoint:
    """Tests for analysis endpoint."""
    
    def test_analyze_invalid_url(self, client):
        """Test analysis with invalid URL returns 400."""
        response = client.post(
            "/api/analyze",
            json={"repository_url": "not-a-valid-url"}
        )
        assert response.status_code == 400
    
    def test_analyze_missing_url(self, client):
        """Test analysis without URL returns 422."""
        response = client.post("/api/analyze", json={})
        assert response.status_code == 422


class TestDeploymentEndpoint:
    """Tests for deployment checking endpoint."""
    
    def test_check_deployment_invalid_url(self, client):
        """Test deployment check with invalid URL."""
        response = client.post(
            "/api/check-deployment",
            json={"url": "not-a-url"}
        )
        # Should return 200 with error in response
        assert response.status_code == 200
        data = response.json()
        assert data["reachable"] is False
    
    def test_check_deployment_localhost_blocked(self, client):
        """Test that localhost URLs are blocked."""
        response = client.post(
            "/api/check-deployment",
            json={"url": "http://localhost:3000"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["reachable"] is False
        assert any("private" in issue.lower() for issue in data["issues"])

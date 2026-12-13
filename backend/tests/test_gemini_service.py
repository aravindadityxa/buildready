"""Tests for Gemini AI service."""
import pytest
import os
from unittest.mock import patch, MagicMock, AsyncMock
import json
from app.services.gemini_service import GeminiService
from app.config import get_settings
from app.schemas.analysis import AIReview, DemoScript


class TestGeminiServiceConfiguration:
    """Test Gemini service configuration and model selection."""
    
    def test_gemini_model_is_configured(self):
        """Verify that the Gemini model is set to gemini-3.8-flash."""
        settings = get_settings()
        assert settings.gemini_model == "gemini-3.8-flash", \
            f"Expected gemini-3.8-flash but got {settings.gemini_model}"
    
    def test_gemini_service_initialization_with_missing_key(self):
        """Test that GeminiService handles missing API key gracefully."""
        # Temporarily set API key to empty
        with patch('app.services.gemini_service.settings') as mock_settings:
            mock_settings.gemini_api_key = ""
            mock_settings.gemini_model = "gemini-3.8-flash"
            
            service = GeminiService()
            assert not service.is_available(), \
                "Service should not be available without API key"
    
    def test_gemini_service_initialization_with_placeholder_key(self):
        """Test that GeminiService rejects placeholder API key."""
        with patch('app.services.gemini_service.settings') as mock_settings:
            mock_settings.gemini_api_key = "PASTE_YOUR_GEMINI_API_KEY_HERE"
            mock_settings.gemini_model = "gemini-3.8-flash"
            
            service = GeminiService()
            assert not service.is_available(), \
                "Service should not be available with placeholder API key"
    
    def test_gemini_service_model_name_attribute(self):
        """Verify that GeminiService stores the model name correctly."""
        with patch('app.services.gemini_service.settings') as mock_settings:
            mock_settings.gemini_api_key = "test_key_123"
            mock_settings.gemini_model = "gemini-3.8-flash"
            
            with patch('app.services.gemini_service.genai.configure') as mock_configure:
                with patch('app.services.gemini_service.genai.GenerativeModel') as mock_model:
                    mock_instance = MagicMock()
                    mock_model.return_value = mock_instance
                    
                    service = GeminiService()
                    
                    # Verify the model name was passed to GenerativeModel
                    mock_model.assert_called_once_with("gemini-3.8-flash")
                    assert service.model_name == "gemini-3.8-flash"


class TestGeminiServiceResponseHandling:
    """Test that Gemini service handles API responses correctly."""
    
    @pytest.mark.asyncio
    async def test_project_review_json_parsing(self):
        """Test that project review properly parses Gemini API response."""
        with patch('app.services.gemini_service.settings') as mock_settings:
            mock_settings.gemini_api_key = "test_key_123"
            mock_settings.gemini_model = "gemini-3.8-flash"
            
            with patch('app.services.gemini_service.genai.configure'):
                with patch('app.services.gemini_service.genai.GenerativeModel') as mock_model_class:
                    mock_client = MagicMock()
                    mock_model_class.return_value = mock_client
                    
                    # Mock the generate_content response with valid JSON
                    mock_response = MagicMock()
                    mock_response.text = '''{
                        "project_understanding": "This is a test project",
                        "problem_statement": "It solves a real problem",
                        "main_functionality": "It has great features",
                        "technical_strengths": ["strength1", "strength2"],
                        "missing_information": ["info1"],
                        "improvement_suggestions": ["suggestion1"],
                        "next_steps": ["step1"]
                    }'''
                    mock_client.generate_content.return_value = mock_response
                    
                    service = GeminiService()
                    service.client = mock_client
                    
                    result = await service.generate_project_review(
                        {"description": "test", "language": "Python"},
                        "# README",
                        {"files": [], "directories": []},
                        "owner",
                        "repo"
                    )
                    
                    assert result is not None, "Result should not be None"
                    assert isinstance(result, AIReview)
                    assert result.project_understanding == "This is a test project"
                    assert result.problem_statement == "It solves a real problem"
                    assert "strength1" in result.technical_strengths
    
    @pytest.mark.asyncio
    async def test_demo_script_json_parsing(self):
        """Test that demo script properly parses Gemini API response."""
        with patch('app.services.gemini_service.settings') as mock_settings:
            mock_settings.gemini_api_key = "test_key_123"
            mock_settings.gemini_model = "gemini-3.8-flash"
            
            with patch('app.services.gemini_service.genai.configure'):
                with patch('app.services.gemini_service.genai.GenerativeModel') as mock_model_class:
                    mock_client = MagicMock()
                    mock_model_class.return_value = mock_client
                    
                    # Mock the generate_content response with valid JSON
                    mock_response = MagicMock()
                    mock_response.text = '''{
                        "introduction": "15 second intro",
                        "problem_statement": "20 second problem",
                        "solution_overview": "25 second solution",
                        "live_demonstration": "40 second demo",
                        "technology_implementation": "10 second tech",
                        "conclusion": "10 second conclusion",
                        "full_script": "Complete script here"
                    }'''
                    mock_client.generate_content.return_value = mock_response
                    
                    service = GeminiService()
                    service.client = mock_client
                    
                    result = await service.generate_demo_script(
                        {"description": "test", "language": "Python"},
                        "# README",
                        None,
                        "owner",
                        "repo"
                    )
                    
                    assert result is not None, "Result should not be None"
                    assert isinstance(result, DemoScript)
                    assert result.introduction == "15 second intro"
                    assert result.full_script == "Complete script here"
    
    @pytest.mark.asyncio
    async def test_project_review_handles_missing_json(self):
        """Test that project review handles response without JSON gracefully."""
        with patch('app.services.gemini_service.settings') as mock_settings:
            mock_settings.gemini_api_key = "test_key_123"
            mock_settings.gemini_model = "gemini-3.8-flash"
            
            with patch('app.services.gemini_service.genai.configure'):
                with patch('app.services.gemini_service.genai.GenerativeModel') as mock_model_class:
                    mock_client = MagicMock()
                    mock_model_class.return_value = mock_client
                    
                    # Mock the generate_content response without JSON
                    mock_response = MagicMock()
                    mock_response.text = "This is not valid JSON"
                    mock_client.generate_content.return_value = mock_response
                    
                    service = GeminiService()
                    service.client = mock_client
                    
                    result = await service.generate_project_review(
                        {"description": "test", "language": "Python"},
                        "# README",
                        {"files": [], "directories": []},
                        "owner",
                        "repo"
                    )
                    
                    assert result is None, "Result should be None when JSON parsing fails"
    
    @pytest.mark.asyncio
    async def test_demo_script_builds_full_script_if_missing(self):
        """Test that demo script builds full_script if not provided by API."""
        with patch('app.services.gemini_service.settings') as mock_settings:
            mock_settings.gemini_api_key = "test_key_123"
            mock_settings.gemini_model = "gemini-3.8-flash"
            
            with patch('app.services.gemini_service.genai.configure'):
                with patch('app.services.gemini_service.genai.GenerativeModel') as mock_model_class:
                    mock_client = MagicMock()
                    mock_model_class.return_value = mock_client
                    
                    # Mock response without full_script
                    mock_response = MagicMock()
                    mock_response.text = '''{
                        "introduction": "15 second intro",
                        "problem_statement": "20 second problem",
                        "solution_overview": "25 second solution",
                        "live_demonstration": "40 second demo",
                        "technology_implementation": "10 second tech",
                        "conclusion": "10 second conclusion"
                    }'''
                    mock_client.generate_content.return_value = mock_response
                    
                    service = GeminiService()
                    service.client = mock_client
                    
                    result = await service.generate_demo_script(
                        {"description": "test", "language": "Python"},
                        "# README",
                        None,
                        "owner",
                        "repo"
                    )
                    
                    assert result is not None
                    assert result.full_script is not None
                    assert "15 second intro" in result.full_script
                    assert "Introduction (15s):" in result.full_script


class TestGeminiServiceErrorHandling:
    """Test that Gemini service handles API errors properly."""
    
    @pytest.mark.asyncio
    async def test_project_review_handles_api_error(self):
        """Test that project review handles API errors gracefully."""
        with patch('app.services.gemini_service.settings') as mock_settings:
            mock_settings.gemini_api_key = "test_key_123"
            mock_settings.gemini_model = "gemini-3.8-flash"
            
            with patch('app.services.gemini_service.genai.configure'):
                with patch('app.services.gemini_service.genai.GenerativeModel') as mock_model_class:
                    mock_client = MagicMock()
                    mock_model_class.return_value = mock_client
                    
                    # Mock generate_content to raise an error
                    mock_client.generate_content.side_effect = Exception("API Error: 404 model not found")
                    
                    service = GeminiService()
                    service.client = mock_client
                    
                    result = await service.generate_project_review(
                        {"description": "test", "language": "Python"},
                        "# README",
                        {"files": [], "directories": []},
                        "owner",
                        "repo"
                    )
                    
                    assert result is None, "Result should be None on API error"
    
    @pytest.mark.asyncio
    async def test_demo_script_handles_api_error(self):
        """Test that demo script handles API errors gracefully."""
        with patch('app.services.gemini_service.settings') as mock_settings:
            mock_settings.gemini_api_key = "test_key_123"
            mock_settings.gemini_model = "gemini-3.8-flash"
            
            with patch('app.services.gemini_service.genai.configure'):
                with patch('app.services.gemini_service.genai.GenerativeModel') as mock_model_class:
                    mock_client = MagicMock()
                    mock_model_class.return_value = mock_client
                    
                    # Mock generate_content to raise an error
                    mock_client.generate_content.side_effect = Exception("API Error: Quota exceeded")
                    
                    service = GeminiService()
                    service.client = mock_client
                    
                    result = await service.generate_demo_script(
                        {"description": "test", "language": "Python"},
                        "# README",
                        None,
                        "owner",
                        "repo"
                    )
                    
                    assert result is None, "Result should be None on API error"

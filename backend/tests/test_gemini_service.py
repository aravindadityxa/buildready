"""Tests for Gemini AI service."""
import pytest
import os
from unittest.mock import patch, MagicMock, AsyncMock
import json
from app.services.gemini_service import GeminiService, extract_json_from_text
from app.config import get_settings
from app.schemas.analysis import AIReview, DemoScript


class TestJSONExtraction:
    """Test robust JSON extraction functionality."""
    
    def test_extract_plain_json(self):
        """Test extraction of plain JSON response."""
        json_text = '{"introduction": "test", "conclusion": "done"}'
        result = extract_json_from_text(json_text)
        assert result is not None
        assert result["introduction"] == "test"
        assert result["conclusion"] == "done"
    
    def test_extract_json_with_json_fence(self):
        """Test extraction of JSON wrapped in ```json ... ``` fences."""
        response = '''```json
{
  "introduction": "Here is the intro",
  "conclusion": "Here is the conclusion"
}
```'''
        result = extract_json_from_text(response)
        assert result is not None
        assert result["introduction"] == "Here is the intro"
        assert result["conclusion"] == "Here is the conclusion"
    
    def test_extract_json_with_generic_fence(self):
        """Test extraction of JSON wrapped in generic ``` ... ``` fences."""
        response = '''```
{
  "introduction": "Generic fence test",
  "conclusion": "Works too"
}
```'''
        result = extract_json_from_text(response)
        assert result is not None
        assert result["introduction"] == "Generic fence test"
    
    def test_extract_json_with_surrounding_text(self):
        """Test extraction of JSON surrounded by explanatory text."""
        response = '''Here is the demo script for your project:

{
  "introduction": "Introduction text",
  "problem_statement": "Problem text",
  "solution_overview": "Solution text",
  "live_demonstration": "Demo text",
  "technology_implementation": "Tech text",
  "conclusion": "Conclusion text",
  "full_script": "Full script here"
}

I hope this helps!'''
        result = extract_json_from_text(response)
        assert result is not None
        assert result["introduction"] == "Introduction text"
        assert result["full_script"] == "Full script here"
    
    def test_extract_json_handles_invalid_json(self):
        """Test that invalid JSON returns None gracefully."""
        invalid_json = '{"incomplete": "json"'
        result = extract_json_from_text(invalid_json)
        assert result is None
    
    def test_extract_json_handles_empty_text(self):
        """Test that empty text returns None."""
        result = extract_json_from_text("")
        assert result is None
    
    def test_extract_json_prioritizes_largest_match(self):
        """Test that the largest JSON object is extracted."""
        response = '''Small: {"key": "value"}
Larger: {"introduction": "text", "conclusion": "done", "extra": "field"}'''
        result = extract_json_from_text(response)
        assert result is not None
        # Should match the larger one
        assert len(result) >= 2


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
    async def test_project_review_with_fenced_json(self):
        """Test that project review handles JSON wrapped in code fences."""
        with patch('app.services.gemini_service.settings') as mock_settings:
            mock_settings.gemini_api_key = "test_key_123"
            mock_settings.gemini_model = "gemini-3.8-flash"
            
            with patch('app.services.gemini_service.genai.configure'):
                with patch('app.services.gemini_service.genai.GenerativeModel') as mock_model_class:
                    mock_client = MagicMock()
                    mock_model_class.return_value = mock_client
                    
                    # Mock response with JSON in code fences
                    mock_response = MagicMock()
                    mock_response.text = '''```json
{
  "project_understanding": "This is a test project",
  "problem_statement": "It solves a real problem",
  "main_functionality": "It has great features",
  "technical_strengths": ["strength1", "strength2"],
  "missing_information": ["info1"],
  "improvement_suggestions": ["suggestion1"],
  "next_steps": ["step1"]
}
```'''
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
    
    @pytest.mark.asyncio
    async def test_demo_script_with_text_and_json(self):
        """Test that demo script handles JSON surrounded by text."""
        with patch('app.services.gemini_service.settings') as mock_settings:
            mock_settings.gemini_api_key = "test_key_123"
            mock_settings.gemini_model = "gemini-3.8-flash"
            
            with patch('app.services.gemini_service.genai.configure'):
                with patch('app.services.gemini_service.genai.GenerativeModel') as mock_model_class:
                    mock_client = MagicMock()
                    mock_model_class.return_value = mock_client
                    
                    # Mock response with text around JSON
                    mock_response = MagicMock()
                    mock_response.text = '''Here is your demo script:

{
  "introduction": "15 second intro",
  "problem_statement": "20 second problem",
  "solution_overview": "25 second solution",
  "live_demonstration": "40 second demo",
  "technology_implementation": "10 second tech",
  "conclusion": "10 second conclusion",
  "full_script": "Complete script here"
}

Enjoy!'''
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
    async def test_demo_script_validates_required_fields(self):
        """Test that demo script validates all required fields are present."""
        with patch('app.services.gemini_service.settings') as mock_settings:
            mock_settings.gemini_api_key = "test_key_123"
            mock_settings.gemini_model = "gemini-3.8-flash"
            
            with patch('app.services.gemini_service.genai.configure'):
                with patch('app.services.gemini_service.genai.GenerativeModel') as mock_model_class:
                    mock_client = MagicMock()
                    mock_model_class.return_value = mock_client
                    
                    # Mock response with missing fields
                    mock_response = MagicMock()
                    mock_response.text = '''{
                        "introduction": "text"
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
                    
                    # Should still return a DemoScript with empty strings for missing fields
                    assert result is not None
                    assert isinstance(result, DemoScript)
                    assert result.introduction == "text"
                    assert result.problem_statement == ""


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

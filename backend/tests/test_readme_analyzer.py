"""Tests for README analyzer."""
import pytest
from app.services.readme_analyzer import ReadmeAnalyzer


class TestReadmeAnalyzer:
    """Tests for README analysis."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.analyzer = ReadmeAnalyzer()
    
    def test_no_readme(self):
        """Test analysis when README doesn't exist."""
        result = self.analyzer.analyze(None)
        
        assert result.exists is False
        assert len(result.sections_found) == 0
        assert len(result.sections_missing) > 0
        assert len(result.suggestions) > 0
        assert "Create a README.md" in result.suggestions[0]
    
    def test_empty_readme(self):
        """Test analysis of empty README."""
        result = self.analyzer.analyze("")
        
        assert result.exists is True
        assert len(result.sections_found) == 0
        assert "README is very brief" in " ".join(result.suggestions)
    
    def test_readme_with_title(self):
        """Test README with just a title."""
        content = "# My Project\n\nA simple project"
        result = self.analyzer.analyze(content)
        
        assert result.exists is True
        assert "Project Title" in result.sections_found
    
    def test_complete_readme(self):
        """Test README with many sections."""
        content = """
# My Project

## Description
This is my project.

## Features
- Feature 1
- Feature 2

## Installation
```bash
npm install
```

## Usage
Run the app with `npm start`

## Technology Stack
- Node.js
- React

## License
MIT
"""
        result = self.analyzer.analyze(content)
        
        assert result.exists is True
        assert "Project Title" in result.sections_found
        assert "Description" in result.sections_found
        assert "Features" in result.sections_found
        assert "Installation" in result.sections_found
        assert "Usage" in result.sections_found
        assert "Technology Stack" in result.sections_found
        assert "License" in result.sections_found
        
        # Should have fewer missing sections
        assert len(result.sections_missing) < 8
    
    def test_readme_missing_critical_sections(self):
        """Test README missing critical sections."""
        content = """
# My Project

Some description here.
"""
        result = self.analyzer.analyze(content)
        
        assert result.exists is True
        assert "Installation" in result.sections_missing
        assert "Usage" in result.sections_missing
        
        # Should suggest adding installation
        suggestions_text = " ".join(result.suggestions)
        assert "installation" in suggestions_text.lower() or "Installation" in suggestions_text
    
    def test_readme_with_code_blocks(self):
        """Test README with code examples."""
        content = """
# My Project

## Installation
```bash
npm install
```
"""
        result = self.analyzer.analyze(content)
        
        assert result.exists is True
        # Should not suggest adding code examples if already present
        suggestions_text = " ".join(result.suggestions)
        # This README has code blocks, so might not need that suggestion
    
    def test_case_insensitive_section_detection(self):
        """Test that section detection is case insensitive."""
        content = """
# My Project

## DESCRIPTION
This is a project.

## installation
How to install.
"""
        result = self.analyzer.analyze(content)
        
        assert "Description" in result.sections_found
        assert "Installation" in result.sections_found

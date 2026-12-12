"""Tests for deployment checker."""
import pytest
from app.utils.security import is_private_ip


class TestSecurityUtils:
    """Tests for security utilities."""
    
    def test_private_ipv4_detection(self):
        """Test detection of private IPv4 addresses."""
        private_ips = [
            "127.0.0.1",
            "127.1.1.1",
            "10.0.0.1",
            "10.255.255.255",
            "172.16.0.1",
            "172.31.255.255",
            "192.168.0.1",
            "192.168.255.255",
            "169.254.1.1",
            "0.0.0.0",
        ]
        
        for ip in private_ips:
            assert is_private_ip(ip) is True, f"{ip} should be detected as private"
    
    def test_public_ipv4_detection(self):
        """Test that public IPv4 addresses are not flagged as private."""
        public_ips = [
            "8.8.8.8",
            "1.1.1.1",
            "142.250.185.46",  # google.com
            "151.101.1.69",    # reddit.com
        ]
        
        for ip in public_ips:
            assert is_private_ip(ip) is False, f"{ip} should be detected as public"
    
    def test_localhost_detection(self):
        """Test that localhost is detected as private."""
        assert is_private_ip("127.0.0.1") is True
        assert is_private_ip("127.1.1.1") is True
    
    def test_link_local_detection(self):
        """Test that link-local addresses are detected as private."""
        assert is_private_ip("169.254.1.1") is True
        assert is_private_ip("169.254.255.255") is True
    
    def test_multicast_detection(self):
        """Test that multicast addresses are detected as private."""
        assert is_private_ip("224.0.0.1") is True
        assert is_private_ip("239.255.255.255") is True
    
    def test_reserved_detection(self):
        """Test that reserved addresses are detected as private."""
        assert is_private_ip("240.0.0.1") is True
        assert is_private_ip("255.255.255.255") is True

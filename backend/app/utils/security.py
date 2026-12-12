"""Security utilities."""
import socket
import ipaddress
from typing import Tuple


def is_private_ip(ip: str) -> bool:
    """
    Check if an IP address is private, reserved, or otherwise non-public.
    
    Args:
        ip: IP address string
        
    Returns:
        True if IP is private/reserved/non-public, False otherwise
    """
    try:
        ip_obj = ipaddress.ip_address(ip)
        
        # Check if it's not a global/public IP
        # This covers:
        # - Private addresses (10.x, 172.16-31.x, 192.168.x)
        # - Loopback (127.x)
        # - Link-local (169.254.x)
        # - Multicast (224-239.x)
        # - Reserved (240-255.x)
        # - Unspecified (0.0.0.0)
        # - And IPv6 equivalents
        if not ip_obj.is_global:
            return True
        
        # Additional check for multicast (is_global might not catch all)
        if ip_obj.is_multicast:
            return True
        
        # Additional check for reserved
        if ip_obj.is_reserved:
            return True
            
        return False
        
    except ValueError:
        # Invalid IP address format, treat as private for safety
        return True
    except Exception:
        # If we can't determine, treat as private for safety
        return True


def resolve_hostname(hostname: str) -> Tuple[bool, str]:
    """
    Resolve hostname to IP and check if it's safe.
    
    Args:
        hostname: Hostname to resolve
        
    Returns:
        Tuple of (is_safe, message)
    """
    try:
        # Resolve hostname to IP
        ip = socket.gethostbyname(hostname)
        
        # Check if resolved IP is private
        if is_private_ip(ip):
            return False, f"Hostname resolves to private IP: {ip}"
        
        return True, ip
        
    except socket.gaierror:
        return False, f"Could not resolve hostname: {hostname}"
    except Exception as e:
        return False, f"Error resolving hostname: {str(e)}"

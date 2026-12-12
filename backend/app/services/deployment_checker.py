"""Deployment URL checking service with SSRF protection."""
import httpx
import logging
import time
from typing import Optional
from app.config import get_settings
from app.schemas.analysis import DeploymentCheck
from app.utils.validators import validate_deployment_url
from app.utils.security import resolve_hostname, is_private_ip

logger = logging.getLogger(__name__)
settings = get_settings()


class DeploymentChecker:
    """Service for checking deployment URLs safely."""
    
    def __init__(self):
        self.timeout = settings.request_timeout
        self.max_response_size = 1024 * 100  # 100KB max
    
    async def check_deployment(self, url: str) -> DeploymentCheck:
        """
        Check if a deployment URL is reachable and responding.
        
        Args:
            url: Deployment URL to check
            
        Returns:
            DeploymentCheck object with results
        """
        issues = []
        
        is_valid, error_message = validate_deployment_url(url)
        if not is_valid:
            return DeploymentCheck(
                url=url,
                reachable=False,
                status_code=None,
                response_time=None,
                issues=[f"Invalid URL: {error_message}"]
            )
        
        from urllib.parse import urlparse
        try:
            parsed = urlparse(url)
            hostname = parsed.hostname
            
            if not hostname:
                return DeploymentCheck(
                    url=url,
                    reachable=False,
                    status_code=None,
                    response_time=None,
                    issues=["Could not extract hostname from URL"]
                )
            
            is_safe, result = resolve_hostname(hostname)
            if not is_safe:
                return DeploymentCheck(
                    url=url,
                    reachable=False,
                    status_code=None,
                    response_time=None,
                    issues=[f"Security check failed: {result}"]
                )
            
            return await self._perform_http_check(url, issues)
            
        except Exception as e:
            logger.error(f"Error checking deployment URL: {str(e)}", exc_info=True)
            return DeploymentCheck(
                url=url,
                reachable=False,
                status_code=None,
                response_time=None,
                issues=[f"Error checking URL: {str(e)}"]
            )
    
    async def _perform_http_check(self, url: str, issues: list) -> DeploymentCheck:
        """
        Perform actual HTTP request to check deployment.
        
        Args:
            url: URL to check
            issues: List to append issues to
            
        Returns:
            DeploymentCheck object
        """
        try:
            start_time = time.time()
            
            # Configure HTTP client with safety measures
            async with httpx.AsyncClient(
                timeout=self.timeout,
                follow_redirects=True,
                max_redirects=5,
                limits=httpx.Limits(max_connections=1, max_keepalive_connections=0)
            ) as client:
                # Make HEAD request first (lighter than GET)
                try:
                    response = await client.head(url)
                    status_code = response.status_code
                except httpx.HTTPError:
                    # If HEAD fails, try GET
                    response = await client.get(url, headers={
                        "User-Agent": "BuildReady-Bot/1.0"
                    })
                    status_code = response.status_code
                
                response_time = (time.time() - start_time) * 1000  # Convert to ms
                
                # Check if redirected to a private IP
                if response.url != url:
                    final_url = str(response.url)
                    from urllib.parse import urlparse
                    final_hostname = urlparse(final_url).hostname
                    
                    if final_hostname:
                        is_safe, result = resolve_hostname(final_hostname)
                        if not is_safe:
                            issues.append(f"Redirected to unsafe location: {result}")
                            return DeploymentCheck(
                                url=url,
                                reachable=False,
                                status_code=status_code,
                                response_time=response_time,
                                issues=issues
                            )
                
                # Analyze response
                reachable = True
                
                # Check status code
                if status_code == 200:
                    # Success
                    pass
                elif 200 <= status_code < 300:
                    issues.append(f"Non-standard success status: {status_code}")
                elif 300 <= status_code < 400:
                    issues.append(f"Redirection status: {status_code}")
                elif status_code == 401:
                    issues.append("Authentication required (401)")
                elif status_code == 403:
                    issues.append("Access forbidden (403)")
                elif status_code == 404:
                    issues.append("Page not found (404)")
                elif 400 <= status_code < 500:
                    issues.append(f"Client error: {status_code}")
                elif 500 <= status_code < 600:
                    issues.append(f"Server error: {status_code}")
                    reachable = False
                
                # Check response time
                if response_time > 10000:  # > 10 seconds
                    issues.append(f"Very slow response time: {response_time:.0f}ms")
                elif response_time > 5000:  # > 5 seconds
                    issues.append(f"Slow response time: {response_time:.0f}ms")
                
                return DeploymentCheck(
                    url=url,
                    reachable=reachable,
                    status_code=status_code,
                    response_time=round(response_time, 2),
                    issues=issues
                )
                
        except httpx.TimeoutException:
            return DeploymentCheck(
                url=url,
                reachable=False,
                status_code=None,
                response_time=None,
                issues=["Request timeout - URL took too long to respond"]
            )
        except httpx.ConnectError:
            return DeploymentCheck(
                url=url,
                reachable=False,
                status_code=None,
                response_time=None,
                issues=["Connection error - could not connect to the server"]
            )
        except httpx.TooManyRedirects:
            return DeploymentCheck(
                url=url,
                reachable=False,
                status_code=None,
                response_time=None,
                issues=["Too many redirects - possible redirect loop"]
            )
        except httpx.HTTPError as e:
            return DeploymentCheck(
                url=url,
                reachable=False,
                status_code=None,
                response_time=None,
                issues=[f"HTTP error: {str(e)}"]
            )
        except Exception as e:
            logger.error(f"Unexpected error during HTTP check: {str(e)}", exc_info=True)
            return DeploymentCheck(
                url=url,
                reachable=False,
                status_code=None,
                response_time=None,
                issues=[f"Unexpected error: {str(e)}"]
            )

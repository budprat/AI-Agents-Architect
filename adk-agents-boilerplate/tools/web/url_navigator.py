from urllib.parse import urljoin, urlparse
import aiohttp
from typing import Dict, Any, List, Set
from ..base_tool import BaseTool, ToolResponse
from ..tool_registry import ToolRegistry
import logging

logger = logging.getLogger(__name__)


class URLNavigatorTool(BaseTool):
    """Tool for navigating and discovering URLs inspired by Google's brand search patterns."""
    
    def __init__(self):
        super().__init__(
            name="url_navigator",
            description="Navigate and discover URLs for comprehensive site analysis",
            parameters={
                "start_url": {"type": "string", "description": "Starting URL for navigation"},
                "max_depth": {"type": "integer", "description": "Maximum depth to crawl", "default": 2},
                "max_pages": {"type": "integer", "description": "Maximum pages to visit", "default": 50},
                "include_patterns": {"type": "array", "description": "URL patterns to include"},
                "exclude_patterns": {"type": "array", "description": "URL patterns to exclude"},
                "follow_external": {"type": "boolean", "description": "Follow external links", "default": False}
            }
        )
        self.capabilities = ["url_discovery", "site_mapping", "link_analysis"]
    
    def validate_parameters(self, **kwargs) -> bool:
        """Validate input parameters."""
        if "start_url" not in kwargs:
            return False
        
        url = kwargs["start_url"]
        if not url.startswith(("http://", "https://")):
            return False
        
        return True
    
    async def execute(self, **kwargs) -> ToolResponse:
        """Execute URL navigation and discovery."""
        start_url = kwargs["start_url"]
        max_depth = kwargs.get("max_depth", 2)
        max_pages = kwargs.get("max_pages", 50)
        include_patterns = kwargs.get("include_patterns", [])
        exclude_patterns = kwargs.get("exclude_patterns", [])
        follow_external = kwargs.get("follow_external", False)
        
        # Parse base domain
        parsed_start = urlparse(start_url)
        base_domain = f"{parsed_start.scheme}://{parsed_start.netloc}"
        
        visited_urls: Set[str] = set()
        url_queue: List[tuple[str, int]] = [(start_url, 0)]
        discovered_urls: Dict[str, Dict[str, Any]] = {}
        
        try:
            async with aiohttp.ClientSession() as session:
                while url_queue and len(visited_urls) < max_pages:
                    current_url, depth = url_queue.pop(0)
                    
                    if current_url in visited_urls or depth > max_depth:
                        continue
                    
                    # Check patterns
                    if not self._matches_patterns(current_url, include_patterns, exclude_patterns):
                        continue
                    
                    visited_urls.add(current_url)
                    
                    try:
                        async with session.get(current_url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                            if response.status != 200:
                                discovered_urls[current_url] = {
                                    "status": response.status,
                                    "error": f"HTTP {response.status}",
                                    "depth": depth
                                }
                                continue
                            
                            content_type = response.headers.get('Content-Type', '')
                            if 'text/html' not in content_type:
                                discovered_urls[current_url] = {
                                    "status": 200,
                                    "content_type": content_type,
                                    "depth": depth
                                }
                                continue
                            
                            html = await response.text()
                            
                            # Extract links
                            from bs4 import BeautifulSoup
                            soup = BeautifulSoup(html, 'html.parser')
                            
                            page_info = {
                                "status": 200,
                                "title": soup.title.string if soup.title else None,
                                "depth": depth,
                                "links_found": 0,
                                "meta_description": None
                            }
                            
                            # Extract meta description
                            meta_desc = soup.find('meta', attrs={'name': 'description'})
                            if meta_desc:
                                page_info["meta_description"] = meta_desc.get('content', '')
                            
                            # Find all links
                            links = []
                            for link in soup.find_all('a', href=True):
                                href = link['href']
                                absolute_url = urljoin(current_url, href)
                                
                                # Check if we should follow this link
                                parsed_url = urlparse(absolute_url)
                                is_external = parsed_url.netloc != parsed_start.netloc
                                
                                if is_external and not follow_external:
                                    continue
                                
                                if absolute_url not in visited_urls and depth < max_depth:
                                    url_queue.append((absolute_url, depth + 1))
                                    links.append(absolute_url)
                            
                            page_info["links_found"] = len(links)
                            discovered_urls[current_url] = page_info
                            
                    except Exception as e:
                        discovered_urls[current_url] = {
                            "status": "error",
                            "error": str(e),
                            "depth": depth
                        }
                
                # Analyze discovered URLs
                analysis = self._analyze_urls(discovered_urls, base_domain)
                
                return ToolResponse(
                    success=True,
                    data={
                        "start_url": start_url,
                        "base_domain": base_domain,
                        "urls_discovered": discovered_urls,
                        "analysis": analysis
                    },
                    metadata={
                        "total_urls": len(discovered_urls),
                        "total_visited": len(visited_urls),
                        "max_depth_reached": max(info.get("depth", 0) for info in discovered_urls.values())
                    }
                )
                
        except Exception as e:
            logger.error(f"URL navigation failed: {str(e)}")
            return ToolResponse(
                success=False,
                data=None,
                error=str(e)
            )
    
    def _matches_patterns(self, url: str, include_patterns: List[str], exclude_patterns: List[str]) -> bool:
        """Check if URL matches include/exclude patterns."""
        # If include patterns specified, URL must match at least one
        if include_patterns:
            matches_include = any(pattern in url for pattern in include_patterns)
            if not matches_include:
                return False
        
        # URL must not match any exclude pattern
        if exclude_patterns:
            matches_exclude = any(pattern in url for pattern in exclude_patterns)
            if matches_exclude:
                return False
        
        return True
    
    def _analyze_urls(self, discovered_urls: Dict[str, Dict[str, Any]], base_domain: str) -> Dict[str, Any]:
        """Analyze discovered URLs for insights."""
        total_urls = len(discovered_urls)
        successful_urls = sum(1 for info in discovered_urls.values() if info.get("status") == 200)
        error_urls = sum(1 for info in discovered_urls.values() if info.get("status", 0) >= 400)
        
        # Group by depth
        depth_distribution = {}
        for url, info in discovered_urls.items():
            depth = info.get("depth", 0)
            depth_distribution[depth] = depth_distribution.get(depth, 0) + 1
        
        # Find most linked pages
        link_counts = {}
        for url, info in discovered_urls.items():
            link_counts[url] = info.get("links_found", 0)
        
        most_linked = sorted(link_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            "total_urls": total_urls,
            "successful_urls": successful_urls,
            "error_urls": error_urls,
            "success_rate": successful_urls / total_urls if total_urls > 0 else 0,
            "depth_distribution": depth_distribution,
            "most_linked_pages": most_linked
        }


# Register the tool
ToolRegistry.register("url_navigator", URLNavigatorTool)
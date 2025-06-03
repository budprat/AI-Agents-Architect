import aiohttp
from bs4 import BeautifulSoup
from typing import Dict, Any, Optional, List
from ..base_tool import BaseTool, ToolResponse
from ..tool_registry import ToolRegistry
import logging

logger = logging.getLogger(__name__)


class WebScraperTool(BaseTool):
    """Tool for scraping web content inspired by Google's brand search agent."""
    
    def __init__(self):
        super().__init__(
            name="web_scraper",
            description="Scrape and extract content from web pages",
            parameters={
                "url": {"type": "string", "description": "URL to scrape"},
                "selectors": {"type": "object", "description": "CSS selectors to extract specific content"},
                "extract_links": {"type": "boolean", "description": "Extract all links from page"},
                "extract_images": {"type": "boolean", "description": "Extract all images from page"},
                "timeout": {"type": "integer", "description": "Request timeout in seconds", "default": 30}
            }
        )
        self.capabilities = ["web_scraping", "content_extraction", "link_analysis"]
    
    def validate_parameters(self, **kwargs) -> bool:
        """Validate input parameters."""
        if "url" not in kwargs:
            return False
        
        url = kwargs["url"]
        if not url.startswith(("http://", "https://")):
            return False
        
        return True
    
    async def execute(self, **kwargs) -> ToolResponse:
        """Execute web scraping."""
        url = kwargs["url"]
        selectors = kwargs.get("selectors", {})
        extract_links = kwargs.get("extract_links", False)
        extract_images = kwargs.get("extract_images", False)
        timeout = kwargs.get("timeout", 30)
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=timeout)) as response:
                    if response.status != 200:
                        return ToolResponse(
                            success=False,
                            data=None,
                            error=f"HTTP {response.status}: {response.reason}"
                        )
                    
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # Extract content based on selectors
                    extracted_content = {}
                    for key, selector in selectors.items():
                        elements = soup.select(selector)
                        extracted_content[key] = [elem.get_text(strip=True) for elem in elements]
                    
                    data = {
                        "url": url,
                        "title": soup.title.string if soup.title else None,
                        "extracted_content": extracted_content
                    }
                    
                    # Extract links if requested
                    if extract_links:
                        links = []
                        for link in soup.find_all('a', href=True):
                            href = link['href']
                            if href.startswith('http'):
                                links.append({
                                    "url": href,
                                    "text": link.get_text(strip=True)
                                })
                        data["links"] = links
                    
                    # Extract images if requested
                    if extract_images:
                        images = []
                        for img in soup.find_all('img', src=True):
                            images.append({
                                "src": img['src'],
                                "alt": img.get('alt', '')
                            })
                        data["images"] = images
                    
                    # Create artifacts for large content
                    artifacts = []
                    if len(html) > 10000:
                        artifacts.append({
                            "type": "html",
                            "name": "page_source.html",
                            "content": html,
                            "size": len(html)
                        })
                    
                    return ToolResponse(
                        success=True,
                        data=data,
                        metadata={
                            "content_length": len(html),
                            "num_links": len(data.get("links", [])),
                            "num_images": len(data.get("images", []))
                        },
                        artifacts=artifacts
                    )
                    
        except Exception as e:
            logger.error(f"Web scraping failed: {str(e)}")
            return ToolResponse(
                success=False,
                data=None,
                error=str(e)
            )


# Register the tool
ToolRegistry.register("web_scraper", WebScraperTool)
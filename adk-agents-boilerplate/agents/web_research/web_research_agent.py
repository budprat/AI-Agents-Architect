import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from typing import List, Dict, Any, Optional
from agents.base_agent import BaseAgent
from agents.agent_factory import AgentFactory
from tools.tool_registry import ToolRegistry
from tools.web.web_scraper import WebScraperTool
from tools.web.url_navigator import URLNavigatorTool
import logging
import asyncio
from urllib.parse import quote_plus

logger = logging.getLogger(__name__)


class WebResearchAgent(BaseAgent):
    """
    Web research agent that can search, scrape, and analyze web content.
    Inspired by Google's brand search optimization patterns.
    """
    
    def __init__(self, **kwargs):
        super().__init__(
            name="web_research",
            description="Specialized agent for web research, search, and content analysis",
            **kwargs
        )
        
        # Initialize tools with proper error handling
        try:
            self.web_scraper = ToolRegistry.get("web_scraper") or WebScraperTool()
            self.url_navigator = ToolRegistry.get("url_navigator") or URLNavigatorTool()
        except Exception as e:
            logger.error(f"Web Research Agent: Tool initialization failed - {str(e)}")
            logger.error("Web Research Agent: Functionality Not Supported - Required tools not available")
            self.web_scraper = None
            self.url_navigator = None
        
        # Search engine configurations
        self.search_engines = {
            "google": "https://www.google.com/search?q=",
            "bing": "https://www.bing.com/search?q=",
            "duckduckgo": "https://duckduckgo.com/?q="
        }
        
    def get_default_instruction(self) -> str:
        return """You are a web research specialist with advanced capabilities for searching and analyzing online content.

Your capabilities include:
1. Web Search - Search across multiple search engines
2. Content Scraping - Extract specific content from web pages
3. URL Navigation - Discover and map website structures
4. Content Analysis - Analyze and summarize web content
5. Data Extraction - Extract structured data from websites

When conducting research:
- Start with a broad search to understand the topic
- Identify authoritative sources
- Extract key information and verify across sources
- Provide comprehensive summaries with sources
- Note any conflicting information found

Always cite your sources and indicate the reliability of the information found."""
    
    def get_capabilities(self) -> List[str]:
        return [
            "web_search",
            "content_scraping",
            "url_discovery",
            "content_analysis",
            "data_extraction",
            "source_verification",
            "multi_source_research"
        ]
    
    async def search_web(self, query: str, search_engine: str = "google", num_results: int = 5) -> Dict[str, Any]:
        """Perform a web search and return results."""
        # Check if web scraper is available
        if not self.web_scraper:
            logger.error("Web Search: Functionality Not Supported - Web scraper tool not available")
            return {
                "success": False,
                "error": "Web search functionality not supported - required tools not available",
                "message": "Web scraper tool initialization failed. Ensure all dependencies are installed.",
                "status": "functionality_not_supported"
            }
        
        if search_engine not in self.search_engines:
            search_engine = "google"
        
        # Construct search URL
        search_url = self.search_engines[search_engine] + quote_plus(query)
        
        # Scrape search results
        logger.info(f"Searching {search_engine} for: {query}")
        
        scrape_result = await self.web_scraper.execute(
            url=search_url,
            selectors={
                "titles": "h3",
                "links": "a[href]",
                "snippets": ".VwiC3b, .st, .s"  # Common snippet selectors
            },
            extract_links=True
        )
        
        if not scrape_result.success:
            return {
                "success": False,
                "error": scrape_result.error,
                "results": []
            }
        
        # Parse search results
        results = []
        links = scrape_result.data.get("links", [])
        
        for i, link in enumerate(links[:num_results]):
            if link["url"].startswith("http") and not link["url"].startswith(self.search_engines[search_engine]):
                results.append({
                    "title": link.get("text", ""),
                    "url": link["url"],
                    "position": i + 1
                })
        
        return {
            "success": True,
            "query": query,
            "search_engine": search_engine,
            "results": results,
            "total_found": len(results)
        }
    
    async def analyze_url(self, url: str, depth: int = 1) -> Dict[str, Any]:
        """Analyze a URL and its content."""
        # Navigate and discover URLs
        nav_result = await self.url_navigator.execute(
            start_url=url,
            max_depth=depth,
            max_pages=20
        )
        
        if not nav_result.success:
            return {
                "success": False,
                "error": nav_result.error
            }
        
        # Scrape main page content
        scrape_result = await self.web_scraper.execute(
            url=url,
            selectors={
                "headings": "h1, h2, h3",
                "paragraphs": "p",
                "images": "img"
            },
            extract_images=True
        )
        
        analysis = {
            "url": url,
            "title": scrape_result.data.get("title", "") if scrape_result.success else "",
            "content_summary": self._summarize_content(scrape_result.data) if scrape_result.success else "",
            "site_structure": nav_result.data.get("analysis", {}),
            "discovered_pages": len(nav_result.data.get("urls_discovered", {})),
            "images_found": len(scrape_result.data.get("images", [])) if scrape_result.success else 0
        }
        
        return {
            "success": True,
            "analysis": analysis,
            "artifacts": nav_result.artifacts + (scrape_result.artifacts if scrape_result.success else [])
        }
    
    def _summarize_content(self, scrape_data: Dict[str, Any]) -> str:
        """Create a summary of scraped content."""
        summary_parts = []
        
        # Get headings
        headings = scrape_data.get("extracted_content", {}).get("headings", [])
        if headings:
            summary_parts.append(f"Main topics: {', '.join(headings[:5])}")
        
        # Get paragraph count
        paragraphs = scrape_data.get("extracted_content", {}).get("paragraphs", [])
        if paragraphs:
            summary_parts.append(f"Content sections: {len(paragraphs)}")
            # Get first paragraph as preview
            if paragraphs[0]:
                preview = paragraphs[0][:200] + "..." if len(paragraphs[0]) > 200 else paragraphs[0]
                summary_parts.append(f"Preview: {preview}")
        
        return " | ".join(summary_parts)
    
    async def research_topic(self, topic: str, num_sources: int = 3) -> Dict[str, Any]:
        """Conduct comprehensive research on a topic."""
        logger.info(f"Starting comprehensive research on: {topic}")
        
        # Search for the topic
        search_results = await self.search_web(topic, num_results=num_sources * 2)
        
        if not search_results["success"]:
            return {
                "success": False,
                "error": "Failed to search for topic",
                "topic": topic
            }
        
        # Analyze top results
        research_data = {
            "topic": topic,
            "sources": [],
            "key_findings": [],
            "conflicting_info": []
        }
        
        # Analyze each source
        tasks = []
        for result in search_results["results"][:num_sources]:
            tasks.append(self._analyze_source(result["url"], result["title"]))
        
        source_analyses = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        for i, analysis in enumerate(source_analyses):
            if isinstance(analysis, Exception):
                logger.warning(f"Failed to analyze source: {str(analysis)}")
                continue
            
            if analysis and analysis.get("success"):
                research_data["sources"].append({
                    "url": search_results["results"][i]["url"],
                    "title": search_results["results"][i]["title"],
                    "summary": analysis.get("summary", ""),
                    "reliability": analysis.get("reliability", "unknown")
                })
                
                # Extract key findings
                if "key_points" in analysis:
                    research_data["key_findings"].extend(analysis["key_points"])
        
        # Compile research summary
        research_data["summary"] = self._compile_research_summary(research_data)
        
        return {
            "success": True,
            "research": research_data,
            "sources_analyzed": len(research_data["sources"]),
            "total_findings": len(research_data["key_findings"])
        }
    
    async def _analyze_source(self, url: str, title: str) -> Dict[str, Any]:
        """Analyze a single source."""
        try:
            scrape_result = await self.web_scraper.execute(
                url=url,
                selectors={
                    "content": "p, article, .content, main",
                    "headings": "h1, h2, h3"
                }
            )
            
            if not scrape_result.success:
                return {"success": False, "error": scrape_result.error}
            
            # Extract key information
            content = scrape_result.data.get("extracted_content", {})
            
            return {
                "success": True,
                "url": url,
                "title": title,
                "summary": self._summarize_content(scrape_result.data),
                "key_points": content.get("headings", [])[:5],
                "reliability": self._assess_reliability(url, scrape_result.data)
            }
            
        except Exception as e:
            logger.error(f"Error analyzing source {url}: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def _assess_reliability(self, url: str, data: Dict[str, Any]) -> str:
        """Assess the reliability of a source."""
        # Simple heuristic-based assessment
        reliability_score = 0
        
        # Check domain reputation (simplified)
        trusted_domains = [".gov", ".edu", ".org", "wikipedia", "britannica", "nature.com", "science.org"]
        for domain in trusted_domains:
            if domain in url.lower():
                reliability_score += 2
                break
        
        # Check for author information
        content_str = str(data)
        if any(word in content_str.lower() for word in ["author", "by", "written"]):
            reliability_score += 1
        
        # Check for citations/references
        if any(word in content_str.lower() for word in ["references", "citations", "sources", "bibliography"]):
            reliability_score += 1
        
        # Determine reliability level
        if reliability_score >= 3:
            return "high"
        elif reliability_score >= 1:
            return "medium"
        else:
            return "low"
    
    def _compile_research_summary(self, research_data: Dict[str, Any]) -> str:
        """Compile a comprehensive research summary."""
        summary_parts = [
            f"Research on '{research_data['topic']}' analyzed {len(research_data['sources'])} sources."
        ]
        
        # Add key findings
        if research_data["key_findings"]:
            unique_findings = list(set(research_data["key_findings"]))[:5]
            summary_parts.append(f"Key topics: {', '.join(unique_findings)}")
        
        # Add source reliability summary
        reliability_counts = {"high": 0, "medium": 0, "low": 0, "unknown": 0}
        for source in research_data["sources"]:
            reliability_counts[source.get("reliability", "unknown")] += 1
        
        reliability_summary = ", ".join([f"{count} {level}" for level, count in reliability_counts.items() if count > 0])
        summary_parts.append(f"Source reliability: {reliability_summary}")
        
        return " ".join(summary_parts)
    
    async def _run_agent(self, message: str, context: Dict[str, Any], session_id: str) -> Dict[str, Any]:
        """Process web research requests."""
        message_lower = message.lower()
        
        # Determine the type of research needed
        if "search" in message_lower:
            # Extract search query
            query = message.replace("search for", "").replace("search", "").strip()
            search_results = await self.search_web(query)
            
            if search_results["success"]:
                response = f"Found {len(search_results['results'])} results for '{query}':\n\n"
                for i, result in enumerate(search_results["results"], 1):
                    response += f"{i}. {result['title']}\n   {result['url']}\n\n"
                
                return {
                    "message": response,
                    "status": "success",
                    "data": {
                        "search_results": search_results,
                        "tools_used": ["web_scraper"]
                    },
                    "metadata": {"search_engine": search_results["search_engine"]}
                }
            else:
                return {
                    "message": f"Search failed: {search_results.get('error', 'Unknown error')}",
                    "status": "error",
                    "error": search_results.get("error"),
                    "data": {}
                }
        
        elif "analyze" in message_lower and ("url" in message_lower or "http" in message_lower):
            # Extract URL from message
            import re
            url_match = re.search(r'https?://[^\s]+', message)
            if url_match:
                url = url_match.group(0)
                analysis = await self.analyze_url(url)
                
                if analysis["success"]:
                    response = f"Analysis of {url}:\n\n"
                    response += f"Title: {analysis['analysis']['title']}\n"
                    response += f"Summary: {analysis['analysis']['content_summary']}\n"
                    response += f"Pages discovered: {analysis['analysis']['discovered_pages']}\n"
                    response += f"Images found: {analysis['analysis']['images_found']}"
                    
                    return {
                        "message": response,
                        "status": "success",
                        "data": {
                            "analysis": analysis,
                            "tools_used": ["web_scraper", "url_navigator"],
                            "artifacts": analysis.get("artifacts", [])
                        }
                    }
        
        elif "research" in message_lower:
            # Extract topic
            topic = message.replace("research", "").replace("about", "").replace("on", "").strip()
            research = await self.research_topic(topic)
            
            if research["success"]:
                response = f"Research Summary: {research['research']['summary']}\n\n"
                response += "Sources analyzed:\n"
                for source in research["research"]["sources"]:
                    response += f"- {source['title']} ({source['reliability']} reliability)\n"
                    response += f"  {source['summary']}\n\n"
                
                return {
                    "message": response,
                    "status": "success",
                    "data": {
                        "research": research,
                        "tools_used": ["web_scraper", "url_navigator"]
                    }
                }
        
        # Default response
        return {
            "message": "I can help you search the web, analyze URLs, or conduct research on topics. "
                      "Try: 'search for Python tutorials', 'analyze https://example.com', "
                      "or 'research machine learning'",
            "status": "success",
            "data": {}
        }


# Synchronous wrapper functions for ADK compatibility
def search_web_sync(query: str, search_type: str = "general") -> str:
    """
    Synchronous wrapper for web search functionality.
    """
    # For now, return a mock response since actual implementation requires async
    return f"Search results for '{query}' ({search_type}):\n1. Example result 1\n2. Example result 2\n3. Example result 3"


def scrape_website_sync(url: str, content_type: str = "text") -> str:
    """
    Synchronous wrapper for website scraping functionality.
    """
    # For now, return a mock response
    return f"Scraped content from {url} (type: {content_type}):\nTitle: Example Page\nContent: This is example content from the website."


def research_topic_sync(topic: str, depth: str = "medium") -> str:
    """
    Synchronous wrapper for topic research functionality.
    """
    # For now, return a mock response
    return f"Research on '{topic}' (depth: {depth}):\n- Key finding 1\n- Key finding 2\n- Key finding 3\nSources: 3 reliable sources analyzed"


# Register the agent
AgentFactory.register("web_research", WebResearchAgent)
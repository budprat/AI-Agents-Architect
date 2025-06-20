"""Web Crawler with Citation Management.

Advanced web crawling system with:
- Citation tracking and management
- Content extraction and cleaning  
- Link relationship mapping
- Duplicate detection
- Rate limiting and politeness
"""

import asyncio
import aiohttp
import logging
from typing import Dict, List, Any, Optional, Set, Tuple
from datetime import datetime, timedelta
from urllib.parse import urlparse, urljoin
import hashlib
import re
from bs4 import BeautifulSoup
import json

logger = logging.getLogger(__name__)


class WebCrawler:
    """Advanced web crawler with citation tracking."""
    
    def __init__(self, max_concurrent: int = 5, timeout: int = 30):
        self.max_concurrent = max_concurrent
        self.timeout = timeout
        self.session = None
        self.visited_urls: Set[str] = set()
        self.citations: Dict[str, Dict[str, Any]] = {}
        self.domain_last_access: Dict[str, datetime] = {}
        self.min_delay = 1.0  # Minimum delay between requests to same domain
        
    async def __aenter__(self):
        """Async context manager entry."""
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=self.timeout),
            headers={
                'User-Agent': 'MasterArchitect/2.0 (Research Bot; +https://github.com/master-architect)'
            }
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()
    
    async def crawl(self, urls: List[str], max_depth: int = 2, 
                   follow_links: bool = True) -> List[Dict[str, Any]]:
        """
        Crawl URLs and extract content with citations.
        
        Args:
            urls: Starting URLs to crawl
            max_depth: Maximum crawl depth
            follow_links: Whether to follow links
            
        Returns:
            List of crawled pages with content and metadata
        """
        results = []
        to_crawl = [(url, 0) for url in urls]  # (url, depth)
        
        async with self:
            while to_crawl:
                # Get batch of URLs to crawl
                batch = []
                for _ in range(min(self.max_concurrent, len(to_crawl))):
                    if to_crawl:
                        batch.append(to_crawl.pop(0))
                
                # Crawl batch concurrently
                tasks = [self._crawl_url(url, depth) for url, depth in batch]
                batch_results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Process results
                for (url, depth), result in zip(batch, batch_results):
                    if isinstance(result, Exception):
                        logger.error(f"Error crawling {url}: {result}")
                        continue
                    
                    if result:
                        results.append(result)
                        
                        # Add discovered links to crawl queue
                        if follow_links and depth < max_depth:
                            for link in result.get('links', []):
                                if link not in self.visited_urls:
                                    to_crawl.append((link, depth + 1))
        
        return results
    
    async def _crawl_url(self, url: str, depth: int) -> Optional[Dict[str, Any]]:
        """Crawl a single URL."""
        # Check if already visited
        if url in self.visited_urls:
            return None
        
        self.visited_urls.add(url)
        
        # Respect rate limits
        await self._respect_rate_limit(url)
        
        try:
            async with self.session.get(url) as response:
                if response.status != 200:
                    logger.warning(f"Non-200 status for {url}: {response.status}")
                    return None
                
                # Get content
                content = await response.text()
                
                # Parse and extract
                soup = BeautifulSoup(content, 'html.parser')
                
                # Extract metadata
                title = self._extract_title(soup)
                description = self._extract_description(soup)
                author = self._extract_author(soup)
                published_date = self._extract_date(soup)
                
                # Extract main content
                main_content = self._extract_main_content(soup)
                
                # Extract links
                links = self._extract_links(soup, url)
                
                # Create citation
                citation = self._create_citation(
                    url=url,
                    title=title,
                    description=description,
                    author=author,
                    published_date=published_date,
                    accessed_date=datetime.now()
                )
                
                # Store citation
                self.citations[url] = citation
                
                return {
                    'url': url,
                    'depth': depth,
                    'title': title,
                    'description': description,
                    'author': author,
                    'published_date': published_date,
                    'content': main_content,
                    'links': links[:20],  # Limit links
                    'citation': citation,
                    'content_hash': hashlib.md5(main_content.encode()).hexdigest()
                }
                
        except asyncio.TimeoutError:
            logger.error(f"Timeout crawling {url}")
        except Exception as e:
            logger.error(f"Error crawling {url}: {e}")
        
        return None
    
    async def _respect_rate_limit(self, url: str):
        """Respect rate limits for domain."""
        domain = urlparse(url).netloc
        
        if domain in self.domain_last_access:
            elapsed = (datetime.now() - self.domain_last_access[domain]).total_seconds()
            if elapsed < self.min_delay:
                await asyncio.sleep(self.min_delay - elapsed)
        
        self.domain_last_access[domain] = datetime.now()
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title."""
        # Try multiple methods
        title = None
        
        # 1. <title> tag
        if soup.title:
            title = soup.title.string
        
        # 2. <h1> tag
        if not title and soup.h1:
            title = soup.h1.get_text()
        
        # 3. Meta og:title
        if not title:
            meta_title = soup.find('meta', property='og:title')
            if meta_title:
                title = meta_title.get('content')
        
        return (title or 'Untitled').strip()
    
    def _extract_description(self, soup: BeautifulSoup) -> str:
        """Extract page description."""
        # Try meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            return meta_desc.get('content', '').strip()
        
        # Try og:description
        og_desc = soup.find('meta', property='og:description')
        if og_desc:
            return og_desc.get('content', '').strip()
        
        # Try first paragraph
        first_p = soup.find('p')
        if first_p:
            return first_p.get_text()[:200].strip()
        
        return ''
    
    def _extract_author(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract author information."""
        # Try meta author
        meta_author = soup.find('meta', attrs={'name': 'author'})
        if meta_author:
            return meta_author.get('content')
        
        # Try schema.org
        schema_author = soup.find('span', itemprop='author')
        if schema_author:
            return schema_author.get_text()
        
        # Try byline patterns
        for pattern in [r'[Bb]y\s+([A-Z][a-z]+\s+[A-Z][a-z]+)', r'[Aa]uthor:\s*([^,\n]+)']:
            match = re.search(pattern, soup.get_text())
            if match:
                return match.group(1).strip()
        
        return None
    
    def _extract_date(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract publication date."""
        # Try multiple date sources
        date_tags = [
            ('meta', {'property': 'article:published_time'}),
            ('meta', {'name': 'publish_date'}),
            ('time', {'datetime': True}),
            ('span', {'class': 'date'}),
        ]
        
        for tag, attrs in date_tags:
            element = soup.find(tag, attrs)
            if element:
                if tag == 'meta':
                    return element.get('content')
                elif tag == 'time':
                    return element.get('datetime')
                else:
                    return element.get_text()
        
        return None
    
    def _extract_main_content(self, soup: BeautifulSoup) -> str:
        """Extract main content from page."""
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Try to find main content area
        main_areas = [
            soup.find('main'),
            soup.find('article'),
            soup.find('div', class_='content'),
            soup.find('div', class_='main'),
            soup.find('div', id='content'),
        ]
        
        for area in main_areas:
            if area:
                return area.get_text(separator='\n', strip=True)
        
        # Fallback to body
        body = soup.find('body')
        if body:
            return body.get_text(separator='\n', strip=True)[:10000]  # Limit size
        
        return soup.get_text(separator='\n', strip=True)[:10000]
    
    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract and normalize links."""
        links = []
        
        for tag in soup.find_all(['a', 'link']):
            href = tag.get('href')
            if href:
                # Make absolute URL
                absolute_url = urljoin(base_url, href)
                
                # Filter out non-HTTP URLs
                if absolute_url.startswith(('http://', 'https://')):
                    links.append(absolute_url)
        
        # Deduplicate
        return list(set(links))
    
    def _create_citation(self, url: str, title: str, description: str,
                        author: Optional[str], published_date: Optional[str],
                        accessed_date: datetime) -> Dict[str, Any]:
        """Create a citation in multiple formats."""
        # MLA format
        mla_parts = []
        if author:
            mla_parts.append(author + ".")
        mla_parts.append(f'"{title}."')
        mla_parts.append(f"Web.")
        mla_parts.append(accessed_date.strftime("%d %b %Y") + ".")
        mla_parts.append(f"<{url}>.")
        
        mla_citation = " ".join(mla_parts)
        
        # APA format
        apa_parts = []
        if author:
            # Assume "First Last" format
            names = author.split()
            if len(names) >= 2:
                apa_parts.append(f"{names[-1]}, {names[0][0]}.")
            else:
                apa_parts.append(f"{author}.")
        
        if published_date:
            year = re.search(r'\d{4}', published_date)
            if year:
                apa_parts.append(f"({year.group()}).")
        else:
            apa_parts.append(f"(n.d.).")
        
        apa_parts.append(f"{title}.")
        apa_parts.append(f"Retrieved {accessed_date.strftime('%B %d, %Y')},")
        apa_parts.append(f"from {url}")
        
        apa_citation = " ".join(apa_parts)
        
        # Chicago format
        chicago_parts = []
        if author:
            chicago_parts.append(author + ".")
        chicago_parts.append(f'"{title}."')
        chicago_parts.append(f"Accessed {accessed_date.strftime('%B %d, %Y')}.")
        chicago_parts.append(url + ".")
        
        chicago_citation = " ".join(chicago_parts)
        
        return {
            'url': url,
            'title': title,
            'description': description,
            'author': author,
            'published_date': published_date,
            'accessed_date': accessed_date.isoformat(),
            'formats': {
                'mla': mla_citation,
                'apa': apa_citation,
                'chicago': chicago_citation,
                'bibtex': self._create_bibtex(url, title, author, published_date, accessed_date)
            }
        }
    
    def _create_bibtex(self, url: str, title: str, author: Optional[str],
                      published_date: Optional[str], accessed_date: datetime) -> str:
        """Create BibTeX citation."""
        # Generate cite key
        year = datetime.now().year
        if published_date:
            year_match = re.search(r'\d{4}', published_date)
            if year_match:
                year = int(year_match.group())
        
        first_word = re.search(r'\w+', title)
        cite_key = f"{first_word.group() if first_word else 'web'}{year}"
        
        bibtex = f"""@misc{{{cite_key},
  title = {{{title}}},
  author = {{{author or 'Unknown'}}},
  year = {{{year}}},
  url = {{{url}}},
  urldate = {{{accessed_date.strftime('%Y-%m-%d')}}}
}}"""
        
        return bibtex
    
    def get_citation(self, url: str, format: str = 'mla') -> Optional[str]:
        """Get citation for a URL in specified format."""
        if url in self.citations:
            return self.citations[url]['formats'].get(format)
        return None
    
    def export_citations(self, format: str = 'json') -> str:
        """Export all citations in specified format."""
        if format == 'json':
            return json.dumps(self.citations, indent=2, default=str)
        
        elif format == 'bibtex':
            bibtex_entries = []
            for citation in self.citations.values():
                bibtex_entries.append(citation['formats']['bibtex'])
            return '\n\n'.join(bibtex_entries)
        
        elif format == 'markdown':
            md_lines = ["# Web Sources\n"]
            for i, (url, citation) in enumerate(self.citations.items(), 1):
                md_lines.append(f"## {i}. {citation['title']}")
                md_lines.append(f"**URL:** {url}")
                if citation['author']:
                    md_lines.append(f"**Author:** {citation['author']}")
                if citation['published_date']:
                    md_lines.append(f"**Published:** {citation['published_date']}")
                md_lines.append(f"**Accessed:** {citation['accessed_date']}")
                if citation['description']:
                    md_lines.append(f"\n{citation['description']}")
                md_lines.append("\n**Citation (MLA):**")
                md_lines.append(f"> {citation['formats']['mla']}")
                md_lines.append("")
            
            return '\n'.join(md_lines)
        
        else:
            raise ValueError(f"Unsupported format: {format}")


# Convenience functions
async def crawl_urls(urls: List[str], max_depth: int = 2) -> List[Dict[str, Any]]:
    """Crawl URLs with citation tracking."""
    async with WebCrawler() as crawler:
        return await crawler.crawl(urls, max_depth)


async def search_and_crawl(query: str, max_results: int = 10) -> List[Dict[str, Any]]:
    """Search web and crawl results."""
    # This would integrate with actual search API
    # For now, return empty list
    logger.info(f"Search and crawl for: {query}")
    return []


__all__ = ['WebCrawler', 'crawl_urls', 'search_and_crawl']
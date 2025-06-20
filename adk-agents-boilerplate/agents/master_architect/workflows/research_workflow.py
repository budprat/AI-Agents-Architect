"""Deep Research Pipeline - Enhanced with Google Gemini's approach.

This module implements a multi-stage research pipeline inspired by Google's Deep Research:
1. Dynamic search query generation based on user questions
2. Parallel web research with native search integration
3. Reflection and knowledge gap analysis
4. Iterative refinement until sufficient information gathered
5. Asset generation and comprehensive synthesis

Key innovations from Google's approach:
- Structured reflection to identify knowledge gaps
- Parallel execution of multiple search queries
- Citation tracking with resolved URLs
- Iterative research loops with configurable depth
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Tuple, TypedDict
from datetime import datetime
from dataclasses import dataclass, field
import json
import hashlib
import operator
from typing_extensions import Annotated

from ..adk_integration.tool_functions import (
    synthesize_sources,  # For research synthesis
    create_dashboards,   # For dashboard creation
    create_summary,      # For summarization
    analyze_data,        # For data analysis
    retrieve_memory,     # For knowledge retrieval
    store_memory         # For storing research results
)
from ..adk_integration.adk_imports import LiteLlm

logger = logging.getLogger(__name__)


# State Management (inspired by Google's approach)
class ResearchState(TypedDict):
    """Overall research state tracking."""
    research_topic: str
    search_queries: Annotated[List[str], operator.add]
    web_research_results: Annotated[List[Dict], operator.add]
    sources_gathered: Annotated[List[Citation], operator.add]
    initial_query_count: int
    max_research_loops: int
    research_loop_count: int
    is_sufficient: bool
    knowledge_gaps: List[str]
    follow_up_queries: List[str]


class QueryGenerationResult(TypedDict):
    """Result of query generation."""
    queries: List[str]
    rationale: str


class ReflectionResult(TypedDict):
    """Result of reflection on research."""
    is_sufficient: bool
    knowledge_gap: str
    follow_up_queries: List[str]


@dataclass
class SearchQuery:
    """Represents a search query with metadata."""
    query: str
    rationale: str
    query_id: int
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Citation:
    """Represents a source citation."""
    title: str
    url: str
    excerpt: str
    relevance_score: float
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "url": self.url,
            "excerpt": self.excerpt,
            "relevance_score": self.relevance_score,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass
class CodeExample:
    """Represents a code example found during research."""
    language: str
    code: str
    description: str
    source: Citation
    tested: bool = False
    output: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "language": self.language,
            "code": self.code,
            "description": self.description,
            "source": self.source.to_dict(),
            "tested": self.tested,
            "output": self.output
        }


@dataclass
class ResearchAsset:
    """Represents a generated asset (chart, dashboard, etc.)."""
    asset_type: str  # "chart", "dashboard", "notebook", "report"
    title: str
    data: Any
    metadata: Dict[str, Any] = field(default_factory=dict)
    file_path: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.asset_type,
            "title": self.title,
            "metadata": self.metadata,
            "file_path": self.file_path
        }


@dataclass
class ResearchResult:
    """Complete research result with all findings."""
    query: str
    summary: str
    citations: List[Citation]
    code_examples: List[CodeExample]
    assets: List[ResearchAsset]
    statistics: Dict[str, Any]
    confidence_score: float
    research_depth: int
    execution_time: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "query": self.query,
            "summary": self.summary,
            "citations": [c.to_dict() for c in self.citations],
            "code_examples": [c.to_dict() for c in self.code_examples],
            "assets": [a.to_dict() for a in self.assets],
            "statistics": self.statistics,
            "confidence_score": self.confidence_score,
            "research_depth": self.research_depth,
            "execution_time": self.execution_time,
            "timestamp": datetime.now().isoformat()
        }


class DeepResearchPipeline:
    """Enhanced deep research system inspired by Google's approach.
    
    Key improvements:
    - Dynamic query generation based on research topic
    - Parallel web research execution
    - Structured reflection to identify knowledge gaps
    - Iterative refinement until sufficient information
    - Advanced citation tracking and resolution
    """
    
    def __init__(self, model: Optional[str] = None):
        self.model = model or "gemini-2.0-flash-latest"
        self.stages = [
            "query_generation",   # Generate optimized search queries
            "web_research",       # Parallel web search with citations
            "reflection",         # Analyze results and identify gaps
            "iterative_refine",   # Generate follow-up queries if needed
            "asset_generation",   # Charts, dashboards, notebooks
            "final_synthesis"     # Comprehensive answer generation
        ]
        self.cache = {}  # Simple in-memory cache
        self.default_config = {
            "initial_queries": 3,
            "max_research_loops": 3,
            "temperature": 0.7,
            "search_depth": 10
        }
        
    async def research(self, query: str, depth: int = 3, 
                      enable_code_execution: bool = False) -> ResearchResult:
        """
        Conduct deep research on a query.
        
        Args:
            query: Research query
            depth: Research depth (1-5, affects thoroughness)
            enable_code_execution: Whether to execute found code (requires sandbox)
            
        Returns:
            Comprehensive research result
        """
        start_time = datetime.now()
        logger.info(f"Starting deep research for: {query}")
        
        # Initialize research state
        state = ResearchState(
            research_topic=query,
            search_queries=[],
            web_research_results=[],
            sources_gathered=[],
            initial_query_count=self.default_config["initial_queries"],
            max_research_loops=min(depth, self.default_config["max_research_loops"]),
            research_loop_count=0,
            is_sufficient=False,
            knowledge_gaps=[],
            follow_up_queries=[]
        )
        
        # Check cache
        cache_key = self._get_cache_key(query, depth)
        if cache_key in self.cache:
            logger.info("Returning cached research result")
            return self.cache[cache_key]
        
        # Stage 1: Generate Initial Search Queries
        initial_queries = await self._generate_search_queries(state)
        state["search_queries"].extend(initial_queries)
        logger.info(f"Generated {len(initial_queries)} initial search queries")
        
        # Research loop (iterative refinement)
        while not state["is_sufficient"] and state["research_loop_count"] < state["max_research_loops"]:
            # Stage 2: Parallel Web Research
            batch_results = await self._parallel_web_research(
                state["search_queries"][state["research_loop_count"]:],
                state["research_loop_count"]
            )
            state["web_research_results"].extend(batch_results)
            
            # Extract citations from results
            for result in batch_results:
                state["sources_gathered"].extend(result.get("citations", []))
            
            # Stage 3: Reflection - Analyze if we have sufficient information
            reflection = await self._reflect_on_research(state)
            state["is_sufficient"] = reflection["is_sufficient"]
            state["knowledge_gaps"] = reflection.get("knowledge_gap", "").split(";") if reflection.get("knowledge_gap") else []
            state["follow_up_queries"] = reflection.get("follow_up_queries", [])
            
            if not state["is_sufficient"] and state["follow_up_queries"]:
                state["search_queries"].extend(state["follow_up_queries"])
                logger.info(f"Generated {len(state['follow_up_queries'])} follow-up queries for loop {state['research_loop_count'] + 1}")
            
            state["research_loop_count"] += 1
        
        # Extract code examples from all research
        code_examples = await self._extract_code_examples_from_results(state["web_research_results"])
        logger.info(f"Extracted {len(code_examples)} code examples")
        
        # Stage 4: Code Execution (if enabled and sandbox available)
        if enable_code_execution and code_examples:
            code_examples = await self._test_code_examples(code_examples)
        
        # Stage 5: Asset Generation
        assets = await self._generate_assets(query, state["sources_gathered"], code_examples)
        logger.info(f"Generated {len(assets)} assets")
        
        # Stage 6: Final Synthesis
        summary, statistics, confidence = await self._synthesize_findings_enhanced(
            query, state, code_examples, assets
        )
        
        # Calculate execution time
        execution_time = (datetime.now() - start_time).total_seconds()
        
        # Create result
        result = ResearchResult(
            query=query,
            summary=summary,
            citations=citations,
            code_examples=code_examples,
            assets=assets,
            statistics=statistics,
            confidence_score=confidence,
            research_depth=depth,
            execution_time=execution_time
        )
        
        # Cache result
        self.cache[cache_key] = result
        
        logger.info(f"Research completed in {execution_time:.2f}s with confidence {confidence:.2f}")
        return result
    
    async def _generate_search_queries(self, state: ResearchState) -> List[str]:
        """Generate optimized search queries using LLM.
        
        Inspired by Google's approach to generate diverse, targeted queries.
        """
        from ..adk_integration.tool_functions import use_llm_tool
        
        prompt = f"""Generate sophisticated and diverse web search queries for researching: {state['research_topic']}

Instructions:
- Generate {state['initial_query_count']} search queries
- Each query should focus on a specific aspect of the topic
- Queries should be diverse and comprehensive
- Include current date context: {datetime.now().strftime('%B %d, %Y')}
- Optimize for finding authoritative sources

Return as JSON with structure:
{{
    "rationale": "Brief explanation of query strategy",
    "queries": ["query1", "query2", "query3"]
}}"""
        
        try:
            response = await use_llm_tool(
                prompt=prompt,
                model=self.model,
                response_format="json"
            )
            
            result = json.loads(response)
            queries = result.get("queries", [])[:state["initial_query_count"]]
            
            # Log rationale
            logger.debug(f"Query generation rationale: {result.get('rationale', 'No rationale provided')}")
            
            return queries
            
        except Exception as e:
            logger.error(f"Error generating queries: {e}")
            # Fallback to simple query expansion
            return [
                state["research_topic"],
                f"{state['research_topic']} latest research",
                f"{state['research_topic']} implementation guide"
            ][:state["initial_query_count"]]
    
    async def _parallel_web_research(self, queries: List[str], batch_id: int) -> List[Dict[str, Any]]:
        """Execute multiple search queries in parallel.
        
        Returns list of research results with citations.
        """
        async def search_and_extract(query: str, query_id: int) -> Dict[str, Any]:
            try:
                # Search web
                search_results = await search_web(query, max_results=self.default_config["search_depth"])
                
                citations = []
                content_parts = []
                
                # Extract content from top results
                for i, result in enumerate(search_results[:5]):  # Limit to top 5
                    url = result.get("url", "")
                    if not url:
                        continue
                    
                    # Extract content
                    content = await extract_content(url)
                    if content:
                        # Create citation
                        citation = Citation(
                            title=result.get("title", "Untitled"),
                            url=url,
                            excerpt=result.get("snippet", "")[:500],
                            relevance_score=0.9 - (i * 0.1)  # Decreasing relevance
                        )
                        citations.append(citation)
                        
                        # Add content with citation marker
                        content_parts.append(f"[Source {batch_id}-{query_id}-{i}] {content[:2000]}")
                
                return {
                    "query": query,
                    "query_id": f"{batch_id}-{query_id}",
                    "citations": citations,
                    "content": "\n\n".join(content_parts),
                    "result_count": len(citations)
                }
                
            except Exception as e:
                logger.error(f"Error researching query '{query}': {e}")
                return {
                    "query": query,
                    "query_id": f"{batch_id}-{query_id}",
                    "citations": [],
                    "content": "",
                    "error": str(e)
                }
        
        # Execute searches in parallel
        tasks = [search_and_extract(query, i) for i, query in enumerate(queries)]
        results = await asyncio.gather(*tasks)
        
        return results
    
    async def _reflect_on_research(self, state: ResearchState) -> ReflectionResult:
        """Analyze research results to identify knowledge gaps.
        
        Uses structured reflection to determine if more research is needed.
        """
        from ..adk_integration.tool_functions import use_llm_tool
        
        # Prepare summaries
        summaries = []
        for result in state["web_research_results"]:
            if result.get("content"):
                summaries.append(f"Query: {result['query']}\nFindings: {result['content'][:1000]}")
        
        summaries_text = "\n\n---\n\n".join(summaries)
        
        prompt = f"""Analyze the following research summaries about "{state['research_topic']}":

{summaries_text}

Determine if the information is sufficient to answer the research topic comprehensively.
Identify any knowledge gaps that need further exploration.

Return as JSON:
{{
    "is_sufficient": true/false,
    "knowledge_gap": "Description of what's missing (empty if sufficient)",
    "follow_up_queries": ["query1", "query2"] or []
}}"""
        
        try:
            response = await use_llm_tool(
                prompt=prompt,
                model=self.model,
                response_format="json"
            )
            
            result = json.loads(response)
            return ReflectionResult(
                is_sufficient=result.get("is_sufficient", False),
                knowledge_gap=result.get("knowledge_gap", ""),
                follow_up_queries=result.get("follow_up_queries", [])
            )
            
        except Exception as e:
            logger.error(f"Error in reflection: {e}")
            # Default to sufficient to avoid infinite loops
            return ReflectionResult(
                is_sufficient=True,
                knowledge_gap="",
                follow_up_queries=[]
            )
    
    async def _extract_code_examples_from_results(self, web_results: List[Dict]) -> List[CodeExample]:
        """Extract code examples from web research results."""
        code_examples = []
        
        for result in web_results:
            content = result.get("content", "")
            citations = result.get("citations", [])
            
            if not content or not citations:
                continue
            
            # Extract code blocks
            code_blocks = self._extract_code_blocks(content)
            
            for i, code_block in enumerate(code_blocks):
                # Use first citation as source
                source_citation = citations[0] if citations else None
                
                if source_citation:
                    example = CodeExample(
                        language=code_block.get("language", "python"),
                        code=code_block.get("code", ""),
                        description=f"Code from {result['query']}",
                        source=source_citation
                    )
                    code_examples.append(example)
        
        return code_examples
    
    async def _synthesize_findings_enhanced(self, query: str, state: ResearchState,
                                          code_examples: List[CodeExample],
                                          assets: List[ResearchAsset]) -> Tuple[str, Dict, float]:
        """Enhanced synthesis using state information."""
        from ..adk_integration.tool_functions import use_llm_tool
        
        # Prepare comprehensive context
        summaries = []
        for result in state["web_research_results"]:
            if result.get("content"):
                summaries.append(result["content"][:2000])
        
        summaries_text = "\n\n---\n\n".join(summaries)
        
        # Generate final answer with citations
        prompt = f"""Generate a comprehensive answer to: {query}

Based on the following research findings:
{summaries_text}

Include:
1. A clear, well-structured answer
2. Inline citations using [Source] markers
3. Key insights and findings
4. Any code examples or technical details found

Research loops completed: {state['research_loop_count']}
Total sources analyzed: {len(state['sources_gathered'])}"""
        
        try:
            summary = await use_llm_tool(
                prompt=prompt,
                model=self.model,
                max_tokens=2000
            )
            
            # Calculate statistics
            statistics = {
                "total_sources": len(state["sources_gathered"]),
                "search_queries": len(state["search_queries"]),
                "research_loops": state["research_loop_count"],
                "code_examples": len(code_examples),
                "assets_generated": len(assets),
                "unique_domains": len(set(c.url.split('/')[2] for c in state["sources_gathered"] if '/' in c.url))
            }
            
            # Calculate confidence
            confidence = self._calculate_confidence_enhanced(state, code_examples)
            
            return summary, statistics, confidence
            
        except Exception as e:
            logger.error(f"Error in synthesis: {e}")
            return "Unable to synthesize findings", {}, 0.0
    
    def _calculate_confidence_enhanced(self, state: ResearchState, 
                                     code_examples: List[CodeExample]) -> float:
        """Enhanced confidence calculation based on research depth."""
        if not state["sources_gathered"]:
            return 0.0
        
        # Factors
        source_count_score = min(len(state["sources_gathered"]) / 10, 1.0)
        source_quality = sum(c.relevance_score for c in state["sources_gathered"][:10]) / min(len(state["sources_gathered"]), 10)
        research_depth_score = min(state["research_loop_count"] / 2, 1.0)
        code_availability = min(len(code_examples) / 3, 1.0) if code_examples else 0.0
        
        # Knowledge gap penalty
        gap_penalty = 0.1 * len(state["knowledge_gaps"]) if state["knowledge_gaps"] else 0.0
        
        # Weighted calculation
        confidence = (
            source_count_score * 0.2 +
            source_quality * 0.3 +
            research_depth_score * 0.3 +
            code_availability * 0.2 -
            gap_penalty
        )
        
        return max(0.0, min(confidence, 0.95))
    
    async def _crawl_web(self, query: str, depth: int) -> Tuple[List[Citation], List[Dict]]:
        """Deep web search with citation tracking."""
        citations = []
        raw_content = []
        
        # Initial search
        search_results = await search_web(query, max_results=depth * 5)
        
        for result in search_results:
            # Extract content from each result
            content = await extract_content(result.get("url", ""))
            
            if content:
                # Create citation
                citation = Citation(
                    title=result.get("title", "Untitled"),
                    url=result.get("url", ""),
                    excerpt=result.get("snippet", "")[:500],
                    relevance_score=result.get("relevance", 0.5)
                )
                citations.append(citation)
                
                # Store raw content for further analysis
                raw_content.append({
                    "citation": citation,
                    "content": content,
                    "metadata": result
                })
        
        # Deep crawling for depth > 1
        if depth > 1:
            # Extract related queries and search deeper
            related_queries = self._extract_related_queries(query, raw_content)
            
            for related_query in related_queries[:depth-1]:
                sub_results = await search_web(related_query, max_results=3)
                
                for result in sub_results:
                    content = await extract_content(result.get("url", ""))
                    if content:
                        citation = Citation(
                            title=result.get("title", "Untitled"),
                            url=result.get("url", ""),
                            excerpt=result.get("snippet", "")[:500],
                            relevance_score=result.get("relevance", 0.5) * 0.8  # Lower score for deeper results
                        )
                        citations.append(citation)
                        raw_content.append({
                            "citation": citation,
                            "content": content,
                            "metadata": result
                        })
        
        # Sort by relevance
        citations.sort(key=lambda x: x.relevance_score, reverse=True)
        
        return citations, raw_content
    
    async def _extract_code_examples(self, raw_content: List[Dict], 
                                   citations: List[Citation]) -> List[CodeExample]:
        """Extract code examples from content."""
        code_examples = []
        
        for content_item in raw_content:
            content = content_item["content"]
            citation = content_item["citation"]
            
            # Simple code extraction (would be more sophisticated in production)
            code_blocks = self._extract_code_blocks(content)
            
            for code_block in code_blocks:
                example = CodeExample(
                    language=code_block.get("language", "python"),
                    code=code_block.get("code", ""),
                    description=code_block.get("description", "Code example"),
                    source=citation
                )
                code_examples.append(example)
        
        return code_examples
    
    async def _test_code_examples(self, code_examples: List[CodeExample]) -> List[CodeExample]:
        """Test code examples in sandbox (placeholder for now)."""
        # This would integrate with Docker sandbox when implemented
        logger.info("Code execution skipped (sandbox not implemented)")
        
        for example in code_examples:
            example.tested = False
            example.output = "Code execution requires sandbox implementation"
        
        return code_examples
    
    async def _generate_assets(self, query: str, citations: List[Citation], 
                             code_examples: List[CodeExample]) -> List[ResearchAsset]:
        """Generate visualization assets."""
        assets = []
        
        # Generate citation network chart
        if citations:
            citation_data = {
                "nodes": [{"id": c.url, "label": c.title[:30]} for c in citations[:10]],
                "edges": []  # Could add relationships between citations
            }
            
            chart_result = await generate_chart(
                data=citation_data,
                chart_type="network",
                title="Citation Network"
            )
            
            if chart_result:
                assets.append(ResearchAsset(
                    asset_type="chart",
                    title="Citation Network",
                    data=citation_data,
                    metadata={"chart_type": "network"},
                    file_path=chart_result.get("file_path")
                ))
        
        # Generate statistics dashboard
        stats_data = {
            "total_sources": len(citations),
            "code_examples": len(code_examples),
            "avg_relevance": sum(c.relevance_score for c in citations) / len(citations) if citations else 0,
            "languages": list(set(e.language for e in code_examples))
        }
        
        dashboard_result = await create_dashboard(
            data=stats_data,
            title=f"Research Dashboard: {query[:50]}"
        )
        
        if dashboard_result:
            assets.append(ResearchAsset(
                asset_type="dashboard",
                title="Research Statistics",
                data=stats_data,
                metadata={"query": query},
                file_path=dashboard_result.get("file_path")
            ))
        
        # Generate research notebook (placeholder)
        notebook_data = {
            "cells": [
                {"type": "markdown", "content": f"# Research: {query}"},
                {"type": "markdown", "content": f"## Summary\n\nFound {len(citations)} sources"},
                {"type": "code", "content": code_examples[0].code if code_examples else "# No code found"}
            ]
        }
        
        assets.append(ResearchAsset(
            asset_type="notebook",
            title="Research Notebook",
            data=notebook_data,
            metadata={"format": "jupyter"}
        ))
        
        return assets
    
    async def _synthesize_findings(self, query: str, citations: List[Citation],
                                 code_examples: List[CodeExample], 
                                 assets: List[ResearchAsset]) -> Tuple[str, Dict, float]:
        """Synthesize all findings into a coherent summary."""
        # Prepare synthesis input
        synthesis_input = {
            "query": query,
            "source_count": len(citations),
            "top_sources": [c.to_dict() for c in citations[:5]],
            "code_count": len(code_examples),
            "asset_count": len(assets),
            "key_findings": self._extract_key_findings(citations)
        }
        
        # Use synthesis tool
        synthesis_result = await synthesize_findings(synthesis_input)
        
        # Extract components
        summary = synthesis_result.get("summary", "No summary generated")
        
        statistics = {
            "total_sources": len(citations),
            "code_examples": len(code_examples),
            "assets_generated": len(assets),
            "avg_relevance_score": sum(c.relevance_score for c in citations) / len(citations) if citations else 0,
            "unique_domains": len(set(c.url.split('/')[2] for c in citations if '/' in c.url))
        }
        
        # Calculate confidence based on sources and relevance
        confidence = self._calculate_confidence(citations, code_examples)
        
        return summary, statistics, confidence
    
    def _extract_code_blocks(self, content: str) -> List[Dict[str, str]]:
        """Extract code blocks from content."""
        code_blocks = []
        
        # Simple pattern matching (would be more sophisticated in production)
        import re
        
        # Match markdown code blocks
        pattern = r'```(\w+)?\n(.*?)\n```'
        matches = re.findall(pattern, content, re.DOTALL)
        
        for language, code in matches:
            code_blocks.append({
                "language": language or "python",
                "code": code.strip(),
                "description": "Extracted code block"
            })
        
        return code_blocks
    
    def _extract_related_queries(self, original_query: str, 
                               raw_content: List[Dict]) -> List[str]:
        """Extract related queries for deeper research."""
        related = []
        
        # Simple keyword extraction (would use NLP in production)
        keywords = set(original_query.lower().split())
        
        for content_item in raw_content:
            content = content_item["content"].lower()
            
            # Find questions in content
            questions = re.findall(r'(how to|what is|why|when|where)\s+[^.?]+\?', content)
            
            for question in questions[:2]:  # Limit per source
                if any(kw in question for kw in keywords):
                    related.append(question.strip())
        
        # Deduplicate and limit
        return list(set(related))[:5]
    
    def _extract_key_findings(self, citations: List[Citation]) -> List[str]:
        """Extract key findings from citations."""
        findings = []
        
        # Top excerpts
        for citation in citations[:5]:
            if citation.relevance_score > 0.7:
                findings.append(citation.excerpt)
        
        return findings
    
    def _calculate_confidence(self, citations: List[Citation], 
                            code_examples: List[CodeExample]) -> float:
        """Calculate confidence score for research results."""
        if not citations:
            return 0.0
        
        # Factors affecting confidence
        source_quality = sum(c.relevance_score for c in citations) / len(citations)
        source_diversity = min(len(set(c.url.split('/')[2] for c in citations if '/' in c.url)) / 5, 1.0)
        code_availability = min(len(code_examples) / 3, 1.0)
        
        # Weighted average
        confidence = (source_quality * 0.5 + source_diversity * 0.3 + code_availability * 0.2)
        
        return min(confidence, 0.95)  # Cap at 95%
    
    def _get_cache_key(self, query: str, depth: int) -> str:
        """Generate cache key for query."""
        return hashlib.md5(f"{query}:{depth}".encode()).hexdigest()
    
    async def export_research(self, result: ResearchResult, 
                            format: str = "json") -> Dict[str, Any]:
        """Export research results in various formats."""
        if format == "json":
            return result.to_dict()
        
        elif format == "markdown":
            md_content = f"""# Research Report: {result.query}

## Summary
{result.summary}

## Key Statistics
- Sources Analyzed: {result.statistics['total_sources']}
- Code Examples Found: {result.statistics['code_examples']}
- Assets Generated: {result.statistics['assets_generated']}
- Confidence Score: {result.confidence_score:.2%}
- Research Depth: {result.research_depth}
- Execution Time: {result.execution_time:.2f}s

## Top Sources
"""
            for i, citation in enumerate(result.citations[:5], 1):
                md_content += f"\n{i}. [{citation.title}]({citation.url})\n   > {citation.excerpt}\n"
            
            if result.code_examples:
                md_content += "\n## Code Examples\n"
                for example in result.code_examples[:3]:
                    md_content += f"\n### {example.description}\n```{example.language}\n{example.code}\n```\n"
            
            return {"format": "markdown", "content": md_content}
        
        elif format == "html":
            # Generate HTML report (simplified)
            html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Research Report: {result.query}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        .citation {{ margin: 20px 0; padding: 10px; background: #f5f5f5; }}
        .code {{ background: #f0f0f0; padding: 10px; overflow-x: auto; }}
        .stats {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }}
        .stat-box {{ background: #e0e0e0; padding: 20px; text-align: center; }}
    </style>
</head>
<body>
    <h1>Research Report: {result.query}</h1>
    
    <h2>Summary</h2>
    <p>{result.summary}</p>
    
    <h2>Key Statistics</h2>
    <div class="stats">
        <div class="stat-box">
            <h3>{result.statistics['total_sources']}</h3>
            <p>Sources Analyzed</p>
        </div>
        <div class="stat-box">
            <h3>{result.statistics['code_examples']}</h3>
            <p>Code Examples</p>
        </div>
        <div class="stat-box">
            <h3>{result.confidence_score:.0%}</h3>
            <p>Confidence Score</p>
        </div>
    </div>
    
    <h2>Top Sources</h2>
    {"".join(f'<div class="citation"><h4><a href="{c.url}">{c.title}</a></h4><p>{c.excerpt}</p></div>' for c in result.citations[:5])}
</body>
</html>
"""
            return {"format": "html", "content": html_content}
        
        else:
            raise ValueError(f"Unsupported export format: {format}")


# Convenience functions
async def conduct_research(query: str, depth: int = 3) -> ResearchResult:
    """Conduct deep research on a query."""
    pipeline = DeepResearchPipeline()
    return await pipeline.research(query, depth)


async def quick_research(query: str) -> Dict[str, Any]:
    """Quick research with depth 1."""
    result = await conduct_research(query, depth=1)
    return {
        "summary": result.summary,
        "top_sources": [c.to_dict() for c in result.citations[:3]],
        "confidence": result.confidence_score
    }


# Export classes and functions
__all__ = [
    'DeepResearchPipeline',
    'ResearchResult',
    'Citation',
    'CodeExample',
    'ResearchAsset',
    'conduct_research',
    'quick_research'
]
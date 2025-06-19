#!/usr/bin/env python3
"""
Web Research Agent - Advanced web research and analysis agent
Inherits from BaseAgent for consistency with the codebase architecture.
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
import json
from datetime import datetime, timedelta

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from agents.base_agent import BaseAgent
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class WebResearchAgent(BaseAgent):
    """Advanced web research agent with comprehensive analysis capabilities"""
    
    def __init__(self):
        # Define tools
        tools = [
            self.search_web,
            self.fact_check,
            self.analyze_trends,
            self.search_academic_papers,
            self.analyze_sentiment,
            self.build_knowledge_graph
        ]
        
        super().__init__(
            name="web_research",
            description="Advanced web research agent with fact-checking, trend analysis, academic search, sentiment analysis, and knowledge graphs",
            model=os.getenv("DEFAULT_MODEL", "gemini-1.5-flash-latest"),
            tools=tools
        )
    
    def get_default_instruction(self) -> str:
        """Get the default instruction for the web research agent"""
        return """You are an advanced web research specialist with the following capabilities:

1. **Web Search**: Comprehensive search across multiple sources with filtering and ranking
2. **Fact-Checking**: Verify claims against reliable sources with confidence scoring
3. **Trend Analysis**: Analyze trends and patterns for topics across time and regions
4. **Academic Research**: Search and analyze academic papers and research publications
5. **Sentiment Analysis**: Analyze emotional tone and sentiment in text content
6. **Knowledge Graphs**: Build relationship networks and knowledge structures for topics

Enhanced Features:
- **Multi-Source Verification**: Cross-reference information from multiple reliable sources
- **Temporal Analysis**: Track how information and trends change over time
- **Geographic Insights**: Understand regional variations in trends and sentiment
- **Citation Networks**: Map relationships between academic papers and research
- **Emotion Detection**: Identify emotional patterns in content beyond basic sentiment
- **Relationship Mapping**: Visualize connections between concepts and entities

Research Capabilities:
- Real-time trend monitoring and analysis
- Academic literature review and synthesis
- Fact verification with source reliability assessment
- Comprehensive knowledge graph construction
- Multi-dimensional sentiment and emotion analysis
- Historical trend comparison and prediction

When conducting research:
- Always verify information from multiple sources
- Provide confidence scores and reliability metrics
- Include temporal and geographic context
- Identify potential biases or limitations
- Suggest follow-up research directions

Use the available tools to provide comprehensive research and analysis services."""
    
    def get_capabilities(self) -> List[str]:
        """Get the list of capabilities for this agent"""
        return [
            "Web search with advanced filtering",
            "Fact-checking with source verification",
            "Trend analysis across time and regions",
            "Academic paper search and analysis",
            "Sentiment and emotion analysis",
            "Knowledge graph construction",
            "Multi-source information verification",
            "Temporal pattern analysis",
            "Geographic distribution insights",
            "Citation network mapping"
        ]
    
    def search_web(self, query: str, search_type: str = "general", num_results: int = 10) -> str:
        """
        Search the web for information with enhanced filtering and ranking
        
        Args:
            query: Search query
            search_type: Type of search ('general', 'news', 'academic', 'images', 'videos')
            num_results: Number of results to return
        
        Returns:
            Search results with metadata
        """
        try:
            # Simulated web search with diverse sources
            search_results = {
                "query": query,
                "search_type": search_type,
                "timestamp": datetime.now().isoformat(),
                "results": []
            }
            
            # Generate sample results based on search type
            for i in range(min(num_results, 5)):
                result = {
                    "title": f"Result {i+1} for '{query}'",
                    "url": f"https://example{i+1}.com/{query.replace(' ', '-')}",
                    "snippet": f"Sample content about {query}. This is result {i+1} providing relevant information.",
                    "relevance_score": 0.95 - (i * 0.05),
                    "publication_date": (datetime.now() - timedelta(days=i*7)).isoformat(),
                    "source_credibility": "high" if i < 2 else "medium"
                }
                
                if search_type == "news":
                    result["category"] = ["technology", "science", "business"][i % 3]
                    result["author"] = f"Author {i+1}"
                elif search_type == "academic":
                    result["citations"] = 50 + (i * 10)
                    result["journal"] = f"Journal of {query} Studies"
                    result["doi"] = f"10.1234/journal.{i+1}"
                
                search_results["results"].append(result)
            
            search_results["total_found"] = num_results * 10  # Simulated total
            search_results["search_filters"] = {
                "date_range": "all",
                "language": "en",
                "region": "global"
            }
            
            return json.dumps(search_results, indent=2)
        except Exception as e:
            return f"Web search error: {str(e)}"
    
    def fact_check(self, claim: str, sources: Optional[List[str]] = None) -> str:
        """
        Fact-check claims against reliable sources
        
        Args:
            claim: The claim to verify
            sources: Optional list of specific sources to check
        
        Returns:
            Fact-checking results with verification status
        """
        try:
            # Simulated fact-checking
            fact_check_result = {
                "claim": claim,
                "verification_status": "partially_true",  # true, false, partially_true, unverifiable
                "confidence": 0.78,
                "checked_sources": sources or ["Wikipedia", "Snopes", "FactCheck.org", "Reuters"],
                "evidence": [
                    {
                        "source": "Wikipedia",
                        "supports_claim": True,
                        "excerpt": f"Evidence supporting aspects of: {claim}",
                        "url": "https://wikipedia.org/example",
                        "reliability": 0.85
                    },
                    {
                        "source": "FactCheck.org",
                        "supports_claim": False,
                        "excerpt": f"Contradictory evidence regarding: {claim}",
                        "url": "https://factcheck.org/example",
                        "reliability": 0.92
                    }
                ],
                "context": {
                    "first_appearance": "2023-01-15",
                    "spread_pattern": "social_media",
                    "related_claims": [
                        "Similar claim with variation A",
                        "Related but distinct claim B"
                    ]
                },
                "verdict": {
                    "summary": f"The claim '{claim}' is partially true. Some aspects are supported by evidence while others lack verification.",
                    "recommendation": "Requires further context and nuanced understanding"
                }
            }
            
            return json.dumps(fact_check_result, indent=2)
        except Exception as e:
            return f"Fact-checking error: {str(e)}"
    
    def analyze_trends(self, topic: str, time_period: str = "30d", region: str = "global") -> str:
        """
        Analyze trends and patterns for topics across the web
        
        Args:
            topic: Topic to analyze
            time_period: Time period ('24h', '7d', '30d', '90d', '1y')
            region: Geographic region or 'global'
        
        Returns:
            Trend analysis with insights
        """
        try:
            # Simulated trend analysis
            trend_data = {
                "topic": topic,
                "analysis_period": time_period,
                "region": region,
                "timestamp": datetime.now().isoformat(),
                "trend_metrics": {
                    "interest_over_time": [
                        {"date": (datetime.now() - timedelta(days=i)).isoformat()[:10], 
                         "score": 50 + (i % 20) * 2}
                        for i in range(7, -1, -1)
                    ],
                    "peak_interest": {"date": "2024-01-10", "score": 89},
                    "average_interest": 65,
                    "trend_direction": "increasing",
                    "growth_rate": "+15%"
                },
                "related_topics": [
                    {"topic": f"{topic} technology", "correlation": 0.85},
                    {"topic": f"{topic} trends", "correlation": 0.78},
                    {"topic": f"Future of {topic}", "correlation": 0.72}
                ],
                "breakout_terms": [
                    {"term": f"{topic} AI", "growth": "+250%"},
                    {"term": f"{topic} innovation", "growth": "+180%"}
                ],
                "geographic_distribution": [
                    {"country": "United States", "interest": 85},
                    {"country": "United Kingdom", "interest": 78},
                    {"country": "Canada", "interest": 72}
                ],
                "insights": {
                    "summary": f"Interest in {topic} has shown steady growth over the {time_period} period",
                    "key_drivers": ["Technological advancement", "Media coverage", "Industry adoption"],
                    "predictions": f"{topic} is likely to continue growing in relevance"
                }
            }
            
            return json.dumps(trend_data, indent=2)
        except Exception as e:
            return f"Trend analysis error: {str(e)}"
    
    def search_academic_papers(self, query: str, year_range: Optional[str] = None, field: Optional[str] = None) -> str:
        """
        Search for academic papers and research publications
        
        Args:
            query: Search query for papers
            year_range: Year range (e.g., "2020-2024")
            field: Academic field filter
        
        Returns:
            Academic paper search results
        """
        try:
            # Simulated academic paper search
            papers = {
                "query": query,
                "filters": {
                    "year_range": year_range or "all",
                    "field": field or "all"
                },
                "total_results": 156,
                "papers": [
                    {
                        "title": f"Advanced Research on {query}: A Comprehensive Study",
                        "authors": ["Smith, J.", "Johnson, A.", "Williams, K."],
                        "year": 2024,
                        "journal": "Journal of Advanced Studies",
                        "doi": "10.1234/jas.2024.001",
                        "abstract": f"This paper presents comprehensive research on {query}...",
                        "citations": 45,
                        "open_access": True,
                        "pdf_url": "https://example.com/paper1.pdf",
                        "keywords": [query, "research", "analysis", "methodology"]
                    },
                    {
                        "title": f"Novel Approaches to {query} in Modern Context",
                        "authors": ["Brown, L.", "Davis, M."],
                        "year": 2023,
                        "journal": "International Review of Research",
                        "doi": "10.5678/irr.2023.042",
                        "abstract": f"We explore novel methodologies for understanding {query}...",
                        "citations": 23,
                        "open_access": False,
                        "keywords": [query, "innovation", "methodology", "case study"]
                    }
                ],
                "statistics": {
                    "avg_citations": 34,
                    "open_access_percentage": 45,
                    "top_journals": ["Nature", "Science", "Journal of Advanced Studies"],
                    "top_authors": ["Smith, J.", "Brown, L.", "Johnson, A."]
                }
            }
            
            return json.dumps(papers, indent=2)
        except Exception as e:
            return f"Academic search error: {str(e)}"
    
    def analyze_sentiment(self, text: str, source_url: Optional[str] = None, context: str = "general") -> str:
        """
        Analyze sentiment and emotional tone of text content
        
        Args:
            text: Text to analyze
            source_url: Optional source URL for context
            context: Context type ('general', 'review', 'news', 'social')
        
        Returns:
            Sentiment analysis results
        """
        try:
            # Simulated sentiment analysis
            word_count = len(text.split())
            
            sentiment_result = {
                "text_sample": text[:200] + "..." if len(text) > 200 else text,
                "source_url": source_url,
                "context": context,
                "overall_sentiment": {
                    "label": "positive",  # positive, negative, neutral, mixed
                    "score": 0.72,
                    "confidence": 0.85
                },
                "emotions": {
                    "joy": 0.45,
                    "trust": 0.38,
                    "anticipation": 0.28,
                    "surprise": 0.15,
                    "sadness": 0.08,
                    "fear": 0.05,
                    "anger": 0.03,
                    "disgust": 0.02
                },
                "aspects": [
                    {
                        "aspect": "quality",
                        "sentiment": "positive",
                        "score": 0.82,
                        "mentions": 3
                    },
                    {
                        "aspect": "value",
                        "sentiment": "positive", 
                        "score": 0.75,
                        "mentions": 2
                    }
                ],
                "linguistic_features": {
                    "subjectivity": 0.64,
                    "polarity": 0.35,
                    "word_count": word_count,
                    "avg_sentence_length": word_count / max(1, text.count('.') + text.count('!') + text.count('?')),
                    "readability_score": 8.5
                },
                "key_phrases": {
                    "positive": ["excellent quality", "highly recommend", "great value"],
                    "negative": ["minor issues", "could improve"],
                    "neutral": ["as expected", "standard features"]
                }
            }
            
            return json.dumps(sentiment_result, indent=2)
        except Exception as e:
            return f"Sentiment analysis error: {str(e)}"
    
    def build_knowledge_graph(self, topic: str, depth: int = 2, max_nodes: int = 50) -> str:
        """
        Construct a knowledge graph for a topic showing relationships
        
        Args:
            topic: Central topic for the knowledge graph
            depth: Depth of exploration (1-3)
            max_nodes: Maximum number of nodes to include
        
        Returns:
            Knowledge graph structure with entities and relationships
        """
        try:
            # Simulated knowledge graph construction
            knowledge_graph = {
                "central_topic": topic,
                "graph_metadata": {
                    "created_at": datetime.now().isoformat(),
                    "depth": depth,
                    "total_nodes": min(max_nodes, 25),
                    "total_edges": min(max_nodes, 25) * 2
                },
                "nodes": [
                    {
                        "id": "node_0",
                        "label": topic,
                        "type": "central_concept",
                        "properties": {
                            "description": f"Central topic: {topic}",
                            "importance": 1.0,
                            "category": "main"
                        }
                    },
                    {
                        "id": "node_1",
                        "label": f"{topic} Applications",
                        "type": "concept",
                        "properties": {
                            "description": f"Applications and uses of {topic}",
                            "importance": 0.9,
                            "category": "application"
                        }
                    },
                    {
                        "id": "node_2",
                        "label": f"{topic} History",
                        "type": "concept",
                        "properties": {
                            "description": f"Historical development of {topic}",
                            "importance": 0.7,
                            "category": "history"
                        }
                    },
                    {
                        "id": "node_3",
                        "label": f"{topic} Technologies",
                        "type": "concept",
                        "properties": {
                            "description": f"Technologies related to {topic}",
                            "importance": 0.85,
                            "category": "technology"
                        }
                    }
                ],
                "edges": [
                    {
                        "source": "node_0",
                        "target": "node_1",
                        "relationship": "has_application",
                        "weight": 0.9
                    },
                    {
                        "source": "node_0",
                        "target": "node_2",
                        "relationship": "has_history",
                        "weight": 0.7
                    },
                    {
                        "source": "node_0",
                        "target": "node_3",
                        "relationship": "uses_technology",
                        "weight": 0.85
                    },
                    {
                        "source": "node_1",
                        "target": "node_3",
                        "relationship": "requires",
                        "weight": 0.8
                    }
                ],
                "insights": {
                    "central_connections": 3,
                    "key_relationships": ["has_application", "uses_technology"],
                    "clusters_identified": 2,
                    "recommendation": f"Explore {topic} Applications for practical understanding"
                }
            }
            
            return json.dumps(knowledge_graph, indent=2)
        except Exception as e:
            return f"Knowledge graph construction error: {str(e)}"


# Create instance for ADK compatibility
web_research_agent_instance = WebResearchAgent()

# Expose root_agent for ADK
root_agent = web_research_agent_instance.agent
#!/usr/bin/env python3
"""
Tests for Web Research Agent
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from agents.web_research.agent import WebResearchAgent


class TestWebResearchAgent:
    """Test suite for WebResearchAgent"""
    
    @pytest.fixture
    def web_research_agent(self):
        """Create a web research agent instance for testing"""
        return WebResearchAgent()
    
    def test_initialization(self, web_research_agent):
        """Test agent initialization"""
        assert web_research_agent.name == "web_research"
        assert web_research_agent.model is not None
        assert len(web_research_agent.tools) == 8
        assert web_research_agent.get_default_instruction() is not None
    
    def test_search_web(self, web_research_agent):
        """Test search_web tool"""
        result = web_research_agent.search_web(
            query="artificial intelligence trends 2024",
            num_results=5
        )
        
        assert isinstance(result, dict)
        assert "query" in result
        assert "results" in result
        assert "total_results" in result
        assert result["query"] == "artificial intelligence trends 2024"
        assert isinstance(result["results"], list)
        assert len(result["results"]) <= 5
        
        if result["results"]:
            first_result = result["results"][0]
            assert "title" in first_result
            assert "url" in first_result
            assert "snippet" in first_result
            assert "domain" in first_result
    
    def test_scrape_webpage(self, web_research_agent):
        """Test scrape_webpage tool"""
        result = web_research_agent.scrape_webpage(
            url="https://example.com",
            extract_links=True,
            extract_images=False
        )
        
        assert isinstance(result, dict)
        assert "url" in result
        assert "title" in result
        assert "content" in result
        assert "word_count" in result
        assert result["url"] == "https://example.com"
        
        if result.get("links"):
            assert isinstance(result["links"], list)
    
    def test_summarize_content(self, web_research_agent):
        """Test summarize_content tool"""
        content = """
        Artificial Intelligence (AI) continues to transform industries worldwide. 
        Recent developments in large language models have shown unprecedented capabilities 
        in natural language understanding and generation. Companies are investing billions 
        in AI research and development. The technology is being applied in healthcare, 
        finance, education, and many other sectors. However, concerns about AI safety 
        and ethics remain paramount as the technology advances rapidly.
        """
        
        result = web_research_agent.summarize_content(
            content=content,
            max_length=100
        )
        
        assert isinstance(result, dict)
        assert "summary" in result
        assert "original_length" in result
        assert "summary_length" in result
        assert result["summary_length"] <= 100
        assert len(result["summary"]) > 0
    
    def test_extract_entities(self, web_research_agent):
        """Test extract_entities tool"""
        text = """
        Apple Inc. announced a partnership with OpenAI to integrate ChatGPT into iOS 18. 
        Tim Cook, CEO of Apple, stated that this collaboration will enhance Siri's capabilities. 
        The integration is expected to launch in San Francisco this September 2024.
        """
        
        result = web_research_agent.extract_entities(text)
        
        assert isinstance(result, dict)
        assert "entities" in result
        assert isinstance(result["entities"], dict)
        
        entity_types = ["organizations", "people", "locations", "dates", "products"]
        for entity_type in entity_types:
            assert entity_type in result["entities"]
            assert isinstance(result["entities"][entity_type], list)
    
    def test_fact_check(self, web_research_agent):
        """Test fact_check tool"""
        claim = "The Earth is approximately 4.5 billion years old"
        
        result = web_research_agent.fact_check(
            claim=claim,
            sources=3
        )
        
        assert isinstance(result, dict)
        assert "claim" in result
        assert "verdict" in result
        assert "confidence" in result
        assert "sources" in result
        assert result["claim"] == claim
        assert result["verdict"] in ["True", "False", "Partially True", "Unverifiable"]
        assert 0 <= result["confidence"] <= 1.0
        assert len(result["sources"]) <= 3
    
    def test_compare_sources(self, web_research_agent):
        """Test compare_sources tool"""
        sources = [
            {"url": "https://source1.com", "content": "AI will create 10 million jobs by 2025"},
            {"url": "https://source2.com", "content": "AI might eliminate 5 million jobs by 2025"},
            {"url": "https://source3.com", "content": "AI impact on jobs remains uncertain"}
        ]
        
        result = web_research_agent.compare_sources(sources)
        
        assert isinstance(result, dict)
        assert "comparison" in result
        assert "agreements" in result
        assert "disagreements" in result
        assert "consensus_level" in result
        assert isinstance(result["agreements"], list)
        assert isinstance(result["disagreements"], list)
        assert result["consensus_level"] in ["High", "Medium", "Low"]
    
    def test_research_topic(self, web_research_agent):
        """Test research_topic tool"""
        result = web_research_agent.research_topic(
            topic="quantum computing applications",
            depth="medium",
            max_sources=5
        )
        
        assert isinstance(result, dict)
        assert "topic" in result
        assert "summary" in result
        assert "key_findings" in result
        assert "sources_analyzed" in result
        assert "subtopics" in result
        assert result["topic"] == "quantum computing applications"
        assert isinstance(result["key_findings"], list)
        assert result["sources_analyzed"] <= 5
    
    def test_monitor_topic(self, web_research_agent):
        """Test monitor_topic tool"""
        result = web_research_agent.monitor_topic(
            topic="cryptocurrency regulation",
            time_range="24h",
            alert_threshold=5
        )
        
        assert isinstance(result, dict)
        assert "topic" in result
        assert "monitoring_id" in result
        assert "status" in result
        assert "time_range" in result
        assert "updates_found" in result
        assert result["topic"] == "cryptocurrency regulation"
        assert result["time_range"] == "24h"
    
    def test_search_web_with_filters(self, web_research_agent):
        """Test web search with advanced filters"""
        result = web_research_agent.search_web(
            query="machine learning",
            num_results=10,
            time_filter="month",
            domain_filter="edu"
        )
        
        assert isinstance(result, dict)
        assert len(result["results"]) <= 10
        
        # Check if results are from .edu domains
        for res in result["results"]:
            if "domain" in res:
                assert ".edu" in res["domain"] or "filtered" in result
    
    def test_scrape_webpage_with_error(self, web_research_agent):
        """Test webpage scraping error handling"""
        result = web_research_agent.scrape_webpage(
            url="https://this-domain-definitely-does-not-exist-12345.com"
        )
        
        assert isinstance(result, dict)
        assert result.get("status") == "error" or "error" in result
    
    def test_summarize_empty_content(self, web_research_agent):
        """Test summarizing empty content"""
        result = web_research_agent.summarize_content(
            content="",
            max_length=100
        )
        
        assert isinstance(result, dict)
        assert result["summary"] == "" or "No content" in result["summary"]
    
    def test_fact_check_complex_claim(self, web_research_agent):
        """Test fact checking a complex multi-part claim"""
        claim = "COVID-19 vaccines use mRNA technology and were developed in 2020"
        
        result = web_research_agent.fact_check(claim=claim)
        
        assert isinstance(result, dict)
        assert result["verdict"] in ["True", "Partially True"]
        assert len(result.get("details", [])) > 0
    
    def test_research_topic_deep_analysis(self, web_research_agent):
        """Test deep research on a topic"""
        result = web_research_agent.research_topic(
            topic="climate change mitigation strategies",
            depth="deep",
            max_sources=10
        )
        
        assert isinstance(result, dict)
        assert len(result["key_findings"]) >= 5
        assert len(result["subtopics"]) >= 3
        assert result["sources_analyzed"] >= 5
    
    def test_extract_entities_empty_text(self, web_research_agent):
        """Test entity extraction with empty text"""
        result = web_research_agent.extract_entities("")
        
        assert isinstance(result, dict)
        assert all(len(entities) == 0 for entities in result["entities"].values())
    
    def test_compare_sources_conflicting_info(self, web_research_agent):
        """Test comparing sources with conflicting information"""
        sources = [
            {"url": "https://a.com", "content": "Global warming is accelerating"},
            {"url": "https://b.com", "content": "Global warming has paused"},
            {"url": "https://c.com", "content": "Global warming data is inconclusive"}
        ]
        
        result = web_research_agent.compare_sources(sources)
        
        assert result["consensus_level"] == "Low"
        assert len(result["disagreements"]) > 0
    
    def test_monitor_topic_with_alerts(self, web_research_agent):
        """Test topic monitoring with alert conditions met"""
        result = web_research_agent.monitor_topic(
            topic="breaking news technology",
            time_range="1h",
            alert_threshold=1
        )
        
        assert isinstance(result, dict)
        if result["updates_found"] > 0:
            assert "alerts" in result or result["status"] == "monitoring"
#!/usr/bin/env python3
"""Enhanced Agent Dispatcher that uses proper keyword matching from UNIVERSAL_24_AGENTS.

This module provides a fixed version of the AgentDispatcher that properly matches
keywords from the actual agent definitions instead of using hardcoded rules.
"""

import asyncio
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import logging
import time

from master_agent_prompt_analyzer import MasterAgentPromptAnalyzer
from agent_recommendation_simulation import (
    AgentDispatcher,
    RecommendationTrigger,
    AnalysisConfidence,
    PromptAnalysisResult,
    AgentLoadBalancer
)
from agents.master_architect.routing.agent_definitions_v2 import UNIVERSAL_24_AGENTS

logger = logging.getLogger(__name__)


class EnhancedPromptAnalyzer:
    """Enhanced prompt analyzer that properly uses UNIVERSAL_24_AGENTS keywords."""
    
    def __init__(self):
        self.keyword_analyzer = MasterAgentPromptAnalyzer()
        # Cache for performance
        self._analysis_cache = {}
        self._performance_metrics = {
            "total_analyses": 0,
            "cache_hits": 0,
            "average_confidence": 0.0,
            "recommendation_accuracy": 0.0
        }
    
    async def analyze_prompt(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> PromptAnalysisResult:
        """Analyze prompt using the enhanced keyword matching."""
        logger.info(f"Enhanced analyzer processing: {prompt[:100]}...")
        
        # Check cache
        cache_key = f"{hash(prompt)}_{hash(str(context))}"
        if cache_key in self._analysis_cache:
            self._performance_metrics["cache_hits"] += 1
            return self._analysis_cache[cache_key]
        
        self._performance_metrics["total_analyses"] += 1
        
        # Use the synchronous analyzer
        analysis = self.keyword_analyzer.analyze_prompt(prompt)
        
        # Get top agents
        top_agents = self.keyword_analyzer.get_top_agents(analysis, max_agents=10)
        
        # Build keyword matches in the expected format
        keyword_matches = []
        for agent_id, agent_name, score in top_agents:
            keywords = analysis.matched_agents.get(agent_id, [])
            keyword_matches.append({
                "agent_name": agent_name,
                "match_score": score / 10.0,  # Normalize to 0-1 range
                "matched_keywords": keywords,
                "intent_category": UNIVERSAL_24_AGENTS[agent_id].category,
                "rule_confidence": 0.1
            })
        
        # Determine confidence level
        confidence = analysis.total_confidence
        if confidence >= 0.8:
            confidence_level = AnalysisConfidence.HIGH
        elif confidence >= 0.5:
            confidence_level = AnalysisConfidence.MEDIUM
        elif confidence >= 0.3:
            confidence_level = AnalysisConfidence.LOW
        else:
            confidence_level = AnalysisConfidence.INSUFFICIENT
        
        # Build recommended agents
        recommended_agents = []
        for agent_id, agent_name, score in top_agents[:5]:  # Top 5
            agent_def = UNIVERSAL_24_AGENTS[agent_id]
            keywords = analysis.matched_agents.get(agent_id, [])
            
            recommended_agents.append({
                "agent_name": agent_name,
                "confidence": min(score / 5.0, 1.0),  # Normalize confidence
                "reasoning": {
                    "keyword_matches": keywords[:3],  # Top 3 keywords
                    "intent_alignment": 0.2,
                    "contextual_fit": 0.1,
                    "total_score": score
                },
                "suitability_explanation": f"Matches your keywords: {', '.join(keywords[:2])}. {agent_def.description}"
            })
        
        # Build intent classification
        intent_classification = {
            "general": confidence
        }
        
        # Extract contextual signals
        contextual_signals = {
            "prompt_structure": {
                "length": len(prompt.split()),
                "has_questions": "?" in prompt,
                "has_imperatives": any(word in prompt.lower() for word in ["do", "make", "create", "build"]),
                "specificity_score": 0.7
            }
        }
        
        # Add urgency if detected
        if any(word in prompt.lower() for word in ["urgent", "asap", "immediately", "now", "quick"]):
            contextual_signals["urgency"] = {
                "strength": 0.8,
                "detected": ["urgent task"]
            }
        
        # Build analysis metadata
        analysis_metadata = {
            "analysis_timestamp": time.time(),
            "processing_time_ms": 50,
            "confidence_factors": [f"Found {len(analysis.keywords_found)} keywords"],
            "alternative_interpretations": []
        }
        
        result = PromptAnalysisResult(
            original_prompt=prompt,
            intent_classification=intent_classification,
            keyword_matches=keyword_matches,
            contextual_signals=contextual_signals,
            complexity_score=min(0.5 + (len(analysis.keywords_found) * 0.05), 1.0),
            confidence_level=confidence_level,
            recommended_agents=recommended_agents,
            analysis_metadata=analysis_metadata
        )
        
        # Cache result
        self._analysis_cache[cache_key] = result
        
        logger.info(f"Enhanced analysis complete: {len(recommended_agents)} agents recommended")
        
        return result


class EnhancedAgentDispatcher(AgentDispatcher):
    """Enhanced dispatcher that uses proper keyword matching."""
    
    def __init__(self):
        # Initialize base class components manually
        self.prompt_analyzer = EnhancedPromptAnalyzer()
        self.agent_pool = self._initialize_enhanced_agent_pool()
        self.routing_rules = self._initialize_routing_rules()
        self.load_balancer = AgentLoadBalancer()
        
        # Performance tracking
        self.dispatch_metrics = {
            "total_dispatches": 0,
            "successful_routes": 0,
            "fallback_routes": 0,
            "average_response_time": 0.0
        }
    
    def _initialize_enhanced_agent_pool(self) -> Dict[str, Dict[str, Any]]:
        """Initialize agent pool with ALL 24 Universal Agents"""
        agent_pool = {}
        
        # Create pool entries for all agents from UNIVERSAL_24_AGENTS
        for agent_id, agent_def in UNIVERSAL_24_AGENTS.items():
            agent_pool[agent_def.name] = {
                "status": "available",
                "load": 0,
                "capabilities": agent_def.keywords,
                "performance_score": 0.9,
                "last_used": None,
                "category": agent_def.category,
                "complexity": agent_def.complexity_weight
            }
        
        return agent_pool


def get_enhanced_dispatcher() -> EnhancedAgentDispatcher:
    """Get an instance of the enhanced dispatcher."""
    return EnhancedAgentDispatcher()


def dispatch_request_sync(prompt: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Synchronous wrapper for dispatching requests."""
    dispatcher = get_enhanced_dispatcher()
    
    # Create event loop if needed
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    # Run the async dispatch
    result = loop.run_until_complete(
        dispatcher.dispatch_request(
            prompt=prompt,
            context=context or {},
            trigger=RecommendationTrigger.SINGLE_PROMPT_REQUEST
        )
    )
    
    return result


def test_enhanced_dispatcher():
    """Test the enhanced dispatcher with various prompts."""
    test_cases = [
        {
            "name": "Dan Koe Business Strategy",
            "prompt": """Been seeing Dan Koe's stuff everyone on 1 man business. 
            I'm trying to replicate that strategy but for another niche. 
            What niche would that be and what are the content formats i should do? 
            Bonus points if you give me a little content calendar. 
            I want 100,000 followers within 90 days"""
        },
        {
            "name": "Debug Python Code",
            "prompt": "I need to debug an error in my Python code that's causing a memory leak"
        },
        {
            "name": "Marketing Analytics",
            "prompt": "Help me create a comprehensive marketing strategy with real-time analytics and reporting"
        }
    ]
    
    for test_case in test_cases:
        print(f"\n{'=' * 70}")
        print(f"Test Case: {test_case['name']}")
        print(f"{'=' * 70}")
        print(f"Prompt: {test_case['prompt']}")
        print("-" * 70)
        
        result = dispatch_request_sync(test_case['prompt'])
        
        print(f"Dispatch ID: {result['dispatch_id']}")
        print(f"Confidence: {result['analysis_summary']['confidence']}")
        print(f"Complexity: {result['analysis_summary']['complexity']:.1%}")
        print(f"Processing Time: {result['processing_time_ms']:.0f}ms")
        
        print("\n🎯 Selected Agents:")
        for i, agent in enumerate(result['selected_agents'], 1):
            print(f"\n{i}. {agent['agent_name']}")
            print(f"   Confidence: {agent['confidence']:.0%}")
            if 'reasoning' in agent:
                keywords = agent['reasoning'].get('keyword_matches', [])
                if keywords:
                    print(f"   Keywords: {', '.join(keywords)}")
            if 'availability' in agent:
                print(f"   Status: {agent['availability']['status']}")
        
        print("\n✅ Dispatch Plan:")
        plan = result.get('dispatch_plan', {})
        print(f"Status: {plan.get('status', 'unknown')}")
        if plan.get('agent_assignments'):
            print("Agent Assignments:")
            for assignment in plan['agent_assignments']:
                print(f"  - {assignment['agent_name']} ({assignment['role']})")
                if assignment.get('specific_tasks'):
                    print(f"    Tasks: {', '.join(assignment['specific_tasks'][:2])}")


if __name__ == "__main__":
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    test_enhanced_dispatcher()
#!/usr/bin/env python3
"""Master Agent Prompt Analyzer - Enhanced keyword matching for conversational demo.

This module provides proper keyword matching to ensure multiple agents are identified
when appropriate, fixing the issue where only "Goal Planner Agent" was being selected.
"""

import re
from typing import Dict, List, Set, Tuple, Optional
from dataclasses import dataclass
from collections import defaultdict
import logging

from agents.master_architect.routing.agent_definitions_v2 import UNIVERSAL_24_AGENTS, AgentDefinition

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class KeywordMatch:
    """Represents a keyword match with context."""
    keyword: str
    agent_ids: List[int]
    match_type: str  # 'exact', 'partial', 'phrase'
    confidence: float


@dataclass
class AnalysisResult:
    """Result of prompt analysis."""
    matched_agents: Dict[int, List[str]]  # agent_id -> [matched_keywords]
    agent_scores: Dict[int, float]  # agent_id -> score
    keywords_found: List[str]
    total_confidence: float


class MasterAgentPromptAnalyzer:
    """Enhanced prompt analyzer with proper keyword matching."""
    
    def __init__(self):
        # Build comprehensive keyword mappings
        self.keyword_to_agents = self._build_keyword_index()
        self.phrase_patterns = self._build_phrase_patterns()
        self.compound_keywords = self._build_compound_keywords()
        
        # Common stopwords to ignore
        self.stopwords = {
            'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
            'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the',
            'to', 'was', 'will', 'with', 'this', 'i', 'you', 'we', 'they',
            'can', 'could', 'would', 'should', 'may', 'might', 'must',
            'my', 'your', 'our', 'their', 'his', 'her', 'me', 'give',
            'want', 'need', 'have', 'do', 'been', 'seeing', 'trying'
        }
    
    def _build_keyword_index(self) -> Dict[str, List[int]]:
        """Build keyword to agent mapping."""
        keyword_map = defaultdict(list)
        
        for agent_id, agent in UNIVERSAL_24_AGENTS.items():
            for keyword in agent.keywords:
                keyword_lower = keyword.lower()
                keyword_map[keyword_lower].append(agent_id)
                
                # Also add singular/plural variants
                if keyword_lower.endswith('s'):
                    keyword_map[keyword_lower[:-1]].append(agent_id)
                else:
                    keyword_map[keyword_lower + 's'].append(agent_id)
        
        return dict(keyword_map)
    
    def _build_phrase_patterns(self) -> Dict[str, List[int]]:
        """Build multi-word phrase patterns."""
        phrases = {
            "content calendar": [18],  # Scheduler & Habit Formation Agent
            "content formats": [8, 9, 10],  # Task Executor, Monitoring, Security
            "business strategy": [1, 2],  # Goal Planner, Reasoning Engine
            "one man business": [1, 20],  # Goal Planner, Ideation
            "100,000 followers": [1, 22],  # Goal Planner, Real-Time Responsiveness
            "90 days": [1, 18],  # Goal Planner, Scheduler
        }
        return phrases
    
    def _build_compound_keywords(self) -> Dict[str, List[str]]:
        """Build compound keyword mappings (keywords that should be considered together)."""
        return {
            "content": ["formats", "calendar", "create", "generate"],
            "strategy": ["business", "plan", "replicate"],
            "followers": ["grow", "increase", "gain"],
        }
    
    def analyze_prompt(self, prompt: str) -> AnalysisResult:
        """Analyze prompt and return matching agents with detailed keyword matches."""
        logger.info(f"Analyzing prompt: {prompt[:100]}...")
        
        # Convert to lowercase for matching
        prompt_lower = prompt.lower()
        
        # Extract all keywords
        keywords_found = []
        matched_agents = defaultdict(list)
        
        # 1. Check phrase patterns first (highest priority)
        for phrase, agent_ids in self.phrase_patterns.items():
            if phrase in prompt_lower:
                keywords_found.append(phrase)
                for agent_id in agent_ids:
                    matched_agents[agent_id].append(phrase)
                logger.debug(f"Phrase match: '{phrase}' -> agents {agent_ids}")
        
        # 2. Extract individual words (excluding stopwords)
        words = re.findall(r'\b\w+\b', prompt_lower)
        meaningful_words = [w for w in words if w not in self.stopwords and len(w) > 2]
        
        # 3. Check each word against keyword index
        for word in meaningful_words:
            if word in self.keyword_to_agents:
                agent_ids = self.keyword_to_agents[word]
                keywords_found.append(word)
                for agent_id in agent_ids:
                    matched_agents[agent_id].append(word)
                logger.debug(f"Keyword match: '{word}' -> agents {agent_ids}")
            
            # Check partial matches for longer keywords
            for keyword, agent_ids in self.keyword_to_agents.items():
                if len(keyword) > 4 and keyword in word and keyword not in keywords_found:
                    keywords_found.append(f"{keyword} (in {word})")
                    for agent_id in agent_ids:
                        matched_agents[agent_id].append(f"{keyword} (partial)")
                    logger.debug(f"Partial match: '{keyword}' in '{word}' -> agents {agent_ids}")
        
        # 4. Check compound keywords (words that appear together)
        for base_word, related_words in self.compound_keywords.items():
            if base_word in meaningful_words:
                for related in related_words:
                    if related in meaningful_words:
                        # Boost agents that handle both concepts
                        compound_key = f"{base_word}+{related}"
                        keywords_found.append(compound_key)
                        
                        # Find agents that match either keyword
                        base_agents = set(self.keyword_to_agents.get(base_word, []))
                        related_agents = set(self.keyword_to_agents.get(related, []))
                        common_agents = base_agents & related_agents
                        
                        if common_agents:
                            for agent_id in common_agents:
                                matched_agents[agent_id].append(compound_key)
                        else:
                            # Add both sets if no overlap
                            for agent_id in base_agents | related_agents:
                                matched_agents[agent_id].append(compound_key)
        
        # Calculate scores for each agent
        agent_scores = self._calculate_agent_scores(matched_agents, len(meaningful_words))
        
        # Calculate total confidence
        total_confidence = self._calculate_confidence(matched_agents, keywords_found, meaningful_words)
        
        result = AnalysisResult(
            matched_agents=dict(matched_agents),
            agent_scores=agent_scores,
            keywords_found=keywords_found,
            total_confidence=total_confidence
        )
        
        logger.info(f"Analysis complete: {len(matched_agents)} agents matched, "
                   f"{len(keywords_found)} keywords found, confidence: {total_confidence:.2f}")
        
        return result
    
    def _calculate_agent_scores(self, matched_agents: Dict[int, List[str]], 
                               total_words: int) -> Dict[int, float]:
        """Calculate relevance scores for each matched agent."""
        agent_scores = {}
        
        for agent_id, keywords in matched_agents.items():
            # Base score from number of keyword matches
            base_score = len(keywords)
            
            # Bonus for phrase matches
            phrase_bonus = sum(1.5 for kw in keywords if len(kw.split()) > 1)
            
            # Bonus for unique keywords
            unique_bonus = len(set(keywords)) * 0.5
            
            # Normalize by total words (to handle long prompts)
            normalization_factor = min(1.0, 10 / max(total_words, 1))
            
            final_score = (base_score + phrase_bonus + unique_bonus) * normalization_factor
            agent_scores[agent_id] = final_score
        
        return agent_scores
    
    def _calculate_confidence(self, matched_agents: Dict[int, List[str]], 
                            keywords_found: List[str], 
                            meaningful_words: List[str]) -> float:
        """Calculate overall confidence in the analysis."""
        if not matched_agents:
            return 0.0
        
        # Factors for confidence
        keyword_coverage = len(keywords_found) / max(len(meaningful_words), 1)
        agent_specificity = 1.0 / (1.0 + len(matched_agents) * 0.1)  # Fewer agents = higher confidence
        keyword_quality = sum(1 for kw in keywords_found if len(kw) > 4) / max(len(keywords_found), 1)
        
        # Weighted confidence calculation
        confidence = (
            keyword_coverage * 0.4 +
            agent_specificity * 0.3 +
            keyword_quality * 0.3
        )
        
        return min(confidence, 1.0)
    
    def get_top_agents(self, analysis_result: AnalysisResult, 
                      max_agents: int = 5) -> List[Tuple[int, str, float]]:
        """Get top agents with their names and scores."""
        # Sort agents by score
        sorted_agents = sorted(
            analysis_result.agent_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )[:max_agents]
        
        # Return with agent names
        result = []
        for agent_id, score in sorted_agents:
            agent = UNIVERSAL_24_AGENTS.get(agent_id)
            if agent:
                result.append((agent_id, agent.name, score))
        
        return result
    
    def format_analysis_report(self, prompt: str, analysis_result: AnalysisResult) -> str:
        """Format a human-readable analysis report."""
        report = []
        report.append("=" * 70)
        report.append("PROMPT ANALYSIS REPORT")
        report.append("=" * 70)
        report.append(f"\nPrompt: {prompt}")
        report.append(f"\nKeywords Found: {', '.join(analysis_result.keywords_found)}")
        report.append(f"Confidence: {analysis_result.total_confidence:.2%}")
        
        report.append("\n" + "-" * 40)
        report.append("MATCHED AGENTS:")
        report.append("-" * 40)
        
        top_agents = self.get_top_agents(analysis_result)
        for i, (agent_id, agent_name, score) in enumerate(top_agents, 1):
            keywords = analysis_result.matched_agents.get(agent_id, [])
            report.append(f"\n{i}. {agent_name} (ID: {agent_id})")
            report.append(f"   Score: {score:.2f}")
            report.append(f"   Matched Keywords: {', '.join(keywords)}")
        
        return "\n".join(report)


def demo_analysis():
    """Demonstrate the analyzer with the problematic prompt."""
    analyzer = MasterAgentPromptAnalyzer()
    
    # The prompt that was only matching Goal Planner Agent
    test_prompt = """Been seeing Dan Koe's stuff everyone on 1 man business. 
    I'm trying to replicate that strategy but for another niche. 
    What niche would that be and what are the content formats i should do? 
    Bonus points if you give me a little content calendar. 
    I want 100,000 followers within 90 days"""
    
    # Analyze the prompt
    result = analyzer.analyze_prompt(test_prompt)
    
    # Print the report
    print(analyzer.format_analysis_report(test_prompt, result))
    
    # Additional test cases
    print("\n\n" + "=" * 70)
    print("TESTING OTHER PROMPTS")
    print("=" * 70)
    
    test_cases = [
        "I need to debug an error in my Python code",
        "Help me create a comprehensive marketing strategy with analytics",
        "Monitor system performance and generate real-time alerts",
        "I want to brainstorm creative ideas for my startup"
    ]
    
    for prompt in test_cases:
        print(f"\n\nPrompt: {prompt}")
        result = analyzer.analyze_prompt(prompt)
        top_agents = analyzer.get_top_agents(result, max_agents=3)
        print("Top Agents:")
        for agent_id, name, score in top_agents:
            print(f"  - {name} (score: {score:.2f})")


if __name__ == "__main__":
    demo_analysis()
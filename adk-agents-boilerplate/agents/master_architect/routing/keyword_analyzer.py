"""Keyword Analyzer for Master Architect V2.0 Enhanced.

Analyzes user prompts to identify relevant agents based on keywords.
"""

import re
from typing import List, Tuple, Dict, Set, Any
from collections import Counter
import logging

from .agent_definitions import UNIVERSAL_24_AGENTS, KEYWORD_TO_AGENTS, AgentDefinition

logger = logging.getLogger(__name__)


class KeywordAnalyzer:
    """Analyzes prompts to match with appropriate agents based on keywords."""
    
    def __init__(self):
        self.keyword_map = KEYWORD_TO_AGENTS
        self.agents = UNIVERSAL_24_AGENTS
        
        # Common stopwords to ignore
        self.stopwords = {
            'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
            'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the',
            'to', 'was', 'will', 'with', 'the', 'this', 'i', 'you', 'we',
            'can', 'could', 'would', 'should', 'may', 'might', 'must',
            'my', 'your', 'our', 'their', 'his', 'her', 'its'
        }
        
        # Synonyms mapping
        self.synonyms = {
            'create': ['build', 'make', 'develop', 'construct', 'generate'],
            'plan': ['strategy', 'organize', 'prepare', 'design'],
            'analyze': ['examine', 'investigate', 'study', 'evaluate'],
            'fix': ['repair', 'solve', 'debug', 'troubleshoot'],
            'improve': ['enhance', 'optimize', 'upgrade', 'refine'],
            'monitor': ['watch', 'track', 'observe', 'supervise'],
            'execute': ['run', 'perform', 'implement', 'carry out'],
            'test': ['verify', 'validate', 'check', 'assess']
        }
        
        # Build reverse synonym mapping
        self.reverse_synonyms = {}
        for base_word, synonym_list in self.synonyms.items():
            for synonym in synonym_list:
                self.reverse_synonyms[synonym] = base_word
    
    def analyze(self, prompt: str) -> Tuple[List[int], float]:
        """
        Analyze prompt and return matched agent IDs with confidence score.
        
        Args:
            prompt: User input prompt
            
        Returns:
            Tuple of (agent_ids, confidence_score)
        """
        # Clean and tokenize prompt
        tokens = self._tokenize(prompt)
        
        # Extract keywords
        keywords = self._extract_keywords(tokens)
        
        # Find matching agents
        agent_matches = self._match_agents(keywords)
        
        # Calculate confidence
        confidence = self._calculate_confidence(agent_matches, keywords, tokens)
        
        # Get top agents
        top_agents = self._get_top_agents(agent_matches)
        
        logger.debug(f"Keyword analysis: {len(top_agents)} agents matched with confidence {confidence}")
        
        return top_agents, confidence
    
    def _tokenize(self, text: str) -> List[str]:
        """Tokenize and clean text."""
        # Convert to lowercase
        text = text.lower()
        
        # Split on whitespace and punctuation
        tokens = re.findall(r'\b\w+\b', text)
        
        # Remove stopwords
        tokens = [t for t in tokens if t not in self.stopwords]
        
        return tokens
    
    def _extract_keywords(self, tokens: List[str]) -> List[str]:
        """Extract meaningful keywords from tokens."""
        keywords = []
        
        for token in tokens:
            # Check if token is a direct keyword
            if token in self.keyword_map:
                keywords.append(token)
            
            # Check synonyms
            elif token in self.reverse_synonyms:
                base_word = self.reverse_synonyms[token]
                if base_word in self.keyword_map:
                    keywords.append(base_word)
            
            # Check partial matches (e.g., 'planning' matches 'plan')
            else:
                for keyword in self.keyword_map:
                    if token.startswith(keyword) or keyword.startswith(token):
                        if abs(len(token) - len(keyword)) <= 3:  # Allow small variations
                            keywords.append(keyword)
                            break
        
        return keywords
    
    def _match_agents(self, keywords: List[str]) -> Dict[int, int]:
        """Match keywords to agents and count occurrences."""
        agent_scores = Counter()
        
        for keyword in keywords:
            if keyword in self.keyword_map:
                for agent_id in self.keyword_map[keyword]:
                    agent_scores[agent_id] += 1
        
        return dict(agent_scores)
    
    def _calculate_confidence(self, agent_matches: Dict[int, int], 
                            keywords: List[str], tokens: List[str]) -> float:
        """Calculate confidence score for the matches."""
        if not agent_matches:
            return 0.0
        
        # Factors for confidence calculation
        total_keywords = len(keywords)
        total_tokens = len(tokens)
        matched_agents = len(agent_matches)
        max_score = max(agent_matches.values()) if agent_matches else 0
        
        # Calculate base confidence
        if total_tokens == 0:
            return 0.0
        
        keyword_ratio = total_keywords / total_tokens
        
        # High confidence if:
        # - High keyword to token ratio
        # - Few agents matched (specific)
        # - High match score for top agent
        confidence = 0.0
        
        # Keyword coverage (0.4 weight)
        confidence += keyword_ratio * 0.4
        
        # Specificity (0.3 weight) - fewer agents is better
        if matched_agents <= 3:
            confidence += 0.3
        elif matched_agents <= 5:
            confidence += 0.2
        elif matched_agents <= 8:
            confidence += 0.1
        
        # Match strength (0.3 weight)
        if max_score >= 3:
            confidence += 0.3
        elif max_score >= 2:
            confidence += 0.2
        elif max_score >= 1:
            confidence += 0.1
        
        return min(confidence, 1.0)
    
    def _get_top_agents(self, agent_matches: Dict[int, int], max_agents: int = 5) -> List[int]:
        """Get top matching agents sorted by score."""
        if not agent_matches:
            return []
        
        # Sort by score (descending) and agent ID (ascending for stability)
        sorted_agents = sorted(
            agent_matches.items(),
            key=lambda x: (-x[1], x[0])
        )
        
        # Return top agents
        return [agent_id for agent_id, score in sorted_agents[:max_agents]]
    
    def get_agent_keywords(self, agent_id: int) -> List[str]:
        """Get keywords for a specific agent."""
        agent = self.agents.get(agent_id)
        if agent:
            return agent.keywords
        return []
    
    def suggest_keywords(self, partial_keyword: str) -> List[str]:
        """Suggest keywords based on partial input."""
        suggestions = []
        partial_lower = partial_keyword.lower()
        
        for keyword in self.keyword_map:
            if keyword.startswith(partial_lower):
                suggestions.append(keyword)
        
        return sorted(suggestions)[:10]
    
    def analyze_with_context(self, prompt: str, context: Dict[str, Any]) -> Tuple[List[int], float]:
        """Analyze prompt with additional context."""
        # Start with basic analysis
        agent_ids, confidence = self.analyze(prompt)
        
        # Boost confidence based on context
        if context.get('previous_agents'):
            # Check if suggested agents are related to previous ones
            prev_agents = set(context['previous_agents'])
            current_agents = set(agent_ids)
            
            # Look for agent dependencies
            for agent_id in current_agents:
                agent = self.agents.get(agent_id)
                if agent and agent.dependencies:
                    if any(dep in prev_agents for dep in agent.dependencies):
                        confidence = min(confidence * 1.1, 1.0)
        
        if context.get('domain'):
            # Boost agents matching the domain
            domain_keywords = context['domain'].lower().split()
            domain_agents = []
            
            for keyword in domain_keywords:
                if keyword in self.keyword_map:
                    domain_agents.extend(self.keyword_map[keyword])
            
            # Reorder to prioritize domain-specific agents
            domain_set = set(domain_agents)
            prioritized = []
            remaining = []
            
            for agent_id in agent_ids:
                if agent_id in domain_set:
                    prioritized.append(agent_id)
                else:
                    remaining.append(agent_id)
            
            agent_ids = prioritized + remaining
        
        return agent_ids, confidence
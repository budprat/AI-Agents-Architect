"""Complexity Assessor for Master Architect V2.0 Enhanced.

Assesses the complexity of user requests to determine routing strategy.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import re
import logging

from .agent_definitions import UNIVERSAL_24_AGENTS, AgentDefinition, AgentCategory

logger = logging.getLogger(__name__)


@dataclass
class ComplexityScore:
    """Detailed complexity assessment."""
    score: float  # 0.0 (simple) to 1.0 (very complex)
    factors: Dict[str, float]
    reasoning: str
    recommended_route: str  # "quick" or "deep"
    estimated_agents: int
    estimated_time: str


class ComplexityAssessor:
    """Assesses request complexity to determine optimal routing."""
    
    def __init__(self):
        self.agents = UNIVERSAL_24_AGENTS
        
        # Complexity indicators
        self.complexity_indicators = {
            'high': [
                'complex', 'advanced', 'sophisticated', 'comprehensive',
                'multi-step', 'integrate', 'architect', 'design system',
                'production', 'enterprise', 'scalable', 'distributed',
                'real-time', 'concurrent', 'parallel', 'optimize'
            ],
            'medium': [
                'analyze', 'evaluate', 'compare', 'implement', 'build',
                'create', 'develop', 'configure', 'setup', 'customize',
                'automate', 'workflow', 'pipeline', 'process'
            ],
            'low': [
                'simple', 'basic', 'quick', 'easy', 'straightforward',
                'check', 'list', 'show', 'display', 'get', 'find',
                'what is', 'how to', 'explain', 'describe'
            ]
        }
        
        # Domain complexity weights
        self.domain_complexity = {
            'healthcare': 0.8,
            'finance': 0.8,
            'legal': 0.9,
            'security': 0.9,
            'ai/ml': 0.7,
            'web': 0.4,
            'data': 0.6,
            'automation': 0.5,
            'general': 0.3
        }
        
        # Task type complexity
        self.task_complexity = {
            'system_design': 0.9,
            'architecture': 0.9,
            'integration': 0.8,
            'optimization': 0.8,
            'debugging': 0.7,
            'implementation': 0.6,
            'configuration': 0.5,
            'query': 0.3,
            'information': 0.2
        }
    
    def assess(self, prompt: str, matched_agents: List[int], 
               agent_definitions: Dict[int, AgentDefinition]) -> ComplexityScore:
        """
        Assess the complexity of a request.
        
        Args:
            prompt: User input prompt
            matched_agents: List of matched agent IDs
            agent_definitions: Dictionary of agent definitions
            
        Returns:
            ComplexityScore with detailed assessment
        """
        factors = {}
        
        # 1. Analyze prompt complexity
        prompt_complexity = self._analyze_prompt_complexity(prompt)
        factors['prompt_complexity'] = prompt_complexity
        
        # 2. Analyze agent complexity
        agent_complexity = self._analyze_agent_complexity(matched_agents)
        factors['agent_complexity'] = agent_complexity
        
        # 3. Analyze task type
        task_complexity = self._analyze_task_complexity(prompt)
        factors['task_complexity'] = task_complexity
        
        # 4. Analyze requirements
        requirements_complexity = self._analyze_requirements(prompt)
        factors['requirements_complexity'] = requirements_complexity
        
        # 5. Analyze interdependencies
        dependency_complexity = self._analyze_dependencies(matched_agents)
        factors['dependency_complexity'] = dependency_complexity
        
        # Calculate weighted score
        weights = {
            'prompt_complexity': 0.25,
            'agent_complexity': 0.20,
            'task_complexity': 0.25,
            'requirements_complexity': 0.20,
            'dependency_complexity': 0.10
        }
        
        total_score = sum(factors[key] * weights[key] for key in weights)
        
        # Determine routing recommendation
        if total_score < 0.3 and len(matched_agents) <= 3:
            recommended_route = "quick"
            estimated_time = "30-60 seconds"
        elif total_score < 0.6:
            recommended_route = "deep"
            estimated_time = "2-5 minutes"
        else:
            recommended_route = "deep"
            estimated_time = "5-10 minutes"
        
        # Generate reasoning
        reasoning = self._generate_reasoning(factors, matched_agents)
        
        return ComplexityScore(
            score=total_score,
            factors=factors,
            reasoning=reasoning,
            recommended_route=recommended_route,
            estimated_agents=len(matched_agents),
            estimated_time=estimated_time
        )
    
    def _analyze_prompt_complexity(self, prompt: str) -> float:
        """Analyze complexity based on prompt content."""
        prompt_lower = prompt.lower()
        score = 0.3  # Base score
        
        # Check for complexity indicators
        high_count = sum(1 for indicator in self.complexity_indicators['high'] 
                        if indicator in prompt_lower)
        medium_count = sum(1 for indicator in self.complexity_indicators['medium'] 
                          if indicator in prompt_lower)
        low_count = sum(1 for indicator in self.complexity_indicators['low'] 
                       if indicator in prompt_lower)
        
        # Adjust score based on indicators
        if high_count > 0:
            score += high_count * 0.15
        if medium_count > 0:
            score += medium_count * 0.08
        if low_count > 0:
            score -= low_count * 0.05
        
        # Check prompt length (longer often means more complex)
        word_count = len(prompt.split())
        if word_count > 100:
            score += 0.2
        elif word_count > 50:
            score += 0.1
        elif word_count < 20:
            score -= 0.1
        
        # Check for multiple requirements (bullets, numbers, etc.)
        if re.search(r'(\n[-*•]|\n\d+\.)', prompt):
            score += 0.15
        
        return max(0.0, min(1.0, score))
    
    def _analyze_agent_complexity(self, matched_agents: List[int]) -> float:
        """Analyze complexity based on matched agents."""
        if not matched_agents:
            return 0.0
        
        # Get complexity weights of matched agents
        complexities = []
        for agent_id in matched_agents:
            if agent_id in self.agents:
                complexities.append(self.agents[agent_id].complexity_weight)
        
        if not complexities:
            return 0.3
        
        # Average complexity with boost for multiple agents
        avg_complexity = sum(complexities) / len(complexities)
        
        # Boost for multiple agents (coordination complexity)
        if len(matched_agents) > 5:
            avg_complexity += 0.2
        elif len(matched_agents) > 3:
            avg_complexity += 0.1
        
        return min(1.0, avg_complexity)
    
    def _analyze_task_complexity(self, prompt: str) -> float:
        """Analyze complexity based on task type."""
        prompt_lower = prompt.lower()
        
        # Check for task type keywords
        max_complexity = 0.3  # Default
        
        for task_type, complexity in self.task_complexity.items():
            # Simple keyword matching
            if task_type.replace('_', ' ') in prompt_lower:
                max_complexity = max(max_complexity, complexity)
            
            # Check related terms
            if task_type == 'system_design' and any(term in prompt_lower for term in 
                ['design system', 'architect', 'blueprint']):
                max_complexity = max(max_complexity, complexity)
            elif task_type == 'debugging' and any(term in prompt_lower for term in 
                ['debug', 'fix', 'error', 'issue', 'problem']):
                max_complexity = max(max_complexity, complexity)
        
        return max_complexity
    
    def _analyze_requirements(self, prompt: str) -> float:
        """Analyze complexity based on requirements."""
        score = 0.2  # Base score
        
        # Check for specific requirement patterns
        requirements_patterns = [
            (r'must\s+(?:have|support|include)', 0.1),
            (r'should\s+(?:be able to|support|handle)', 0.08),
            (r'need(?:s)?\s+to', 0.08),
            (r'require(?:s|ments?)?', 0.1),
            (r'constraint(?:s)?', 0.12),
            (r'performance|scalability|security', 0.15),
            (r'integration|api|interface', 0.12),
            (r'compliance|regulation|standard', 0.15)
        ]
        
        for pattern, weight in requirements_patterns:
            if re.search(pattern, prompt, re.IGNORECASE):
                score += weight
        
        # Check for multiple requirements
        requirement_count = len(re.findall(r'(?:must|should|need|require)', prompt, re.IGNORECASE))
        if requirement_count > 5:
            score += 0.2
        elif requirement_count > 3:
            score += 0.1
        
        return min(1.0, score)
    
    def _analyze_dependencies(self, matched_agents: List[int]) -> float:
        """Analyze complexity based on agent dependencies."""
        if len(matched_agents) <= 1:
            return 0.0
        
        # Check for interdependencies
        dependency_count = 0
        for agent_id in matched_agents:
            if agent_id in self.agents:
                agent = self.agents[agent_id]
                # Count dependencies that are also in matched agents
                dependency_count += len(set(agent.dependencies) & set(matched_agents))
        
        # Calculate complexity based on dependencies
        if dependency_count > 5:
            return 0.8
        elif dependency_count > 3:
            return 0.6
        elif dependency_count > 1:
            return 0.4
        elif dependency_count > 0:
            return 0.2
        
        return 0.0
    
    def _generate_reasoning(self, factors: Dict[str, float], 
                          matched_agents: List[int]) -> str:
        """Generate human-readable reasoning for complexity assessment."""
        reasons = []
        
        # Analyze main complexity driver
        sorted_factors = sorted(factors.items(), key=lambda x: x[1], reverse=True)
        top_factor, top_score = sorted_factors[0]
        
        if top_score > 0.7:
            reasons.append(f"High {top_factor.replace('_', ' ')} detected ({top_score:.1f})")
        elif top_score > 0.4:
            reasons.append(f"Moderate {top_factor.replace('_', ' ')} detected ({top_score:.1f})")
        
        # Agent analysis
        if len(matched_agents) > 5:
            reasons.append(f"Multiple agents required ({len(matched_agents)})")
        elif len(matched_agents) > 3:
            reasons.append(f"Several agents needed ({len(matched_agents)})")
        
        # Check for specific complexity indicators
        if factors.get('requirements_complexity', 0) > 0.6:
            reasons.append("Complex requirements detected")
        
        if factors.get('dependency_complexity', 0) > 0.4:
            reasons.append("Agent interdependencies present")
        
        return " | ".join(reasons) if reasons else "Standard complexity task"
    
    def suggest_simplification(self, prompt: str, complexity_score: ComplexityScore) -> Optional[str]:
        """Suggest how to simplify a complex request."""
        if complexity_score.score < 0.5:
            return None
        
        suggestions = []
        
        # Check factors
        factors = complexity_score.factors
        
        if factors.get('prompt_complexity', 0) > 0.7:
            suggestions.append("Break down into smaller, focused requests")
        
        if factors.get('requirements_complexity', 0) > 0.7:
            suggestions.append("Prioritize core requirements first")
        
        if complexity_score.estimated_agents > 5:
            suggestions.append("Focus on primary goal to reduce agent coordination")
        
        if not suggestions:
            return None
        
        return "To simplify: " + "; ".join(suggestions)
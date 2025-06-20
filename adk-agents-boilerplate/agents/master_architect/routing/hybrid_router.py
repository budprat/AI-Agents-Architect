"""Hybrid Router for Master Architect V2.0 Enhanced.

Intelligent routing engine that combines keyword matching with complexity assessment.
"""

from typing import List, Dict, Any, Optional, Literal
from dataclasses import dataclass
from datetime import datetime
import logging
import asyncio

from .agent_definitions import UNIVERSAL_24_AGENTS, AgentDefinition, AgentCategory
from .keyword_analyzer import KeywordAnalyzer
from .complexity_assessor import ComplexityAssessor, ComplexityScore

logger = logging.getLogger(__name__)


@dataclass
class RoutingDecision:
    """Routing decision with all necessary information."""
    route_type: Literal["quick", "deep"]
    selected_agents: List[int]
    complexity: ComplexityScore
    confidence: float
    estimated_time: str
    reasoning: str
    metadata: Dict[str, Any]
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


class HybridRouter:
    """Intelligent routing engine for Master Architect V2.0."""
    
    def __init__(self):
        self.analyzer = KeywordAnalyzer()
        self.complexity_assessor = ComplexityAssessor()
        self.agent_definitions = UNIVERSAL_24_AGENTS
        
        # Routing configuration
        self.config = {
            'quick_route': {
                'max_agents': 3,
                'max_complexity': 0.3,
                'min_confidence': 0.7,
                'timeout': 30  # seconds
            },
            'deep_route': {
                'enable_research': True,
                'enable_first_principles': True,
                'timeout': 600  # seconds
            }
        }
        
        # Routing history for learning
        self.routing_history = []
    
    async def route(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> RoutingDecision:
        """
        Route prompt to appropriate execution path.
        
        Args:
            prompt: User input prompt
            context: Optional context information
            
        Returns:
            RoutingDecision with routing details
        """
        logger.info(f"Routing request: {prompt[:100]}...")
        
        # Step 1: Keyword analysis
        if context:
            keyword_matches, confidence = self.analyzer.analyze_with_context(prompt, context)
        else:
            keyword_matches, confidence = self.analyzer.analyze(prompt)
        
        logger.debug(f"Keyword matches: {keyword_matches}, confidence: {confidence}")
        
        # Step 2: Complexity assessment
        complexity = self.complexity_assessor.assess(
            prompt=prompt,
            matched_agents=keyword_matches,
            agent_definitions=self.agent_definitions
        )
        
        logger.debug(f"Complexity score: {complexity.score}, route: {complexity.recommended_route}")
        
        # Step 3: Make routing decision
        decision = self._make_routing_decision(
            prompt=prompt,
            keyword_matches=keyword_matches,
            confidence=confidence,
            complexity=complexity,
            context=context
        )
        
        # Step 4: Record for learning
        self._record_decision(decision)
        
        logger.info(f"Routing decision: {decision.route_type} with {len(decision.selected_agents)} agents")
        
        return decision
    
    def _make_routing_decision(self, prompt: str, keyword_matches: List[int],
                              confidence: float, complexity: ComplexityScore,
                              context: Optional[Dict[str, Any]]) -> RoutingDecision:
        """Make the final routing decision."""
        
        # Check for explicit routing hints
        prompt_lower = prompt.lower()
        force_quick = any(hint in prompt_lower for hint in ['quick:', 'simple:', 'fast:'])
        force_deep = any(hint in prompt_lower for hint in ['deep:', 'research:', 'comprehensive:'])
        
        # Determine route type
        config = self.config
        
        if force_quick and not force_deep:
            route_type = "quick"
            reasoning = "Explicit quick mode requested"
        elif force_deep and not force_quick:
            route_type = "deep"
            reasoning = "Explicit deep mode requested"
        elif (complexity.score < config['quick_route']['max_complexity'] and 
              len(keyword_matches) <= config['quick_route']['max_agents'] and
              confidence >= config['quick_route']['min_confidence']):
            route_type = "quick"
            reasoning = f"Simple task with {len(keyword_matches)} specific agents"
        else:
            route_type = "deep"
            reasoning = complexity.reasoning or "Complex task requiring comprehensive analysis"
        
        # Select agents based on route type
        if route_type == "quick":
            # For quick route, use only the matched agents
            selected_agents = keyword_matches[:config['quick_route']['max_agents']]
            estimated_time = "30-60 seconds"
        else:
            # For deep route, start with matched agents but may discover more
            selected_agents = keyword_matches
            estimated_time = complexity.estimated_time
            
            # Add reasoning agents for deep analysis if not already included
            reasoning_agents = [2, 4]  # Reasoning Engine and Critical Evaluation
            for agent_id in reasoning_agents:
                if agent_id not in selected_agents and len(selected_agents) < 10:
                    selected_agents.append(agent_id)
        
        # Build metadata
        metadata = {
            'keyword_confidence': confidence,
            'complexity_factors': complexity.factors,
            'forced_route': force_quick or force_deep,
            'context_provided': context is not None
        }
        
        if context:
            metadata['context_keys'] = list(context.keys())
        
        return RoutingDecision(
            route_type=route_type,
            selected_agents=selected_agents,
            complexity=complexity,
            confidence=confidence,
            estimated_time=estimated_time,
            reasoning=reasoning,
            metadata=metadata
        )
    
    def _record_decision(self, decision: RoutingDecision):
        """Record routing decision for future learning."""
        # Keep only recent history
        if len(self.routing_history) > 1000:
            self.routing_history = self.routing_history[-900:]
        
        self.routing_history.append({
            'timestamp': decision.timestamp,
            'route_type': decision.route_type,
            'agent_count': len(decision.selected_agents),
            'complexity': decision.complexity.score,
            'confidence': decision.confidence
        })
    
    async def execute_quick_route(self, prompt: str, agents: List[int]) -> Dict[str, Any]:
        """Execute quick routing path."""
        logger.info(f"Executing quick route with agents: {agents}")
        
        # This will be implemented to use ADK agents directly
        # For now, return a placeholder
        return {
            'status': 'completed',
            'route': 'quick',
            'agents_used': agents,
            'execution_time': '45 seconds',
            'result': f"Quick execution with agents: {[self.agent_definitions[id].name for id in agents]}"
        }
    
    async def execute_deep_route(self, prompt: str, initial_agents: List[int],
                               complexity: ComplexityScore) -> Dict[str, Any]:
        """Execute deep routing path with first-principles analysis."""
        logger.info(f"Executing deep route with initial agents: {initial_agents}")
        
        # This will integrate with existing first-principles workflow
        # For now, return a placeholder
        return {
            'status': 'completed',
            'route': 'deep',
            'initial_agents': initial_agents,
            'discovered_agents': [],  # Will be populated by first-principles
            'complexity': complexity.score,
            'execution_time': complexity.estimated_time,
            'result': "Deep analysis with first-principles discovery"
        }
    
    def get_routing_stats(self) -> Dict[str, Any]:
        """Get routing statistics."""
        if not self.routing_history:
            return {'total_routes': 0}
        
        total = len(self.routing_history)
        quick_routes = sum(1 for r in self.routing_history if r['route_type'] == 'quick')
        deep_routes = total - quick_routes
        
        avg_complexity = sum(r['complexity'] for r in self.routing_history) / total
        avg_confidence = sum(r['confidence'] for r in self.routing_history) / total
        
        return {
            'total_routes': total,
            'quick_routes': quick_routes,
            'deep_routes': deep_routes,
            'quick_percentage': (quick_routes / total) * 100,
            'average_complexity': avg_complexity,
            'average_confidence': avg_confidence
        }
    
    def suggest_route_optimization(self, prompt: str, decision: RoutingDecision) -> Optional[str]:
        """Suggest how to optimize routing for better performance."""
        suggestions = []
        
        if decision.route_type == "deep" and decision.complexity.score < 0.5:
            suggestions.append("Consider using 'quick:' prefix for faster execution")
        
        if len(decision.selected_agents) > 5:
            suggestions.append("Try to be more specific to reduce agent count")
        
        if decision.confidence < 0.5:
            suggestions.append("Use more specific keywords for better agent matching")
        
        # Check with complexity assessor
        simplification = self.complexity_assessor.suggest_simplification(prompt, decision.complexity)
        if simplification:
            suggestions.append(simplification)
        
        return " | ".join(suggestions) if suggestions else None
    
    def get_agents_for_task(self, task_description: str) -> List[int]:
        """Get recommended agents for a specific task."""
        agents, _ = self.analyzer.analyze(task_description)
        return agents
    
    def explain_routing(self, decision: RoutingDecision) -> str:
        """Generate detailed explanation of routing decision."""
        explanation = [
            f"🔄 **Routing Decision: {decision.route_type.upper()} ROUTE**",
            f"",
            f"**Selected Agents ({len(decision.selected_agents)}):**"
        ]
        
        for agent_id in decision.selected_agents:
            agent = self.agent_definitions.get(agent_id)
            if agent:
                explanation.append(f"  • {agent.name} (ID: {agent_id})")
        
        explanation.extend([
            f"",
            f"**Analysis:**",
            f"  • Complexity Score: {decision.complexity.score:.2f}/1.0",
            f"  • Confidence: {decision.confidence:.2f}/1.0",
            f"  • Estimated Time: {decision.estimated_time}",
            f"",
            f"**Reasoning:** {decision.reasoning}",
            f"",
            f"**Complexity Factors:**"
        ])
        
        for factor, score in decision.complexity.factors.items():
            explanation.append(f"  • {factor.replace('_', ' ').title()}: {score:.2f}")
        
        # Add optimization suggestions if any
        suggestions = self.suggest_route_optimization("", decision)
        if suggestions:
            explanation.extend([
                f"",
                f"**Optimization Suggestions:**",
                f"{suggestions}"
            ])
        
        return "\n".join(explanation)
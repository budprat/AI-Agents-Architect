"""Proactive Discovery Engine for Master Architect v2.0

This module analyzes user inputs and planning context to proactively suggest
questions, features, and improvements before users ask.
"""

import logging
from typing import Dict, Any, List, Optional, Set, Tuple
from dataclasses import dataclass
from enum import Enum
import re

logger = logging.getLogger(__name__)


class SuggestionType(str, Enum):
    """Types of proactive suggestions."""
    CLARIFYING_QUESTION = "clarifying_question"
    FEATURE_RECOMMENDATION = "feature_recommendation"
    BEST_PRACTICE = "best_practice"
    WARNING = "warning"
    EXAMPLE = "example"
    ALTERNATIVE = "alternative"


@dataclass
class ProactiveSuggestion:
    """Represents a proactive suggestion."""
    type: SuggestionType
    content: str
    context: str
    priority: int = 1  # 1-5, higher is more important
    related_to: Optional[str] = None


class PatternMatcher:
    """Matches patterns in user input to trigger suggestions."""
    
    def __init__(self):
        self.patterns = {
            "content_creation": {
                "keywords": ["content", "write", "generate", "create", "post", "article"],
                "suggestions": [
                    "Would you like to specify content formats (blog, social, video scripts)?",
                    "Should I include SEO optimization capabilities?",
                    "Do you need multi-platform content adaptation?"
                ]
            },
            "data_analysis": {
                "keywords": ["analyze", "data", "metrics", "insights", "statistics"],
                "suggestions": [
                    "What data sources will the agent work with?",
                    "Should it generate visualizations?",
                    "Do you need real-time analysis capabilities?"
                ]
            },
            "customer_service": {
                "keywords": ["customer", "support", "help", "service", "assist"],
                "suggestions": [
                    "What's the expected volume of interactions?",
                    "Should it handle escalations?",
                    "Do you need multi-language support?"
                ]
            },
            "automation": {
                "keywords": ["automate", "workflow", "process", "schedule", "trigger"],
                "suggestions": [
                    "What specific tasks need automation?",
                    "Should it integrate with existing tools?",
                    "Do you need error handling and notifications?"
                ]
            },
            "ai_tools": {
                "keywords": ["AI", "GPT", "tools", "stack", "integration"],
                "suggestions": [
                    "Which AI tools should it integrate with?",
                    "Do you need API management capabilities?",
                    "Should it optimize for cost efficiency?"
                ]
            }
        }
    
    def find_matches(self, text: str) -> List[Tuple[str, List[str]]]:
        """Find matching patterns in text."""
        text_lower = text.lower()
        matches = []
        
        for category, config in self.patterns.items():
            if any(keyword in text_lower for keyword in config["keywords"]):
                matches.append((category, config["suggestions"]))
        
        return matches


class ContextAnalyzer:
    """Analyzes planning context to generate suggestions."""
    
    def __init__(self):
        self.feature_implications = {
            "multi_mode": [
                "Consider defining clear triggers for mode switches",
                "Each mode should have distinct behavior patterns",
                "Plan for context preservation between modes"
            ],
            "conversation_starters": [
                "Group starters by user expertise level",
                "Include both simple and advanced examples",
                "Consider industry-specific terminology"
            ],
            "cultural_integration": [
                "Define cultural values clearly",
                "Consider language and tone adaptations",
                "Plan for cultural sensitivity filters"
            ],
            "rich_personality": [
                "Define personality traits hierarchically",
                "Consider consistency across different contexts",
                "Plan for personality evolution over time"
            ]
        }
    
    def analyze_context(self, context: Any) -> List[ProactiveSuggestion]:
        """Analyze context and generate suggestions."""
        suggestions = []
        
        # Check detected features
        if hasattr(context, 'detected_features'):
            for feature in context.detected_features:
                if feature in self.feature_implications:
                    for implication in self.feature_implications[feature]:
                        suggestions.append(ProactiveSuggestion(
                            type=SuggestionType.BEST_PRACTICE,
                            content=implication,
                            context=f"Since you're using {feature}",
                            priority=3,
                            related_to=feature
                        ))
        
        # Check complexity level
        if hasattr(context, 'complexity_level') and context.complexity_level.value in ["advanced", "expert"]:
            suggestions.extend([
                ProactiveSuggestion(
                    type=SuggestionType.FEATURE_RECOMMENDATION,
                    content="Consider adding performance benchmarks for complex operations",
                    context="For advanced agents",
                    priority=2
                ),
                ProactiveSuggestion(
                    type=SuggestionType.BEST_PRACTICE,
                    content="Plan for graceful degradation when advanced features fail",
                    context="Reliability consideration",
                    priority=3
                )
            ])
        
        return suggestions


class ProactiveDiscovery:
    """
    Main engine for proactive discovery and suggestions during agent planning.
    Learns from interactions and provides contextual recommendations.
    """
    
    def __init__(self):
        self.pattern_matcher = PatternMatcher()
        self.context_analyzer = ContextAnalyzer()
        self.suggestion_history: Dict[str, List[ProactiveSuggestion]] = {}
        self.learning_data: Dict[str, Any] = {}
        
        # Common missing requirements
        self.common_gaps = {
            "error_handling": "How should the agent handle errors and edge cases?",
            "performance": "What are the performance requirements (response time, throughput)?",
            "scalability": "How many concurrent users/requests should it handle?",
            "security": "What security measures are needed (auth, data protection)?",
            "monitoring": "How will you monitor the agent's performance and usage?",
            "feedback": "How should the agent learn from user feedback?",
            "versioning": "How will you handle agent updates and versioning?"
        }
        
        # Phase-specific suggestions
        self.phase_suggestions = {
            "discovery": [
                "Let's explore the problem space more deeply",
                "What inspired this agent idea?",
                "Who are your competitors in this space?"
            ],
            "requirements": [
                "What are the must-have vs nice-to-have features?",
                "What constraints do we need to work within?",
                "How will success be measured?"
            ],
            "design": [
                "Should we consider alternative architectures?",
                "How modular should the design be?",
                "What's the expected evolution path?"
            ],
            "preview": [
                "Try testing edge cases",
                "Check the personality consistency",
                "Validate the response formats"
            ]
        }
    
    async def get_suggestions(self, context: Any) -> List[str]:
        """
        Get proactive suggestions based on current context.
        
        Args:
            context: Planning context
            
        Returns:
            List of suggestion strings
        """
        all_suggestions = []
        
        # Get pattern-based suggestions
        if hasattr(context, 'conversation_history') and context.conversation_history:
            last_input = context.conversation_history[-1].get("content", "")
            pattern_matches = self.pattern_matcher.find_matches(last_input)
            
            for category, suggestions in pattern_matches:
                all_suggestions.extend(suggestions[:2])  # Top 2 per category
        
        # Get context-based suggestions
        context_suggestions = self.context_analyzer.analyze_context(context)
        all_suggestions.extend([s.content for s in context_suggestions[:3]])
        
        # Get phase-specific suggestions
        if hasattr(context, 'current_phase'):
            phase = context.current_phase.value
            if phase in self.phase_suggestions:
                all_suggestions.append(self.phase_suggestions[phase][0])
        
        # Check for common gaps
        gap_suggestions = await self._check_requirement_gaps(context)
        all_suggestions.extend(gap_suggestions[:2])
        
        # Remove duplicates while preserving order
        seen = set()
        unique_suggestions = []
        for suggestion in all_suggestions:
            if suggestion not in seen:
                seen.add(suggestion)
                unique_suggestions.append(suggestion)
        
        return unique_suggestions[:5]  # Return top 5
    
    async def analyze_input(self, input_text: str, context: Any) -> Dict[str, Any]:
        """
        Analyze user input for deeper insights and hidden requirements.
        
        Args:
            input_text: User's input
            context: Planning context
            
        Returns:
            Analysis results with insights and suggestions
        """
        analysis = {
            "detected_intents": [],
            "implicit_requirements": [],
            "suggested_features": [],
            "potential_challenges": [],
            "related_patterns": []
        }
        
        # Detect intents
        intents = self._detect_intents(input_text)
        analysis["detected_intents"] = intents
        
        # Extract implicit requirements
        implicit = self._extract_implicit_requirements(input_text, context)
        analysis["implicit_requirements"] = implicit
        
        # Suggest related features
        features = self._suggest_related_features(input_text, intents)
        analysis["suggested_features"] = features
        
        # Identify potential challenges
        challenges = self._identify_challenges(input_text, context)
        analysis["potential_challenges"] = challenges
        
        # Find related patterns
        patterns = self._find_related_patterns(input_text)
        analysis["related_patterns"] = patterns
        
        return analysis
    
    def learn_from_interaction(self, 
                             session_id: str, 
                             interaction_type: str, 
                             data: Dict[str, Any]):
        """
        Learn from user interactions to improve future suggestions.
        
        Args:
            session_id: Session identifier
            interaction_type: Type of interaction
            data: Interaction data
        """
        if session_id not in self.learning_data:
            self.learning_data[session_id] = []
        
        self.learning_data[session_id].append({
            "type": interaction_type,
            "data": data,
            "timestamp": data.get("timestamp")
        })
        
        # Update pattern matching based on successful interactions
        if interaction_type == "suggestion_accepted":
            self._update_pattern_weights(data.get("suggestion"), 1.1)
        elif interaction_type == "suggestion_rejected":
            self._update_pattern_weights(data.get("suggestion"), 0.9)
    
    async def generate_examples(self, 
                              capability: str, 
                              context: Any) -> List[str]:
        """
        Generate relevant examples for a specific capability.
        
        Args:
            capability: The capability to generate examples for
            context: Planning context
            
        Returns:
            List of example strings
        """
        examples = {
            "content_generation": [
                "Generate 10 viral LinkedIn post ideas about remote work",
                "Write a technical blog post about microservices",
                "Create a Twitter thread explaining quantum computing simply"
            ],
            "data_analysis": [
                "Analyze sales trends for Q4 and identify anomalies",
                "Compare customer segments by lifetime value",
                "Generate insights from user behavior data"
            ],
            "customer_support": [
                "Help me troubleshoot my login issue",
                "What's your refund policy?",
                "I need to escalate a technical problem"
            ],
            "automation": [
                "Schedule daily reports at 9 AM",
                "Trigger alerts when metrics exceed thresholds",
                "Automate the customer onboarding workflow"
            ]
        }
        
        # Get base examples
        base_examples = examples.get(capability, [])
        
        # Customize based on context
        if hasattr(context, 'design_spec') and context.design_spec.domain:
            domain = context.design_spec.domain
            # Add domain-specific variations
            customized = [f"{ex} for {domain}" for ex in base_examples[:2]]
            base_examples = customized + base_examples[2:]
        
        return base_examples
    
    # Private helper methods
    
    async def _check_requirement_gaps(self, context: Any) -> List[str]:
        """Check for common requirement gaps."""
        gaps = []
        
        # Check what's been discussed
        discussed_topics = set()
        if hasattr(context, 'conversation_history'):
            for msg in context.conversation_history:
                content = msg.get("content", "").lower()
                for topic in self.common_gaps:
                    if topic in content:
                        discussed_topics.add(topic)
        
        # Find gaps
        for topic, question in self.common_gaps.items():
            if topic not in discussed_topics:
                gaps.append(question)
        
        return gaps
    
    def _detect_intents(self, text: str) -> List[str]:
        """Detect user intents from text."""
        intents = []
        
        intent_patterns = {
            "create": r"\b(create|build|make|develop|design)\b",
            "improve": r"\b(improve|enhance|optimize|upgrade|refine)\b",
            "automate": r"\b(automate|streamline|simplify|speed up)\b",
            "analyze": r"\b(analyze|understand|investigate|explore|examine)\b",
            "integrate": r"\b(integrate|connect|combine|merge|unify)\b"
        }
        
        text_lower = text.lower()
        for intent, pattern in intent_patterns.items():
            if re.search(pattern, text_lower):
                intents.append(intent)
        
        return intents
    
    def _extract_implicit_requirements(self, text: str, context: Any) -> List[str]:
        """Extract requirements that aren't explicitly stated."""
        implicit = []
        
        # Industry-specific implications
        industry_keywords = {
            "financial": ["compliance", "audit trail", "encryption"],
            "healthcare": ["HIPAA compliance", "data privacy", "audit logs"],
            "education": ["accessibility", "multi-language", "progress tracking"],
            "e-commerce": ["payment security", "inventory sync", "order tracking"]
        }
        
        text_lower = text.lower()
        for industry, requirements in industry_keywords.items():
            if industry in text_lower:
                implicit.extend([f"May need {req}" for req in requirements])
        
        # Scale implications
        if any(word in text_lower for word in ["enterprise", "large", "scale"]):
            implicit.extend([
                "High availability requirements",
                "Load balancing capabilities",
                "Monitoring and alerting"
            ])
        
        return implicit[:5]  # Top 5
    
    def _suggest_related_features(self, text: str, intents: List[str]) -> List[str]:
        """Suggest features related to detected intents."""
        features = []
        
        feature_map = {
            "create": ["Templates system", "Version control", "Collaboration features"],
            "improve": ["A/B testing", "Performance metrics", "Feedback loops"],
            "automate": ["Scheduling system", "Trigger management", "Error recovery"],
            "analyze": ["Visualization tools", "Export capabilities", "Comparison features"],
            "integrate": ["API management", "Webhook support", "Data mapping"]
        }
        
        for intent in intents:
            if intent in feature_map:
                features.extend(feature_map[intent])
        
        return list(set(features))[:5]
    
    def _identify_challenges(self, text: str, context: Any) -> List[str]:
        """Identify potential challenges based on requirements."""
        challenges = []
        
        # Complexity challenges
        if hasattr(context, 'complexity_level'):
            if context.complexity_level.value in ["advanced", "expert"]:
                challenges.extend([
                    "Maintaining consistency across complex features",
                    "Performance optimization for advanced operations",
                    "User onboarding for sophisticated features"
                ])
        
        # Feature-specific challenges
        if hasattr(context, 'detected_features'):
            if "multi_mode" in context.detected_features:
                challenges.append("Mode switching context preservation")
            if "cultural_integration" in context.detected_features:
                challenges.append("Cultural sensitivity validation")
        
        return challenges[:3]
    
    def _find_related_patterns(self, text: str) -> List[str]:
        """Find patterns related to the user's request."""
        patterns = []
        
        # Common agent patterns
        pattern_keywords = {
            "Chain of Thought": ["reasoning", "step-by-step", "explain"],
            "RAG (Retrieval Augmented Generation)": ["knowledge", "search", "retrieve"],
            "Multi-Agent": ["coordinate", "multiple", "collaborate"],
            "Tool Use": ["integrate", "external", "api", "tools"],
            "Streaming": ["real-time", "live", "continuous"]
        }
        
        text_lower = text.lower()
        for pattern, keywords in pattern_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                patterns.append(pattern)
        
        return patterns
    
    def _update_pattern_weights(self, suggestion: str, factor: float):
        """Update pattern weights based on user feedback."""
        # This would update the pattern matching weights
        # For now, just log it
        logger.info(f"Pattern weight update: {suggestion} * {factor}")
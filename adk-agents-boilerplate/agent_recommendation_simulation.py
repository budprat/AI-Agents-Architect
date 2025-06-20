#!/usr/bin/env python3
"""
Agent Recommendation Simulation for Master Architect V2.0
Enhanced decision-making support with prompt-to-agent mapping and dispatcher logic
"""

import asyncio
import json
import re
import time
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any, Set
from dataclasses import dataclass
from enum import Enum
import logging
from pathlib import Path

# Enhanced prompt analysis and keyword matching patterns
logger = logging.getLogger(__name__)


class RecommendationTrigger(Enum):
    """When to trigger agent recommendations"""
    CONVERSATION_COMPLETE = "conversation_complete"
    SINGLE_PROMPT_REQUEST = "single_prompt_request"
    USER_EXPLICIT_REQUEST = "user_explicit_request"
    CONFIDENCE_THRESHOLD = "confidence_threshold"


class AnalysisConfidence(Enum):
    """Confidence levels for prompt analysis"""
    HIGH = "high"          # 0.8+ confidence
    MEDIUM = "medium"      # 0.5-0.8 confidence
    LOW = "low"           # 0.3-0.5 confidence
    INSUFFICIENT = "insufficient"  # <0.3 confidence


@dataclass
class KeywordRule:
    """Enhanced keyword matching rule with context"""
    keywords: List[str]
    agent_name: str
    weight: float
    context_required: Optional[List[str]] = None
    negative_keywords: Optional[List[str]] = None
    intent_category: Optional[str] = None
    confidence_boost: float = 0.0


@dataclass
class PromptAnalysisResult:
    """Result of analyzing a user prompt"""
    original_prompt: str
    intent_classification: Dict[str, float]
    keyword_matches: List[Dict[str, Any]]
    contextual_signals: Dict[str, Any]
    complexity_score: float
    confidence_level: AnalysisConfidence
    recommended_agents: List[Dict[str, Any]]
    analysis_metadata: Dict[str, Any]


@dataclass
class SimulationScenario:
    """Simulation scenario for testing recommendations"""
    name: str
    prompt: str
    expected_agents: List[str]
    context: Dict[str, Any]
    difficulty_level: str  # "easy", "medium", "hard", "expert"
    evaluation_criteria: List[str]


class MasterAgentPromptAnalyzer:
    """
    Advanced prompt analyzer with keyword matching and contextual reasoning
    Based on the patterns provided by the user for sophisticated agent selection
    """
    
    def __init__(self):
        # Initialize keyword rules based on 24 Universal Agents
        self.keyword_rules = self._initialize_keyword_rules()
        self.intent_patterns = self._initialize_intent_patterns()
        self.contextual_signals = self._initialize_contextual_signals()
        
        # Enhanced analysis cache for performance
        self._analysis_cache = {}
        self._performance_metrics = {
            "total_analyses": 0,
            "cache_hits": 0,
            "average_confidence": 0.0,
            "recommendation_accuracy": 0.0
        }
    
    def _initialize_keyword_rules(self) -> List[KeywordRule]:
        """Initialize comprehensive keyword rules for agent mapping"""
        return [
            # Goal Planning & Strategy
            KeywordRule(
                keywords=["plan", "strategy", "roadmap", "goal", "milestone", "timeline", "objectives"],
                agent_name="Goal Planner Agent",
                weight=0.9,
                context_required=["planning", "strategy", "timeline"],
                intent_category="planning",
                confidence_boost=0.2
            ),
            
            # Reasoning & Analysis
            KeywordRule(
                keywords=["analyze", "reasoning", "logic", "think", "conclude", "hypothesis", "evaluate"],
                agent_name="Reasoning Engine Agent", 
                weight=0.85,
                context_required=["analysis", "logic", "reasoning"],
                negative_keywords=["simple", "quick"],
                intent_category="analysis",
                confidence_boost=0.15
            ),
            
            # Memory & Knowledge Management
            KeywordRule(
                keywords=["remember", "store", "recall", "knowledge", "information", "database", "retrieve"],
                agent_name="Memory & Recall Agent",
                weight=0.8,
                context_required=["data", "information", "knowledge"],
                intent_category="memory",
                confidence_boost=0.1
            ),
            
            # Critical Evaluation & Quality
            KeywordRule(
                keywords=["evaluate", "assess", "quality", "review", "validate", "critique", "audit"],
                agent_name="Critical Evaluation Agent",
                weight=0.85,
                context_required=["quality", "evaluation", "assessment"],
                intent_category="evaluation",
                confidence_boost=0.15
            ),
            
            # Learning & Adaptation
            KeywordRule(
                keywords=["learn", "adapt", "improve", "feedback", "adjust", "evolve", "optimize"],
                agent_name="Adaptive Learning Agent",
                weight=0.8,
                context_required=["learning", "adaptation", "improvement"],
                intent_category="learning",
                confidence_boost=0.1
            ),
            
            # Debugging & Problem Solving
            KeywordRule(
                keywords=["debug", "diagnose", "error", "problem", "issue", "troubleshoot", "fix"],
                agent_name="Debugging & Diagnostics Agent",
                weight=0.9,
                context_required=["problem", "error", "debugging"],
                intent_category="debugging",
                confidence_boost=0.2
            ),
            
            # Simplification & Communication
            KeywordRule(
                keywords=["simplify", "explain", "clarify", "understand", "clear", "abstract"],
                agent_name="Abstraction & Simplification Agent",
                weight=0.75,
                context_required=["explanation", "simplification", "clarity"],
                intent_category="communication",
                confidence_boost=0.1
            ),
            
            # Task Execution & Automation
            KeywordRule(
                keywords=["execute", "run", "perform", "implement", "do", "action", "automate"],
                agent_name="Task Executor Agent",
                weight=0.8,
                context_required=["execution", "implementation", "action"],
                intent_category="execution",
                confidence_boost=0.1
            ),
            
            # Monitoring & Observability
            KeywordRule(
                keywords=["monitor", "observe", "track", "watch", "measure", "alert", "dashboard"],
                agent_name="Observability & Monitoring Agent",
                weight=0.85,
                context_required=["monitoring", "tracking", "observability"],
                intent_category="monitoring",
                confidence_boost=0.15
            ),
            
            # Security & Compliance
            KeywordRule(
                keywords=["secure", "security", "compliance", "policy", "audit", "permission", "access"],
                agent_name="Security & Compliance Agent",
                weight=0.9,
                context_required=["security", "compliance", "policy"],
                intent_category="security",
                confidence_boost=0.2
            ),
            
            # Interaction & Communication
            KeywordRule(
                keywords=["interact", "interface", "communicate", "chat", "respond", "dialogue"],
                agent_name="Interaction Manager Agent",
                weight=0.75,
                context_required=["communication", "interaction", "interface"],
                intent_category="interaction",
                confidence_boost=0.1
            ),
            
            # Reporting & Documentation
            KeywordRule(
                keywords=["report", "document", "summary", "generate", "export", "publish"],
                agent_name="Report Generation Agent",
                weight=0.8,
                context_required=["reporting", "documentation", "export"],
                intent_category="reporting",
                confidence_boost=0.1
            ),
            
            # Workflow Management
            KeywordRule(
                keywords=["workflow", "orchestrate", "coordinate", "manage", "sequence", "pipeline"],
                agent_name="Workflow Orchestration Agent",
                weight=0.85,
                context_required=["workflow", "orchestration", "coordination"],
                intent_category="workflow",
                confidence_boost=0.15
            ),
            
            # Data Operations
            KeywordRule(
                keywords=["data", "retrieve", "collect", "gather", "fetch", "query", "database"],
                agent_name="Data Retrieval Specialist Agent",
                weight=0.8,
                context_required=["data", "retrieval", "database"],
                intent_category="data",
                confidence_boost=0.1
            ),
            
            # Decision Support
            KeywordRule(
                keywords=["decision", "recommend", "suggest", "advice", "choice", "option"],
                agent_name="Decision Support Agent",
                weight=0.85,
                context_required=["decision", "recommendation", "choice"],
                intent_category="decision",
                confidence_boost=0.15
            ),
            
            # Quality Assurance
            KeywordRule(
                keywords=["quality", "test", "validate", "verify", "check", "ensure"],
                agent_name="Quality Assurance Agent",
                weight=0.8,
                context_required=["quality", "testing", "validation"],
                intent_category="quality",
                confidence_boost=0.1
            ),
            
            # User Experience
            KeywordRule(
                keywords=["user", "profile", "personalize", "customize", "preference", "experience"],
                agent_name="User Profiling & Personalization Agent",
                weight=0.75,
                context_required=["user", "personalization", "experience"],
                intent_category="user_experience",
                confidence_boost=0.1
            ),
            
            # Scheduling & Time Management
            KeywordRule(
                keywords=["schedule", "time", "habit", "routine", "calendar", "appointment"],
                agent_name="Scheduler & Habit Formation Agent",
                weight=0.8,
                context_required=["scheduling", "time", "calendar"],
                intent_category="scheduling",
                confidence_boost=0.1
            ),
            
            # Safety & Ethics
            KeywordRule(
                keywords=["safety", "ethical", "responsible", "guideline", "principle", "alignment"],
                agent_name="AI Safety Enforcer Agent",
                weight=0.9,
                context_required=["safety", "ethics", "responsibility"],
                intent_category="safety",
                confidence_boost=0.2
            ),
            
            # Creativity & Innovation
            KeywordRule(
                keywords=["creative", "idea", "brainstorm", "innovative", "concept", "design"],
                agent_name="Ideation & Creative Thinking Agent",
                weight=0.8,
                context_required=["creativity", "innovation", "brainstorming"],
                intent_category="creativity",
                confidence_boost=0.1
            ),
            
            # Performance Optimization
            KeywordRule(
                keywords=["optimize", "performance", "efficiency", "speed", "improve", "enhance"],
                agent_name="Performance Optimization Agent",
                weight=0.85,
                context_required=["optimization", "performance", "efficiency"],
                intent_category="optimization",
                confidence_boost=0.15
            ),
            
            # Real-time Processing
            KeywordRule(
                keywords=["realtime", "real-time", "instant", "immediate", "live", "streaming"],
                agent_name="Real-Time Responsiveness Agent",
                weight=0.8,
                context_required=["realtime", "streaming", "immediate"],
                intent_category="realtime",
                confidence_boost=0.1
            ),
            
            # Feedback & Continuous Improvement
            KeywordRule(
                keywords=["feedback", "loop", "cycle", "iterate", "continuous", "improvement"],
                agent_name="Feedback Loop Manager Agent",
                weight=0.75,
                context_required=["feedback", "improvement", "iteration"],
                intent_category="feedback",
                confidence_boost=0.1
            ),
            
            # Multi-Agent Coordination
            KeywordRule(
                keywords=["collaborate", "team", "multiple", "coordinate", "distribute", "route"],
                agent_name="Multi-Agent Collaboration Router",
                weight=0.85,
                context_required=["collaboration", "coordination", "multiple"],
                intent_category="collaboration",
                confidence_boost=0.15
            )
        ]
    
    def _initialize_intent_patterns(self) -> Dict[str, List[str]]:
        """Initialize intent classification patterns"""
        return {
            "planning": [
                r"\b(?:plan|strategy|roadmap|goal|objective|timeline)\b",
                r"\b(?:want to|need to|going to)\b.*\b(?:plan|organize|structure)\b",
                r"\b(?:how to|step by step|systematic approach)\b"
            ],
            "analysis": [
                r"\b(?:analyze|evaluate|assess|examine|study)\b",
                r"\b(?:what.*(?:means?|indicates?)|why.*(?:happen|occur))\b",
                r"\b(?:compare|contrast|difference|similarity)\b"
            ],
            "execution": [
                r"\b(?:do|execute|run|perform|implement|carry out)\b",
                r"\b(?:make it|create|build|generate|produce)\b",
                r"\b(?:automate|streamline|optimize)\b"
            ],
            "information": [
                r"\b(?:what is|tell me|explain|describe)\b",
                r"\b(?:information|data|details|facts)\b",
                r"\b(?:know|understand|learn|find out)\b"
            ],
            "problem_solving": [
                r"\b(?:problem|issue|error|bug|fix|solve)\b",
                r"\b(?:not working|broken|failed|wrong)\b",
                r"\b(?:troubleshoot|debug|diagnose)\b"
            ],
            "decision": [
                r"\b(?:should|choice|option|decide|recommend)\b",
                r"\b(?:which|what.*best|better|prefer)\b",
                r"\b(?:advice|suggestion|guidance)\b"
            ]
        }
    
    def _initialize_contextual_signals(self) -> Dict[str, List[str]]:
        """Initialize contextual signal patterns"""
        return {
            "urgency": ["urgent", "immediately", "asap", "quick", "fast", "now"],
            "complexity": ["complex", "complicated", "sophisticated", "advanced", "comprehensive"],
            "scale": ["large", "big", "massive", "enterprise", "small", "simple", "basic"],
            "domain": ["business", "technical", "scientific", "creative", "academic", "personal"],
            "collaboration": ["team", "group", "multiple", "together", "collaborative"],
            "automation": ["automatic", "automated", "auto", "hands-off", "self-service"]
        }
    
    async def analyze_prompt(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> PromptAnalysisResult:
        """
        Analyze a user prompt to determine agent recommendations
        
        Args:
            prompt: User input prompt
            context: Optional context from conversation or system state
            
        Returns:
            Comprehensive analysis result with agent recommendations
        """
        logger.info(f"Analyzing prompt: {prompt[:100]}...")
        
        # Check cache first
        cache_key = f"{hash(prompt)}_{hash(str(context))}"
        if cache_key in self._analysis_cache:
            self._performance_metrics["cache_hits"] += 1
            return self._analysis_cache[cache_key]
        
        self._performance_metrics["total_analyses"] += 1
        
        # Step 1: Basic text preprocessing
        normalized_prompt = self._normalize_prompt(prompt)
        
        # Step 2: Intent classification
        intent_scores = await self._classify_intent(normalized_prompt)
        
        # Step 3: Keyword matching with contextual reasoning
        keyword_matches = await self._match_keywords_with_context(normalized_prompt, context)
        
        # Step 4: Extract contextual signals
        contextual_signals = await self._extract_contextual_signals(normalized_prompt, context)
        
        # Step 5: Calculate complexity score
        complexity_score = await self._calculate_complexity_score(
            normalized_prompt, intent_scores, contextual_signals
        )
        
        # Step 6: Determine confidence level
        confidence_level = await self._determine_confidence_level(
            intent_scores, keyword_matches, contextual_signals
        )
        
        # Step 7: Generate agent recommendations
        recommended_agents = await self._generate_agent_recommendations(
            keyword_matches, intent_scores, contextual_signals, complexity_score
        )
        
        # Step 8: Create analysis metadata
        analysis_metadata = {
            "analysis_timestamp": datetime.now().isoformat(),
            "processing_time_ms": 0,  # Would be calculated in real implementation
            "confidence_factors": self._explain_confidence_factors(
                intent_scores, keyword_matches, contextual_signals
            ),
            "alternative_interpretations": await self._identify_alternative_interpretations(
                normalized_prompt, intent_scores
            )
        }
        
        # Create result
        result = PromptAnalysisResult(
            original_prompt=prompt,
            intent_classification=intent_scores,
            keyword_matches=keyword_matches,
            contextual_signals=contextual_signals,
            complexity_score=complexity_score,
            confidence_level=confidence_level,
            recommended_agents=recommended_agents,
            analysis_metadata=analysis_metadata
        )
        
        # Cache result
        self._analysis_cache[cache_key] = result
        
        # Update performance metrics
        confidences = [agent["confidence"] for agent in recommended_agents]
        if confidences:
            avg_confidence = sum(confidences) / len(confidences)
            self._performance_metrics["average_confidence"] = (
                (self._performance_metrics["average_confidence"] * 
                 (self._performance_metrics["total_analyses"] - 1) + avg_confidence) /
                self._performance_metrics["total_analyses"]
            )
        
        return result
    
    def _normalize_prompt(self, prompt: str) -> str:
        """Normalize prompt for analysis"""
        # Convert to lowercase
        normalized = prompt.lower()
        
        # Remove extra whitespace
        normalized = re.sub(r'\s+', ' ', normalized.strip())
        
        # Handle common contractions
        contractions = {
            "don't": "do not",
            "can't": "cannot", 
            "won't": "will not",
            "i'm": "i am",
            "you're": "you are",
            "we're": "we are",
            "they're": "they are"
        }
        for contraction, expansion in contractions.items():
            normalized = normalized.replace(contraction, expansion)
        
        return normalized
    
    async def _classify_intent(self, prompt: str) -> Dict[str, float]:
        """Classify user intent using pattern matching"""
        intent_scores = {}
        
        for intent, patterns in self.intent_patterns.items():
            score = 0.0
            matches = 0
            
            for pattern in patterns:
                if re.search(pattern, prompt, re.IGNORECASE):
                    matches += 1
                    # Weight patterns by specificity
                    pattern_weight = 1.0 / (len(patterns) * 0.5 + 0.5)
                    score += pattern_weight
            
            # Normalize score
            if matches > 0:
                intent_scores[intent] = min(score, 1.0)
        
        # Ensure scores sum to reasonable total
        total_score = sum(intent_scores.values())
        if total_score > 1.0:
            intent_scores = {k: v/total_score for k, v in intent_scores.items()}
        
        return intent_scores
    
    async def _match_keywords_with_context(self, prompt: str, context: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Enhanced keyword matching with contextual reasoning"""
        matches = []
        
        for rule in self.keyword_rules:
            match_score = 0.0
            matched_keywords = []
            
            # Primary keyword matching
            for keyword in rule.keywords:
                if keyword in prompt:
                    match_score += rule.weight / len(rule.keywords)
                    matched_keywords.append(keyword)
            
            # Context requirement checking
            if rule.context_required and match_score > 0:
                context_score = 0.0
                if context:
                    context_text = " ".join(str(v) for v in context.values()).lower()
                    for ctx_keyword in rule.context_required:
                        if ctx_keyword in prompt or ctx_keyword in context_text:
                            context_score += 1.0 / len(rule.context_required)
                
                # Apply context boost/penalty
                if context_score > 0.5:
                    match_score += rule.confidence_boost
                else:
                    match_score *= 0.7  # Penalty for missing context
            
            # Negative keyword penalty
            if rule.negative_keywords:
                for neg_keyword in rule.negative_keywords:
                    if neg_keyword in prompt:
                        match_score *= 0.5  # Significant penalty
            
            # Only include matches above threshold
            if match_score > 0.1:
                matches.append({
                    "agent_name": rule.agent_name,
                    "match_score": match_score,
                    "matched_keywords": matched_keywords,
                    "intent_category": rule.intent_category,
                    "rule_confidence": rule.confidence_boost
                })
        
        # Sort by match score
        matches.sort(key=lambda x: x["match_score"], reverse=True)
        
        return matches
    
    async def _extract_contextual_signals(self, prompt: str, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract contextual signals from prompt and context"""
        signals = {}
        
        # Extract signal categories
        for signal_type, keywords in self.contextual_signals.items():
            signal_strength = 0.0
            detected_signals = []
            
            for keyword in keywords:
                if keyword in prompt:
                    signal_strength += 1.0 / len(keywords)
                    detected_signals.append(keyword)
            
            if signal_strength > 0:
                signals[signal_type] = {
                    "strength": signal_strength,
                    "detected": detected_signals
                }
        
        # Add context-derived signals
        if context:
            signals["context_derived"] = {
                "has_conversation_history": len(context.get("conversation_history", [])) > 0,
                "user_expertise_level": context.get("user_expertise", "medium"),
                "session_duration": context.get("session_duration", 0),
                "previous_agent_usage": context.get("previous_agents", [])
            }
        
        # Analyze prompt structure
        signals["prompt_structure"] = {
            "length": len(prompt.split()),
            "has_questions": "?" in prompt,
            "has_imperatives": any(word in prompt.lower() for word in ["do", "make", "create", "build"]),
            "specificity_score": self._calculate_specificity_score(prompt)
        }
        
        return signals
    
    def _calculate_specificity_score(self, prompt: str) -> float:
        """Calculate how specific/detailed the prompt is"""
        specificity_indicators = [
            "specific", "exactly", "precisely", "detailed", "step by step",
            "comprehensive", "thorough", "complete", "full", "entire"
        ]
        
        score = 0.0
        words = prompt.lower().split()
        
        # Technical terms boost specificity
        technical_terms = len([w for w in words if len(w) > 8])
        score += min(technical_terms * 0.1, 0.3)
        
        # Specific indicators
        for indicator in specificity_indicators:
            if indicator in prompt.lower():
                score += 0.2
        
        # Numbers and quantities
        if re.search(r'\d+', prompt):
            score += 0.1
        
        # Length factor
        if len(words) > 20:
            score += 0.1
        elif len(words) > 50:
            score += 0.2
        
        return min(score, 1.0)
    
    async def _calculate_complexity_score(self, prompt: str, intent_scores: Dict[str, float], 
                                        contextual_signals: Dict[str, Any]) -> float:
        """Calculate complexity score of the request"""
        complexity = 0.0
        
        # Multiple intents increase complexity
        num_intents = len([score for score in intent_scores.values() if score > 0.2])
        complexity += min(num_intents * 0.2, 0.6)
        
        # Contextual complexity signals
        if "complexity" in contextual_signals:
            complexity += contextual_signals["complexity"]["strength"] * 0.3
        
        # Scale indicators
        if "scale" in contextual_signals:
            scale_signals = contextual_signals["scale"]["detected"]
            if any(word in scale_signals for word in ["large", "massive", "enterprise"]):
                complexity += 0.2
        
        # Technical depth
        technical_terms = ["algorithm", "implementation", "architecture", "optimization", 
                          "integration", "configuration", "deployment"]
        tech_count = sum(1 for term in technical_terms if term in prompt.lower())
        complexity += min(tech_count * 0.1, 0.3)
        
        # Multi-step processes
        step_indicators = ["first", "then", "next", "finally", "step", "phase"]
        step_count = sum(1 for indicator in step_indicators if indicator in prompt.lower())
        complexity += min(step_count * 0.05, 0.2)
        
        return min(complexity, 1.0)
    
    async def _determine_confidence_level(self, intent_scores: Dict[str, float], 
                                        keyword_matches: List[Dict[str, Any]],
                                        contextual_signals: Dict[str, Any]) -> AnalysisConfidence:
        """Determine confidence level of the analysis"""
        confidence_score = 0.0
        
        # Intent clarity
        max_intent = max(intent_scores.values()) if intent_scores else 0.0
        confidence_score += max_intent * 0.4
        
        # Keyword match quality
        if keyword_matches:
            top_match_score = keyword_matches[0]["match_score"]
            confidence_score += top_match_score * 0.4
        
        # Contextual clarity
        prompt_structure = contextual_signals.get("prompt_structure", {})
        specificity = prompt_structure.get("specificity_score", 0.0)
        confidence_score += specificity * 0.2
        
        # Determine confidence level
        if confidence_score >= 0.8:
            return AnalysisConfidence.HIGH
        elif confidence_score >= 0.5:
            return AnalysisConfidence.MEDIUM
        elif confidence_score >= 0.3:
            return AnalysisConfidence.LOW
        else:
            return AnalysisConfidence.INSUFFICIENT
    
    async def _generate_agent_recommendations(self, keyword_matches: List[Dict[str, Any]],
                                            intent_scores: Dict[str, float],
                                            contextual_signals: Dict[str, Any],
                                            complexity_score: float) -> List[Dict[str, Any]]:
        """Generate ranked agent recommendations"""
        recommendations = []
        agent_scores = {}
        
        # Score agents based on keyword matches
        for match in keyword_matches:
            agent_name = match["agent_name"]
            if agent_name not in agent_scores:
                agent_scores[agent_name] = {
                    "base_score": 0.0,
                    "intent_boost": 0.0,
                    "context_boost": 0.0,
                    "reasons": []
                }
            
            agent_scores[agent_name]["base_score"] += match["match_score"]
            agent_scores[agent_name]["reasons"].extend(match["matched_keywords"])
        
        # Apply intent-based boosts
        for agent_name in agent_scores:
            for intent, score in intent_scores.items():
                if self._agent_handles_intent(agent_name, intent):
                    agent_scores[agent_name]["intent_boost"] += score * 0.3
        
        # Apply contextual boosts
        for agent_name in agent_scores:
            context_boost = await self._calculate_context_boost(
                agent_name, contextual_signals, complexity_score
            )
            agent_scores[agent_name]["context_boost"] = context_boost
        
        # Generate final recommendations
        for agent_name, scores in agent_scores.items():
            total_score = (
                scores["base_score"] + 
                scores["intent_boost"] + 
                scores["context_boost"]
            )
            
            if total_score > 0.2:  # Minimum threshold
                recommendations.append({
                    "agent_name": agent_name,
                    "confidence": min(total_score, 1.0),
                    "reasoning": {
                        "keyword_matches": scores["reasons"][:3],  # Top 3 reasons
                        "intent_alignment": scores["intent_boost"],
                        "contextual_fit": scores["context_boost"],
                        "total_score": total_score
                    },
                    "suitability_explanation": await self._generate_suitability_explanation(
                        agent_name, scores, contextual_signals
                    )
                })
        
        # Sort by confidence and return top recommendations
        recommendations.sort(key=lambda x: x["confidence"], reverse=True)
        return recommendations[:5]  # Top 5 recommendations
    
    def _agent_handles_intent(self, agent_name: str, intent: str) -> bool:
        """Check if an agent is suitable for a specific intent"""
        intent_agent_mapping = {
            "planning": ["Goal Planner Agent", "Workflow Orchestration Agent"],
            "analysis": ["Reasoning Engine Agent", "Critical Evaluation Agent", "Data Retrieval Specialist Agent"],
            "execution": ["Task Executor Agent", "Workflow Orchestration Agent"],
            "information": ["Memory & Recall Agent", "Data Retrieval Specialist Agent"],
            "problem_solving": ["Debugging & Diagnostics Agent", "Decision Support Agent"],
            "decision": ["Decision Support Agent", "Critical Evaluation Agent"]
        }
        
        return agent_name in intent_agent_mapping.get(intent, [])
    
    async def _calculate_context_boost(self, agent_name: str, 
                                     contextual_signals: Dict[str, Any],
                                     complexity_score: float) -> float:
        """Calculate contextual boost for specific agent"""
        boost = 0.0
        
        # Complexity-based boosts
        if complexity_score > 0.7:
            complex_agents = [
                "Reasoning Engine Agent", "Workflow Orchestration Agent", 
                "Multi-Agent Collaboration Router"
            ]
            if agent_name in complex_agents:
                boost += 0.2
        
        # Urgency-based adjustments
        if "urgency" in contextual_signals:
            urgent_agents = [
                "Task Executor Agent", "Real-Time Responsiveness Agent",
                "Decision Support Agent"
            ]
            if agent_name in urgent_agents:
                boost += 0.1
        
        # Collaboration signals
        if "collaboration" in contextual_signals:
            if "Multi-Agent Collaboration Router" in agent_name:
                boost += 0.2
            elif "Interaction Manager Agent" in agent_name:
                boost += 0.1
        
        return boost
    
    async def _generate_suitability_explanation(self, agent_name: str,
                                              scores: Dict[str, Any],
                                              contextual_signals: Dict[str, Any]) -> str:
        """Generate human-readable explanation of why agent is suitable"""
        explanations = []
        
        # Base capability explanation
        agent_capabilities = {
            "Goal Planner Agent": "strategic planning and goal setting",
            "Reasoning Engine Agent": "logical analysis and complex reasoning",
            "Memory & Recall Agent": "information storage and retrieval",
            "Critical Evaluation Agent": "quality assessment and validation",
            "Task Executor Agent": "efficient task execution and automation",
            "Debugging & Diagnostics Agent": "problem diagnosis and resolution",
            "Decision Support Agent": "recommendation generation and decision assistance"
        }
        
        base_capability = agent_capabilities.get(agent_name, "specialized task handling")
        explanations.append(f"Excels at {base_capability}")
        
        # Context-specific explanations
        if scores["intent_boost"] > 0.2:
            explanations.append("Strong alignment with your stated intentions")
        
        if scores["context_boost"] > 0.1:
            explanations.append("Well-suited for the complexity and context of your request")
        
        # Keyword match explanation
        if scores["reasons"]:
            key_matches = scores["reasons"][:2]
            explanations.append(f"Directly matches your keywords: {', '.join(key_matches)}")
        
        return ". ".join(explanations)
    
    def _explain_confidence_factors(self, intent_scores: Dict[str, float],
                                  keyword_matches: List[Dict[str, Any]],
                                  contextual_signals: Dict[str, Any]) -> List[str]:
        """Explain factors contributing to confidence level"""
        factors = []
        
        if intent_scores:
            max_intent = max(intent_scores, key=intent_scores.get)
            factors.append(f"Clear {max_intent} intent detected")
        
        if keyword_matches:
            top_match = keyword_matches[0]
            factors.append(f"Strong keyword match for {top_match['agent_name']}")
        
        prompt_structure = contextual_signals.get("prompt_structure", {})
        if prompt_structure.get("specificity_score", 0) > 0.5:
            factors.append("High specificity in request")
        
        return factors
    
    async def _identify_alternative_interpretations(self, prompt: str, 
                                                  intent_scores: Dict[str, float]) -> List[str]:
        """Identify alternative ways to interpret the prompt"""
        alternatives = []
        
        # If multiple intents are close in score
        sorted_intents = sorted(intent_scores.items(), key=lambda x: x[1], reverse=True)
        
        if len(sorted_intents) >= 2:
            first, second = sorted_intents[0], sorted_intents[1]
            if first[1] - second[1] < 0.3:  # Close scores
                alternatives.append(f"Could be interpreted as {second[0]} instead of {first[0]}")
        
        # Common ambiguities
        ambiguous_phrases = {
            "analyze": ["Could mean data analysis or logical reasoning"],
            "optimize": ["Could refer to performance or process optimization"],
            "manage": ["Could involve workflow management or resource management"]
        }
        
        for phrase, interpretations in ambiguous_phrases.items():
            if phrase in prompt.lower():
                alternatives.extend(interpretations)
        
        return alternatives


class AgentDispatcher:
    """
    Enhanced agent dispatcher with intelligent routing and load balancing
    Based on the dispatcher patterns provided by the user
    """
    
    def __init__(self):
        self.prompt_analyzer = MasterAgentPromptAnalyzer()
        self.agent_pool = self._initialize_agent_pool()
        self.routing_rules = self._initialize_routing_rules()
        self.load_balancer = AgentLoadBalancer()
        
        # Performance tracking
        self.dispatch_metrics = {
            "total_dispatches": 0,
            "successful_routes": 0,
            "fallback_routes": 0,
            "average_response_time": 0.0
        }
    
    def _initialize_agent_pool(self) -> Dict[str, Dict[str, Any]]:
        """Initialize available agent pool with capabilities"""
        return {
            "Goal Planner Agent": {
                "status": "available",
                "load": 0,
                "capabilities": ["planning", "strategy", "goal_setting"],
                "performance_score": 0.95,
                "last_used": None
            },
            "Reasoning Engine Agent": {
                "status": "available", 
                "load": 0,
                "capabilities": ["analysis", "reasoning", "logic"],
                "performance_score": 0.92,
                "last_used": None
            },
            "Memory & Recall Agent": {
                "status": "available",
                "load": 0,
                "capabilities": ["storage", "retrieval", "knowledge"],
                "performance_score": 0.88,
                "last_used": None
            },
            "Task Executor Agent": {
                "status": "available",
                "load": 0,
                "capabilities": ["execution", "automation", "implementation"],
                "performance_score": 0.90,
                "last_used": None
            },
            "Decision Support Agent": {
                "status": "available",
                "load": 0,
                "capabilities": ["decision", "recommendation", "advice"],
                "performance_score": 0.87,
                "last_used": None
            }
            # Additional agents would be defined here...
        }
    
    def _initialize_routing_rules(self) -> List[Dict[str, Any]]:
        """Initialize intelligent routing rules"""
        return [
            {
                "name": "high_confidence_direct_route",
                "condition": lambda analysis: analysis.confidence_level == AnalysisConfidence.HIGH,
                "action": "route_to_top_recommendation",
                "priority": 1
            },
            {
                "name": "multi_agent_complex_task",
                "condition": lambda analysis: analysis.complexity_score > 0.7,
                "action": "route_to_coordination_agent",
                "priority": 2
            },
            {
                "name": "urgent_task_prioritization",
                "condition": lambda analysis: "urgency" in analysis.contextual_signals,
                "action": "prioritize_and_route",
                "priority": 3
            },
            {
                "name": "load_balanced_routing",
                "condition": lambda analysis: True,  # Always applies
                "action": "load_balanced_route",
                "priority": 10
            }
        ]
    
    async def dispatch_request(self, prompt: str, context: Optional[Dict[str, Any]] = None,
                             trigger: RecommendationTrigger = RecommendationTrigger.SINGLE_PROMPT_REQUEST
                             ) -> Dict[str, Any]:
        """
        Dispatch user request to appropriate agent(s)
        
        Args:
            prompt: User input prompt
            context: Optional context information
            trigger: What triggered this recommendation request
            
        Returns:
            Dispatch result with routing information
        """
        start_time = time.time()
        
        # Step 1: Analyze the prompt
        analysis = await self.prompt_analyzer.analyze_prompt(prompt, context)
        
        # Step 2: Apply routing rules
        routing_decision = await self._apply_routing_rules(analysis)
        
        # Step 3: Select agent(s) based on routing decision
        selected_agents = await self._select_agents(routing_decision, analysis)
        
        # Step 4: Validate agent availability
        available_agents = await self._validate_agent_availability(selected_agents)
        
        # Step 5: Create dispatch plan
        dispatch_plan = await self._create_dispatch_plan(available_agents, analysis, routing_decision)
        
        # Step 6: Update metrics
        processing_time = time.time() - start_time
        await self._update_dispatch_metrics(dispatch_plan, processing_time)
        
        return {
            "dispatch_id": f"dispatch_{int(time.time())}",
            "trigger": trigger.value,
            "analysis_summary": {
                "confidence": analysis.confidence_level.value,
                "complexity": analysis.complexity_score,
                "primary_intent": max(analysis.intent_classification.items(), 
                                    key=lambda x: x[1])[0] if analysis.intent_classification else "unknown"
            },
            "routing_decision": routing_decision,
            "selected_agents": available_agents,
            "dispatch_plan": dispatch_plan,
            "processing_time_ms": processing_time * 1000,
            "recommended_next_steps": await self._generate_next_steps(dispatch_plan, analysis)
        }
    
    async def _apply_routing_rules(self, analysis: PromptAnalysisResult) -> Dict[str, Any]:
        """Apply routing rules to determine dispatch strategy"""
        
        # Sort rules by priority
        sorted_rules = sorted(self.routing_rules, key=lambda r: r["priority"])
        
        for rule in sorted_rules:
            if rule["condition"](analysis):
                return {
                    "rule_applied": rule["name"],
                    "action": rule["action"],
                    "priority": rule["priority"],
                    "reasoning": f"Applied {rule['name']} due to analysis conditions"
                }
        
        # Fallback rule
        return {
            "rule_applied": "default_fallback",
            "action": "single_agent_route",
            "priority": 99,
            "reasoning": "No specific routing rules matched, using default"
        }
    
    async def _select_agents(self, routing_decision: Dict[str, Any], 
                           analysis: PromptAnalysisResult) -> List[Dict[str, Any]]:
        """Select appropriate agents based on routing decision"""
        
        action = routing_decision["action"]
        
        if action == "route_to_top_recommendation":
            # Use top recommendation from analysis
            if analysis.recommended_agents:
                top_agent = analysis.recommended_agents[0]
                return [top_agent]
        
        elif action == "route_to_coordination_agent":
            # Route to multi-agent coordinator for complex tasks
            coordination_agent = {
                "agent_name": "Multi-Agent Collaboration Router",
                "confidence": 0.9,
                "reasoning": {
                    "selected_for": "complex task coordination",
                    "will_delegate_to": [agent["agent_name"] for agent in analysis.recommended_agents[:3]]
                }
            }
            return [coordination_agent]
        
        elif action == "prioritize_and_route":
            # Prioritize agents suitable for urgent tasks
            urgent_agents = [
                agent for agent in analysis.recommended_agents
                if agent["agent_name"] in ["Task Executor Agent", "Real-Time Responsiveness Agent"]
            ]
            return urgent_agents[:2] if urgent_agents else analysis.recommended_agents[:1]
        
        elif action == "load_balanced_route":
            # Use load balancer to select best available agent
            return await self.load_balancer.select_balanced_agents(
                analysis.recommended_agents, self.agent_pool
            )
        
        else:
            # Default: return top recommendation
            return analysis.recommended_agents[:1] if analysis.recommended_agents else []
    
    async def _validate_agent_availability(self, selected_agents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Validate that selected agents are available"""
        available_agents = []
        
        for agent in selected_agents:
            agent_name = agent["agent_name"]
            
            if agent_name in self.agent_pool:
                agent_status = self.agent_pool[agent_name]
                
                if agent_status["status"] == "available" and agent_status["load"] < 0.8:
                    available_agents.append({
                        **agent,
                        "availability": {
                            "status": "available",
                            "current_load": agent_status["load"],
                            "performance_score": agent_status["performance_score"]
                        }
                    })
                else:
                    # Find alternative agent
                    alternative = await self._find_alternative_agent(agent_name)
                    if alternative:
                        available_agents.append(alternative)
        
        return available_agents
    
    async def _find_alternative_agent(self, requested_agent: str) -> Optional[Dict[str, Any]]:
        """Find alternative agent when requested agent is unavailable"""
        
        # Get capabilities of requested agent
        if requested_agent not in self.agent_pool:
            return None
        
        requested_capabilities = self.agent_pool[requested_agent]["capabilities"]
        
        # Find agents with similar capabilities
        alternatives = []
        for agent_name, agent_info in self.agent_pool.items():
            if (agent_name != requested_agent and 
                agent_info["status"] == "available" and
                agent_info["load"] < 0.8):
                
                # Calculate capability overlap
                overlap = len(set(requested_capabilities) & set(agent_info["capabilities"]))
                if overlap > 0:
                    alternatives.append({
                        "agent_name": agent_name,
                        "capability_overlap": overlap,
                        "performance_score": agent_info["performance_score"],
                        "load": agent_info["load"]
                    })
        
        if alternatives:
            # Select best alternative
            best_alternative = max(alternatives, 
                                 key=lambda a: a["capability_overlap"] * a["performance_score"])
            
            return {
                "agent_name": best_alternative["agent_name"],
                "confidence": 0.7,  # Lower confidence for alternatives
                "reasoning": {
                    "selected_as_alternative": True,
                    "original_agent": requested_agent,
                    "alternative_reason": "Original agent unavailable"
                },
                "availability": {
                    "status": "available",
                    "current_load": best_alternative["load"],
                    "performance_score": best_alternative["performance_score"]
                }
            }
        
        return None
    
    async def _create_dispatch_plan(self, available_agents: List[Dict[str, Any]],
                                  analysis: PromptAnalysisResult,
                                  routing_decision: Dict[str, Any]) -> Dict[str, Any]:
        """Create comprehensive dispatch plan"""
        
        if not available_agents:
            return {
                "status": "failed",
                "reason": "No agents available",
                "fallback_recommended": True
            }
        
        plan = {
            "status": "ready",
            "execution_strategy": self._determine_execution_strategy(available_agents),
            "agent_assignments": [],
            "coordination_required": len(available_agents) > 1,
            "estimated_completion_time": 0,
            "resource_requirements": {}
        }
        
        # Create agent assignments
        for i, agent in enumerate(available_agents):
            assignment = {
                "agent_name": agent["agent_name"],
                "role": "primary" if i == 0 else "supporting",
                "confidence": agent["confidence"],
                "specific_tasks": await self._determine_agent_tasks(agent, analysis),
                "priority": 1 if agent.get("reasoning", {}).get("selected_as_alternative") else 0
            }
            plan["agent_assignments"].append(assignment)
        
        # Calculate estimated completion time
        plan["estimated_completion_time"] = await self._estimate_completion_time(
            available_agents, analysis.complexity_score
        )
        
        return plan
    
    def _determine_execution_strategy(self, agents: List[Dict[str, Any]]) -> str:
        """Determine how multiple agents should execute"""
        if len(agents) == 1:
            return "single_agent"
        elif len(agents) == 2:
            return "collaborative_pair"
        else:
            return "orchestrated_multi_agent"
    
    async def _determine_agent_tasks(self, agent: Dict[str, Any], 
                                   analysis: PromptAnalysisResult) -> List[str]:
        """Determine specific tasks for an agent based on analysis"""
        agent_name = agent["agent_name"]
        
        # Task assignment based on agent capabilities
        task_mappings = {
            "Goal Planner Agent": [
                "Create strategic plan",
                "Define milestones",
                "Establish timeline"
            ],
            "Reasoning Engine Agent": [
                "Analyze problem logic",
                "Evaluate options",
                "Provide reasoning framework"
            ],
            "Task Executor Agent": [
                "Execute defined actions",
                "Monitor progress",
                "Report completion status"
            ],
            "Decision Support Agent": [
                "Generate recommendations",
                "Analyze trade-offs",
                "Provide decision framework"
            ]
        }
        
        base_tasks = task_mappings.get(agent_name, ["Process user request"])
        
        # Customize tasks based on analysis
        if analysis.complexity_score > 0.7:
            base_tasks.append("Handle complex requirements")
        
        if "urgency" in analysis.contextual_signals:
            base_tasks.append("Prioritize urgent elements")
        
        return base_tasks
    
    async def _estimate_completion_time(self, agents: List[Dict[str, Any]], 
                                      complexity_score: float) -> int:
        """Estimate completion time in seconds"""
        base_time = 30  # 30 seconds base
        complexity_factor = 1 + complexity_score
        agent_factor = 0.8 if len(agents) > 1 else 1.0  # Parallel execution benefit
        
        return int(base_time * complexity_factor * agent_factor)
    
    async def _generate_next_steps(self, dispatch_plan: Dict[str, Any], 
                                 analysis: PromptAnalysisResult) -> List[str]:
        """Generate recommended next steps for user"""
        next_steps = []
        
        if dispatch_plan["status"] == "ready":
            next_steps.append("Agent(s) have been selected and are ready to process your request")
            
            if dispatch_plan["coordination_required"]:
                next_steps.append("Multiple agents will collaborate on your request")
            
            completion_time = dispatch_plan["estimated_completion_time"]
            next_steps.append(f"Estimated completion time: {completion_time} seconds")
            
            if analysis.confidence_level == AnalysisConfidence.LOW:
                next_steps.append("Consider providing more specific details for better results")
        
        else:
            next_steps.append("Unable to dispatch request - please try again or rephrase")
        
        return next_steps
    
    async def _update_dispatch_metrics(self, dispatch_plan: Dict[str, Any], 
                                     processing_time: float):
        """Update performance metrics"""
        self.dispatch_metrics["total_dispatches"] += 1
        
        if dispatch_plan["status"] == "ready":
            self.dispatch_metrics["successful_routes"] += 1
        else:
            self.dispatch_metrics["fallback_routes"] += 1
        
        # Update average response time
        total = self.dispatch_metrics["total_dispatches"]
        current_avg = self.dispatch_metrics["average_response_time"]
        self.dispatch_metrics["average_response_time"] = (
            (current_avg * (total - 1) + processing_time) / total
        )


class AgentLoadBalancer:
    """Load balancer for optimal agent selection"""
    
    async def select_balanced_agents(self, recommended_agents: List[Dict[str, Any]],
                                   agent_pool: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Select agents using load balancing"""
        
        # Score agents based on recommendation confidence and current load
        scored_agents = []
        
        for agent in recommended_agents:
            agent_name = agent["agent_name"]
            
            if agent_name in agent_pool:
                pool_info = agent_pool[agent_name]
                
                # Calculate balanced score
                confidence_score = agent["confidence"]
                load_penalty = pool_info["load"] * 0.5  # Penalty for high load
                performance_boost = pool_info["performance_score"] * 0.3
                
                balanced_score = confidence_score - load_penalty + performance_boost
                
                scored_agents.append({
                    **agent,
                    "balanced_score": balanced_score,
                    "load_info": {
                        "current_load": pool_info["load"],
                        "performance_score": pool_info["performance_score"]
                    }
                })
        
        # Sort by balanced score
        scored_agents.sort(key=lambda a: a["balanced_score"], reverse=True)
        
        return scored_agents[:3]  # Return top 3 balanced recommendations


class AgentRecommendationSimulation:
    """
    Comprehensive simulation system for testing agent recommendations
    Multiple scenarios, output formats, and evaluation metrics
    """
    
    def __init__(self):
        self.dispatcher = AgentDispatcher()
        self.simulation_scenarios = self._create_simulation_scenarios()
        self.output_formats = self._initialize_output_formats()
        self.evaluation_metrics = {
            "accuracy": 0.0,
            "response_time": 0.0,
            "user_satisfaction": 0.0,
            "recommendation_diversity": 0.0
        }
    
    def _create_simulation_scenarios(self) -> List[SimulationScenario]:
        """Create comprehensive test scenarios"""
        return [
            SimulationScenario(
                name="Simple Planning Request",
                prompt="I need to plan a product launch for our new software",
                expected_agents=["Goal Planner Agent", "Workflow Orchestration Agent"],
                context={"user_type": "product_manager", "urgency": "medium"},
                difficulty_level="easy",
                evaluation_criteria=["agent_match", "confidence_level", "response_relevance"]
            ),
            
            SimulationScenario(
                name="Complex Analysis Task",
                prompt="Analyze the performance bottlenecks in our distributed system and recommend optimization strategies",
                expected_agents=["Reasoning Engine Agent", "Performance Optimization Agent", "Multi-Agent Collaboration Router"],
                context={"user_type": "technical_lead", "complexity": "high"},
                difficulty_level="hard",
                evaluation_criteria=["multi_agent_coordination", "technical_depth", "solution_completeness"]
            ),
            
            SimulationScenario(
                name="Urgent Problem Solving",
                prompt="Our production system is down and we need immediate troubleshooting steps",
                expected_agents=["Debugging & Diagnostics Agent", "Real-Time Responsiveness Agent"],
                context={"urgency": "critical", "user_type": "devops_engineer"},
                difficulty_level="medium",
                evaluation_criteria=["urgency_handling", "agent_availability", "response_speed"]
            ),
            
            SimulationScenario(
                name="Creative Ideation Session",
                prompt="I want to brainstorm innovative features for our mobile app that could increase user engagement",
                expected_agents=["Ideation & Creative Thinking Agent", "User Profiling & Personalization Agent"],
                context={"user_type": "designer", "session_type": "creative"},
                difficulty_level="medium",
                evaluation_criteria=["creativity_support", "user_focus", "innovation_potential"]
            ),
            
            SimulationScenario(
                name="Ambiguous User Request",
                prompt="Make it better",
                expected_agents=["Abstraction & Simplification Agent", "Decision Support Agent"],
                context={"user_type": "unclear", "specificity": "very_low"},
                difficulty_level="expert",
                evaluation_criteria=["ambiguity_handling", "clarification_requests", "graceful_degradation"]
            ),
            
            SimulationScenario(
                name="Multi-Step Workflow Design",
                prompt="Create a comprehensive onboarding process for new employees that includes training, tool setup, and progress tracking",
                expected_agents=["Workflow Orchestration Agent", "Goal Planner Agent", "Quality Assurance Agent"],
                context={"user_type": "hr_manager", "scope": "enterprise"},
                difficulty_level="hard",
                evaluation_criteria=["workflow_complexity", "process_completeness", "stakeholder_coverage"]
            )
        ]
    
    def _initialize_output_formats(self) -> Dict[str, Dict[str, Any]]:
        """Initialize multiple output format options"""
        return {
            "conversational": {
                "format_type": "natural_language",
                "structure": "narrative",
                "technical_level": "low",
                "use_cases": ["general_users", "executives", "non_technical"]
            },
            
            "structured_report": {
                "format_type": "formatted_document", 
                "structure": "sections_with_headers",
                "technical_level": "medium",
                "use_cases": ["analysts", "project_managers", "documentation"]
            },
            
            "executive_summary": {
                "format_type": "high_level_overview",
                "structure": "bullet_points_with_metrics",
                "technical_level": "low",
                "use_cases": ["executives", "stakeholders", "quick_decisions"]
            },
            
            "technical_specification": {
                "format_type": "detailed_technical",
                "structure": "specifications_with_code",
                "technical_level": "high", 
                "use_cases": ["developers", "architects", "implementation"]
            },
            
            "interactive_dashboard": {
                "format_type": "visual_interactive",
                "structure": "widgets_and_charts",
                "technical_level": "medium",
                "use_cases": ["monitoring", "real_time_analysis", "data_exploration"]
            },
            
            "api_response": {
                "format_type": "machine_readable",
                "structure": "json_structured",
                "technical_level": "high",
                "use_cases": ["integrations", "automation", "system_to_system"]
            }
        }
    
    async def run_comprehensive_simulation(self) -> Dict[str, Any]:
        """Run comprehensive simulation across all scenarios and formats"""
        logger.info("Starting comprehensive agent recommendation simulation")
        
        simulation_results = {
            "simulation_id": f"sim_{int(time.time())}",
            "start_time": datetime.now().isoformat(),
            "scenario_results": [],
            "output_format_analysis": {},
            "performance_metrics": {},
            "recommendations_for_improvement": []
        }
        
        # Run scenarios
        for scenario in self.simulation_scenarios:
            logger.info(f"Running scenario: {scenario.name}")
            scenario_result = await self._run_scenario_simulation(scenario)
            simulation_results["scenario_results"].append(scenario_result)
        
        # Analyze output formats
        simulation_results["output_format_analysis"] = await self._analyze_output_formats()
        
        # Calculate performance metrics
        simulation_results["performance_metrics"] = await self._calculate_simulation_metrics(
            simulation_results["scenario_results"]
        )
        
        # Generate improvement recommendations
        simulation_results["recommendations_for_improvement"] = await self._generate_improvement_recommendations(
            simulation_results["scenario_results"]
        )
        
        simulation_results["end_time"] = datetime.now().isoformat()
        
        logger.info("Comprehensive simulation completed")
        return simulation_results
    
    async def _run_scenario_simulation(self, scenario: SimulationScenario) -> Dict[str, Any]:
        """Run simulation for a specific scenario"""
        
        # Dispatch the request
        dispatch_result = await self.dispatcher.dispatch_request(
            scenario.prompt, 
            scenario.context,
            RecommendationTrigger.SINGLE_PROMPT_REQUEST
        )
        
        # Evaluate results
        evaluation = await self._evaluate_scenario_result(scenario, dispatch_result)
        
        # Test multiple output formats
        output_format_tests = await self._test_output_formats(scenario, dispatch_result)
        
        return {
            "scenario_name": scenario.name,
            "difficulty_level": scenario.difficulty_level,
            "dispatch_result": dispatch_result,
            "evaluation": evaluation,
            "output_format_tests": output_format_tests,
            "success_rate": evaluation.get("overall_score", 0.0)
        }
    
    async def _evaluate_scenario_result(self, scenario: SimulationScenario, 
                                      dispatch_result: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate how well the dispatch result matches scenario expectations"""
        
        evaluation = {
            "criteria_scores": {},
            "agent_match_accuracy": 0.0,
            "confidence_appropriateness": 0.0,
            "response_completeness": 0.0,
            "overall_score": 0.0
        }
        
        # Check agent matching accuracy
        recommended_agents = [agent["agent_name"] for agent in dispatch_result["selected_agents"]]
        expected_agents = scenario.expected_agents
        
        matches = len(set(recommended_agents) & set(expected_agents))
        evaluation["agent_match_accuracy"] = matches / len(expected_agents) if expected_agents else 0.0
        
        # Evaluate confidence appropriateness
        if dispatch_result["analysis_summary"]["confidence"] in ["high", "medium"]:
            evaluation["confidence_appropriateness"] = 1.0
        elif dispatch_result["analysis_summary"]["confidence"] == "low":
            evaluation["confidence_appropriateness"] = 0.6
        else:
            evaluation["confidence_appropriateness"] = 0.2
        
        # Check response completeness
        dispatch_plan = dispatch_result.get("dispatch_plan", {})
        if dispatch_plan.get("status") == "ready":
            evaluation["response_completeness"] = 1.0
        elif dispatch_plan.get("fallback_recommended"):
            evaluation["response_completeness"] = 0.5
        else:
            evaluation["response_completeness"] = 0.0
        
        # Evaluate specific criteria
        for criterion in scenario.evaluation_criteria:
            evaluation["criteria_scores"][criterion] = await self._evaluate_specific_criterion(
                criterion, scenario, dispatch_result
            )
        
        # Calculate overall score
        scores = [
            evaluation["agent_match_accuracy"],
            evaluation["confidence_appropriateness"], 
            evaluation["response_completeness"]
        ] + list(evaluation["criteria_scores"].values())
        
        evaluation["overall_score"] = sum(scores) / len(scores)
        
        return evaluation
    
    async def _evaluate_specific_criterion(self, criterion: str, 
                                         scenario: SimulationScenario,
                                         dispatch_result: Dict[str, Any]) -> float:
        """Evaluate a specific evaluation criterion"""
        
        if criterion == "urgency_handling":
            if "urgency" in scenario.context:
                urgency_level = scenario.context["urgency"]
                processing_time = dispatch_result.get("processing_time_ms", 1000)
                
                if urgency_level == "critical" and processing_time < 500:
                    return 1.0
                elif urgency_level == "medium" and processing_time < 1000:
                    return 0.8
                else:
                    return 0.4
            return 0.5
        
        elif criterion == "multi_agent_coordination":
            selected_agents = dispatch_result.get("selected_agents", [])
            if len(selected_agents) > 1:
                coordination_agent = any("Collaboration Router" in agent.get("agent_name", "") 
                                       for agent in selected_agents)
                return 1.0 if coordination_agent else 0.7
            return 0.5
        
        elif criterion == "ambiguity_handling":
            confidence = dispatch_result["analysis_summary"]["confidence"]
            if confidence == "insufficient":
                # Good - correctly identified ambiguity
                return 1.0
            elif confidence == "low":
                return 0.7
            else:
                # May have overconfident with ambiguous input
                return 0.3
        
        elif criterion == "technical_depth":
            complexity = dispatch_result["analysis_summary"]["complexity"]
            technical_agents = ["Reasoning Engine Agent", "Performance Optimization Agent"]
            
            has_technical_agents = any(agent["agent_name"] in technical_agents 
                                     for agent in dispatch_result.get("selected_agents", []))
            
            if complexity > 0.7 and has_technical_agents:
                return 1.0
            elif complexity > 0.5 and has_technical_agents:
                return 0.8
            else:
                return 0.4
        
        # Default scoring for unknown criteria
        return 0.5
    
    async def _test_output_formats(self, scenario: SimulationScenario, 
                                 dispatch_result: Dict[str, Any]) -> Dict[str, Any]:
        """Test different output formats for the scenario"""
        
        format_tests = {}
        
        for format_name, format_config in self.output_formats.items():
            test_result = await self._generate_format_output(
                scenario, dispatch_result, format_name, format_config
            )
            
            format_tests[format_name] = {
                "generated_output": test_result["output"],
                "appropriateness_score": test_result["score"],
                "user_fit": await self._assess_format_user_fit(
                    format_config, scenario.context
                )
            }
        
        return format_tests
    
    async def _generate_format_output(self, scenario: SimulationScenario,
                                    dispatch_result: Dict[str, Any],
                                    format_name: str,
                                    format_config: Dict[str, Any]) -> Dict[str, Any]:
        """Generate output in specific format"""
        
        # This is a simplified example - real implementation would use
        # sophisticated formatting based on format_config
        
        base_info = {
            "scenario": scenario.name,
            "recommended_agents": [agent["agent_name"] for agent in dispatch_result.get("selected_agents", [])],
            "confidence": dispatch_result["analysis_summary"]["confidence"],
            "complexity": dispatch_result["analysis_summary"]["complexity"]
        }
        
        if format_name == "conversational":
            output = self._generate_conversational_output(base_info)
        elif format_name == "structured_report":
            output = self._generate_structured_report(base_info)
        elif format_name == "executive_summary":
            output = self._generate_executive_summary(base_info)
        elif format_name == "technical_specification":
            output = self._generate_technical_spec(base_info)
        elif format_name == "api_response":
            output = self._generate_api_response(base_info)
        else:
            output = f"[{format_name} output would be generated here]"
        
        # Score appropriateness (simplified)
        score = 0.8 if format_config["technical_level"] == "medium" else 0.6
        
        return {"output": output, "score": score}
    
    def _generate_conversational_output(self, info: Dict[str, Any]) -> str:
        """Generate conversational format output"""
        agents = info["recommended_agents"]
        confidence = info["confidence"]
        
        return f"""Based on your request, I recommend using the {agents[0]} to help you. 
        
I'm {confidence}ly confident this is the right choice because it matches what you're trying to accomplish. 

{f"I also suggest considering the {agents[1]} as a supporting option." if len(agents) > 1 else ""}

Would you like me to get started with this agent, or do you have any questions about why I chose this recommendation?"""
    
    def _generate_structured_report(self, info: Dict[str, Any]) -> str:
        """Generate structured report format"""
        return f"""# Agent Recommendation Report

## Executive Summary
- **Primary Recommendation**: {info["recommended_agents"][0] if info["recommended_agents"] else "None"}
- **Confidence Level**: {info["confidence"].title()}
- **Complexity Assessment**: {info["complexity"]:.1%}

## Recommended Agents
{chr(10).join(f"- {agent}" for agent in info["recommended_agents"])}

## Implementation Plan
1. Deploy primary agent
2. Configure agent parameters
3. Monitor initial performance
4. Adjust based on results

## Success Metrics
- Task completion rate
- User satisfaction score
- Response time performance
"""
    
    def _generate_executive_summary(self, info: Dict[str, Any]) -> str:
        """Generate executive summary format"""
        return f"""**AGENT RECOMMENDATION SUMMARY**

• **Recommended Solution**: {info["recommended_agents"][0] if info["recommended_agents"] else "None"}
• **Confidence**: {info["confidence"].title()} ({info["complexity"]:.0%} complexity)
• **Expected Outcome**: Streamlined process automation
• **Implementation Timeline**: 1-2 weeks
• **Resource Requirements**: Minimal - existing infrastructure sufficient

**Next Steps**: Approve recommendation and proceed with deployment."""
    
    def _generate_technical_spec(self, info: Dict[str, Any]) -> str:
        """Generate technical specification format"""
        return f"""## Technical Implementation Specification

### Agent Configuration
```json
{{
  "primary_agent": "{info["recommended_agents"][0] if info["recommended_agents"] else "none"}",
  "confidence_threshold": {info["confidence"]},
  "complexity_score": {info["complexity"]:.2f},
  "fallback_agents": {info["recommended_agents"][1:] if len(info["recommended_agents"]) > 1 else []}
}}
```

### API Endpoints
- POST /agent/deploy
- GET /agent/status
- PUT /agent/configure

### Performance Requirements
- Response time: < 500ms
- Availability: 99.9%
- Throughput: 1000 req/min
"""
    
    def _generate_api_response(self, info: Dict[str, Any]) -> str:
        """Generate API response format"""
        return json.dumps({
            "status": "success",
            "recommendation": {
                "primary_agent": info["recommended_agents"][0] if info["recommended_agents"] else None,
                "alternative_agents": info["recommended_agents"][1:] if len(info["recommended_agents"]) > 1 else [],
                "confidence_score": info["confidence"],
                "complexity_score": info["complexity"]
            },
            "metadata": {
                "processing_time_ms": 250,
                "api_version": "v2.0",
                "timestamp": datetime.now().isoformat()
            }
        }, indent=2)
    
    async def _assess_format_user_fit(self, format_config: Dict[str, Any], 
                                    context: Dict[str, Any]) -> float:
        """Assess how well format fits the user context"""
        
        user_type = context.get("user_type", "general")
        
        # Map user types to preferred formats
        user_format_preferences = {
            "executive": ["executive_summary", "conversational"],
            "technical_lead": ["technical_specification", "structured_report"],
            "product_manager": ["structured_report", "interactive_dashboard"],
            "developer": ["technical_specification", "api_response"],
            "general": ["conversational", "structured_report"]
        }
        
        format_technical_level = format_config["technical_level"]
        
        # Simple scoring logic
        if format_config["format_type"] in user_format_preferences.get(user_type, []):
            return 0.9
        elif format_technical_level == "medium":
            return 0.7
        else:
            return 0.5
    
    async def _analyze_output_formats(self) -> Dict[str, Any]:
        """Analyze effectiveness of different output formats"""
        
        format_analysis = {}
        
        for format_name, format_config in self.output_formats.items():
            format_analysis[format_name] = {
                "technical_level": format_config["technical_level"],
                "structure": format_config["structure"],
                "optimal_use_cases": format_config["use_cases"],
                "strengths": await self._identify_format_strengths(format_name),
                "limitations": await self._identify_format_limitations(format_name),
                "recommendation": await self._generate_format_recommendation(format_name)
            }
        
        return format_analysis
    
    async def _identify_format_strengths(self, format_name: str) -> List[str]:
        """Identify strengths of specific output format"""
        
        strengths_map = {
            "conversational": [
                "User-friendly and accessible",
                "Natural interaction flow",
                "Good for clarification and follow-up"
            ],
            "structured_report": [
                "Clear organization and hierarchy",
                "Professional presentation",
                "Good for documentation and sharing"
            ],
            "executive_summary": [
                "Quick decision-making support",
                "High-level perspective",
                "Concise and actionable"
            ],
            "technical_specification": [
                "Detailed implementation guidance",
                "Precise and unambiguous",
                "Developer-friendly"
            ],
            "api_response": [
                "Machine-readable and parseable",
                "Integration-ready",
                "Consistent structure"
            ]
        }
        
        return strengths_map.get(format_name, ["Format-specific advantages"])
    
    async def _identify_format_limitations(self, format_name: str) -> List[str]:
        """Identify limitations of specific output format"""
        
        limitations_map = {
            "conversational": [
                "May lack structure for complex information",
                "Difficult to reference specific details"
            ],
            "structured_report": [
                "Can be verbose for simple requests",
                "May overwhelm casual users"
            ],
            "executive_summary": [
                "Lacks detailed implementation guidance",
                "May oversimplify complex issues"
            ],
            "technical_specification": [
                "Not accessible to non-technical users",
                "May be overkill for simple requests"
            ],
            "api_response": [
                "Not human-readable",
                "Requires parsing and interpretation"
            ]
        }
        
        return limitations_map.get(format_name, ["Format-specific constraints"])
    
    async def _generate_format_recommendation(self, format_name: str) -> str:
        """Generate recommendation for when to use specific format"""
        
        recommendations = {
            "conversational": "Best for general users and interactive scenarios where follow-up questions are expected",
            "structured_report": "Ideal for formal documentation, analysis reports, and stakeholder communication",
            "executive_summary": "Perfect for leadership briefings and quick decision-making scenarios",
            "technical_specification": "Essential for development teams and detailed implementation planning",
            "interactive_dashboard": "Optimal for monitoring, real-time analysis, and data exploration tasks",
            "api_response": "Required for system integrations and automated processing workflows"
        }
        
        return recommendations.get(format_name, "Use when format-specific benefits are needed")
    
    async def _calculate_simulation_metrics(self, scenario_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate overall simulation performance metrics"""
        
        if not scenario_results:
            return {"error": "No scenario results to analyze"}
        
        # Calculate average scores
        success_rates = [result["success_rate"] for result in scenario_results]
        agent_accuracies = [result["evaluation"]["agent_match_accuracy"] for result in scenario_results]
        confidence_scores = [result["evaluation"]["confidence_appropriateness"] for result in scenario_results]
        
        metrics = {
            "overall_success_rate": sum(success_rates) / len(success_rates),
            "average_agent_accuracy": sum(agent_accuracies) / len(agent_accuracies),
            "average_confidence_appropriateness": sum(confidence_scores) / len(confidence_scores),
            "scenario_breakdown": {
                "easy": self._calculate_difficulty_metrics(scenario_results, "easy"),
                "medium": self._calculate_difficulty_metrics(scenario_results, "medium"),
                "hard": self._calculate_difficulty_metrics(scenario_results, "hard"),
                "expert": self._calculate_difficulty_metrics(scenario_results, "expert")
            },
            "recommendation_coverage": await self._calculate_recommendation_coverage(scenario_results)
        }
        
        return metrics
    
    def _calculate_difficulty_metrics(self, scenario_results: List[Dict[str, Any]], 
                                    difficulty: str) -> Dict[str, float]:
        """Calculate metrics for specific difficulty level"""
        
        difficulty_results = [
            result for result in scenario_results 
            if result["difficulty_level"] == difficulty
        ]
        
        if not difficulty_results:
            return {"count": 0, "average_success": 0.0}
        
        success_rates = [result["success_rate"] for result in difficulty_results]
        
        return {
            "count": len(difficulty_results),
            "average_success": sum(success_rates) / len(success_rates),
            "scenarios": [result["scenario_name"] for result in difficulty_results]
        }
    
    async def _calculate_recommendation_coverage(self, scenario_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate how well the system covers different agent types"""
        
        all_recommended_agents = []
        for result in scenario_results:
            dispatch_result = result["dispatch_result"]
            agents = [agent["agent_name"] for agent in dispatch_result.get("selected_agents", [])]
            all_recommended_agents.extend(agents)
        
        # Count agent frequency
        from collections import Counter
        agent_counts = Counter(all_recommended_agents)
        
        total_unique_agents = len(agent_counts)
        total_recommendations = len(all_recommended_agents)
        
        return {
            "unique_agents_used": total_unique_agents,
            "total_recommendations": total_recommendations,
            "agent_distribution": dict(agent_counts),
            "coverage_percentage": (total_unique_agents / 24) * 100  # Assuming 24 total agents
        }
    
    async def _generate_improvement_recommendations(self, scenario_results: List[Dict[str, Any]]) -> List[str]:
        """Generate recommendations for improving the system"""
        
        recommendations = []
        
        # Analyze low-performing scenarios
        low_performing = [
            result for result in scenario_results 
            if result["success_rate"] < 0.6
        ]
        
        if low_performing:
            recommendations.append(
                f"Improve handling of {len(low_performing)} low-performing scenarios: " +
                ", ".join(result["scenario_name"] for result in low_performing)
            )
        
        # Check for confidence issues
        confidence_issues = [
            result for result in scenario_results
            if result["evaluation"]["confidence_appropriateness"] < 0.7
        ]
        
        if confidence_issues:
            recommendations.append(
                "Enhance confidence calibration - system is over/under-confident in some scenarios"
            )
        
        # Check agent coverage
        all_agents = set()
        for result in scenario_results:
            agents = [agent["agent_name"] for agent in result["dispatch_result"].get("selected_agents", [])]
            all_agents.update(agents)
        
        if len(all_agents) < 15:  # If less than ~60% of agents are being used
            recommendations.append(
                "Improve agent diversity - some agents may be under-utilized"
            )
        
        # Performance recommendations
        recommendations.extend([
            "Consider implementing adaptive learning based on user feedback",
            "Add more sophisticated context analysis for ambiguous requests",
            "Develop specialized handling for domain-specific scenarios"
        ])
        
        return recommendations


# CLI and Testing Interface
async def main():
    """Main function for testing the agent recommendation simulation"""
    print("🚀 Starting Agent Recommendation Simulation System")
    print("=" * 70)
    
    # Initialize simulation
    simulation = AgentRecommendationSimulation()
    
    # Run comprehensive simulation
    results = await simulation.run_comprehensive_simulation()
    
    # Display results
    print(f"\n📊 Simulation Results (ID: {results['simulation_id']})")
    print(f"⏱️  Duration: {results['start_time']} to {results['end_time']}")
    
    # Performance metrics
    metrics = results["performance_metrics"]
    print(f"\n📈 Performance Metrics:")
    print(f"   Overall Success Rate: {metrics['overall_success_rate']:.1%}")
    print(f"   Agent Accuracy: {metrics['average_agent_accuracy']:.1%}")
    print(f"   Confidence Appropriateness: {metrics['average_confidence_appropriateness']:.1%}")
    
    # Scenario breakdown
    print(f"\n🎯 Scenario Results:")
    for result in results["scenario_results"]:
        print(f"   {result['scenario_name']}: {result['success_rate']:.1%} success")
    
    # Agent coverage
    coverage = metrics["recommendation_coverage"]
    print(f"\n🤖 Agent Coverage:")
    print(f"   Unique Agents Used: {coverage['unique_agents_used']}")
    print(f"   Coverage Percentage: {coverage['coverage_percentage']:.1f}%")
    
    # Top recommended agents
    agent_dist = coverage["agent_distribution"]
    top_agents = sorted(agent_dist.items(), key=lambda x: x[1], reverse=True)[:5]
    print(f"\n🔝 Most Recommended Agents:")
    for agent, count in top_agents:
        print(f"   {agent}: {count} recommendations")
    
    # Output format analysis
    print(f"\n📄 Output Format Analysis:")
    format_analysis = results["output_format_analysis"]
    for format_name, analysis in format_analysis.items():
        print(f"   {format_name}: {analysis['technical_level']} technical level")
    
    # Improvement recommendations
    print(f"\n💡 Improvement Recommendations:")
    for i, rec in enumerate(results["recommendations_for_improvement"], 1):
        print(f"   {i}. {rec}")
    
    print(f"\n✅ Agent Recommendation Simulation Complete!")
    
    # Save results to file
    output_file = f"simulation_results_{int(time.time())}.json"
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"📁 Results saved to: {output_file}")


if __name__ == "__main__":
    asyncio.run(main())
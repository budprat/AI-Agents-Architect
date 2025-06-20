#!/usr/bin/env python3
"""
Enhanced Conversation Tone Manager for Master Architect V2.0
Integrates emotional intelligence with conversational flow
"""

import asyncio
import json
import time
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

try:
    from agents.master_architect.modules.specialized.emotional_intelligence_module import EmotionalIntelligenceModule
    from agents.master_architect.modules.specialized.mode_controller_module import ModeControllerModule
    from conversational_requirement_analyzer import ConversationalRequirementAnalyzer, ConversationStage
    imports_available = True
except ImportError as e:
    imports_available = False
    import_error = str(e)


class ConversationTone(Enum):
    """Available conversation tones"""
    PROFESSIONAL = "professional"
    FRIENDLY = "friendly"
    EMPATHETIC = "empathetic"
    ANALYTICAL = "analytical"
    SUPPORTIVE = "supportive"
    CASUAL = "casual"
    FORMAL = "formal"
    CALMING = "calming"
    ENCOURAGING = "encouraging"
    NEUTRAL = "neutral"


class EmotionalContext(Enum):
    """Emotional context classifications"""
    FRUSTRATED = "frustrated"
    CONFUSED = "confused"
    EXCITED = "excited"
    ANXIOUS = "anxious"
    CONFIDENT = "confident"
    UNCERTAIN = "uncertain"
    STRESSED = "stressed"
    SATISFIED = "satisfied"
    NEUTRAL = "neutral"


@dataclass
class ConversationState:
    """Enhanced conversation state with emotional intelligence"""
    current_tone: ConversationTone
    emotional_context: EmotionalContext
    user_stress_level: float
    conversation_momentum: float
    trust_level: float
    engagement_score: float
    cultural_context: Optional[str] = None
    communication_style: str = "direct"
    user_expertise_level: str = "medium"
    session_duration: float = 0.0
    message_count: int = 0


@dataclass
class ToneAdaptationRule:
    """Rules for tone adaptation based on context"""
    trigger_conditions: Dict[str, Any]
    target_tone: ConversationTone
    adaptation_strength: float
    priority: int
    description: str


class ConversationToneManager:
    """
    Enhanced conversation tone manager with emotional intelligence integration
    Adapts conversation style based on user emotional state and context
    """
    
    def __init__(self):
        self.emotional_intelligence = EmotionalIntelligenceModule() if imports_available else None
        self.mode_controller = ModeControllerModule() if imports_available else None
        
        # Initialize conversation state
        self.conversation_state = ConversationState(
            current_tone=ConversationTone.FRIENDLY,
            emotional_context=EmotionalContext.NEUTRAL,
            user_stress_level=0.0,
            conversation_momentum=0.5,
            trust_level=0.5,
            engagement_score=0.5
        )
        
        # Tone adaptation rules
        self.adaptation_rules = self._initialize_adaptation_rules()
        
        # Conversation patterns and responses
        self.empathy_phrases = self._load_empathy_phrases()
        self.tone_modifiers = self._load_tone_modifiers()
        self.cultural_adaptations = self._load_cultural_adaptations()
        
        # Analytics
        self.conversation_history = []
        self.tone_transitions = []
        self.effectiveness_metrics = {}
        
    def _initialize_adaptation_rules(self) -> List[ToneAdaptationRule]:
        """Initialize tone adaptation rules"""
        return [
            ToneAdaptationRule(
                trigger_conditions={"user_stress_level": "> 0.7"},
                target_tone=ConversationTone.CALMING,
                adaptation_strength=0.9,
                priority=1,
                description="High stress detected - switch to calming tone"
            ),
            ToneAdaptationRule(
                trigger_conditions={"emotional_context": "frustrated"},
                target_tone=ConversationTone.EMPATHETIC,
                adaptation_strength=0.8,
                priority=2,
                description="User frustration - use empathetic approach"
            ),
            ToneAdaptationRule(
                trigger_conditions={"emotional_context": "confused"},
                target_tone=ConversationTone.SUPPORTIVE,
                adaptation_strength=0.7,
                priority=3,
                description="User confusion - provide supportive guidance"
            ),
            ToneAdaptationRule(
                trigger_conditions={"user_expertise_level": "low", "emotional_context": "uncertain"},
                target_tone=ConversationTone.ENCOURAGING,
                adaptation_strength=0.8,
                priority=2,
                description="Beginner user uncertainty - encourage and guide"
            ),
            ToneAdaptationRule(
                trigger_conditions={"trust_level": "< 0.3"},
                target_tone=ConversationTone.PROFESSIONAL,
                adaptation_strength=0.6,
                priority=4,
                description="Low trust - maintain professional distance"
            ),
            ToneAdaptationRule(
                trigger_conditions={"engagement_score": "< 0.3"},
                target_tone=ConversationTone.ENCOURAGING,
                adaptation_strength=0.7,
                priority=3,
                description="Low engagement - encourage participation"
            ),
            ToneAdaptationRule(
                trigger_conditions={"cultural_context": "formal_culture"},
                target_tone=ConversationTone.FORMAL,
                adaptation_strength=0.6,
                priority=5,
                description="Formal cultural context - maintain formality"
            ),
            ToneAdaptationRule(
                trigger_conditions={"conversation_momentum": "> 0.8", "emotional_context": "excited"},
                target_tone=ConversationTone.FRIENDLY,
                adaptation_strength=0.5,
                priority=6,
                description="High momentum and excitement - friendly engagement"
            )
        ]
    
    def _load_empathy_phrases(self) -> Dict[str, List[str]]:
        """Load empathy phrases for different emotional contexts"""
        return {
            "frustrated": [
                "I understand this can be frustrating. Let's work through this together.",
                "I can sense your frustration. Let me help clarify things.",
                "This is clearly important to you. Let's find the right solution.",
                "I appreciate your patience as we sort this out."
            ],
            "confused": [
                "No worries - this can be complex. Let me break it down step by step.",
                "Great question! Let me explain this more clearly.",
                "I can see how this might be confusing. Let's simplify it.",
                "It's completely normal to have questions about this."
            ],
            "anxious": [
                "I understand this is an important decision. We'll take our time.",
                "It's natural to want to get this right. I'm here to help.",
                "Let's go through this carefully to make sure you're comfortable.",
                "There's no rush - we can explore all your concerns."
            ],
            "excited": [
                "I love your enthusiasm! This is going to be great.",
                "Your excitement is wonderful - let's channel that energy.",
                "That's fantastic! I'm excited to help you with this.",
                "Your positive energy is contagious!"
            ],
            "uncertain": [
                "It's okay to take time to think about this.",
                "Uncertainty is natural when exploring new possibilities.",
                "Let's explore your options together to build confidence.",
                "We can work through any concerns you have."
            ]
        ]
    
    def _load_tone_modifiers(self) -> Dict[ConversationTone, Dict[str, Any]]:
        """Load tone-specific modifications for responses"""
        return {
            ConversationTone.PROFESSIONAL: {
                "formality": "high",
                "language_style": "precise",
                "phrases": {
                    "greeting": "Good day. How may I assist you today?",
                    "clarification": "To ensure accuracy, could you please clarify...",
                    "transition": "Proceeding to the next phase...",
                    "completion": "I trust this meets your requirements."
                },
                "avoid_contractions": True,
                "use_technical_terms": True
            },
            ConversationTone.FRIENDLY: {
                "formality": "medium",
                "language_style": "conversational",
                "phrases": {
                    "greeting": "Hi there! I'm excited to help you today.",
                    "clarification": "Let me make sure I understand...",
                    "transition": "Great! Now let's move on to...",
                    "completion": "Awesome! I think we've got exactly what you need."
                },
                "use_contractions": True,
                "positive_language": True
            },
            ConversationTone.EMPATHETIC: {
                "formality": "medium",
                "language_style": "understanding",
                "phrases": {
                    "greeting": "I'm here to help you through this.",
                    "clarification": "I want to make sure I understand your situation...",
                    "transition": "I appreciate you sharing that. Let's explore...",
                    "completion": "I hope this helps address your concerns."
                },
                "validation_words": ["understand", "appreciate", "hear", "recognize"],
                "emotional_acknowledgment": True
            },
            ConversationTone.CALMING: {
                "formality": "low",
                "language_style": "soothing",
                "phrases": {
                    "greeting": "Take a deep breath. We'll work through this together.",
                    "clarification": "Let's slow down and go through this step by step...",
                    "transition": "You're doing great. Now let's gently move to...",
                    "completion": "See? That wasn't so difficult. You've got this."
                },
                "pace_indicators": ["slowly", "step by step", "take your time"],
                "reassurance": True
            },
            ConversationTone.ENCOURAGING: {
                "formality": "low",
                "language_style": "motivational",
                "phrases": {
                    "greeting": "You're in the right place! Let's make something amazing.",
                    "clarification": "Great question! You're thinking about this the right way...",
                    "transition": "You're doing wonderfully! Next, let's...",
                    "completion": "Look at what you've accomplished! This is excellent."
                },
                "positive_reinforcement": True,
                "achievement_recognition": True
            },
            ConversationTone.ANALYTICAL: {
                "formality": "high",
                "language_style": "systematic",
                "phrases": {
                    "greeting": "Let's approach this systematically.",
                    "clarification": "Based on the data provided, I need to verify...",
                    "transition": "Having analyzed this component, we now examine...",
                    "completion": "The analysis indicates this solution aligns with your requirements."
                },
                "logical_connectors": ["therefore", "consequently", "given that", "based on"],
                "evidence_based": True
            }
        }
    
    def _load_cultural_adaptations(self) -> Dict[str, Dict[str, Any]]:
        """Load cultural communication adaptations"""
        return {
            "direct_cultures": {
                "communication_style": "direct",
                "formality": "medium",
                "modifications": {
                    "be_explicit": True,
                    "minimize_hedging": True,
                    "clear_statements": True
                }
            },
            "indirect_cultures": {
                "communication_style": "indirect",
                "formality": "high",
                "modifications": {
                    "use_softening": True,
                    "provide_context": True,
                    "respectful_suggestions": True
                }
            },
            "high_context_cultures": {
                "communication_style": "contextual",
                "formality": "high",
                "modifications": {
                    "reference_shared_understanding": True,
                    "implicit_communication": True,
                    "relationship_focus": True
                }
            },
            "formal_cultures": {
                "communication_style": "formal",
                "formality": "very_high",
                "modifications": {
                    "titles_and_respect": True,
                    "ceremonial_elements": True,
                    "hierarchical_awareness": True
                }
            }
        }
    
    async def analyze_user_emotional_state(self, user_message: str, 
                                         conversation_history: List[str] = None) -> Dict[str, Any]:
        """Analyze user's emotional state from their message"""
        
        if not self.emotional_intelligence or not imports_available:
            # Fallback pattern-based analysis
            return await self._fallback_emotional_analysis(user_message)
        
        # Use advanced emotional intelligence module
        emotion_data = await self.emotional_intelligence.detect_emotional_state(
            user_message, 
            {"conversation_history": conversation_history}
        )
        
        # Detect stress indicators
        stress_data = await self.emotional_intelligence.detect_stress_indicators(
            user_message, 
            conversation_history=conversation_history
        )
        
        # Detect conflict indicators
        conflict_data = await self.emotional_intelligence.detect_conflict_indicators(
            user_message, 
            conversation_history
        )
        
        return {
            "emotions": emotion_data.get("emotions", {}),
            "dominant_emotion": emotion_data.get("dominant_emotion", "neutral"),
            "emotional_intensity": emotion_data.get("intensity", 0.0),
            "valence": emotion_data.get("valence", 0.0),
            "stress_level": stress_data.get("level", 0.0),
            "stress_indicators": stress_data.get("indicators", {}),
            "conflict_detected": conflict_data.get("conflict_detected", False),
            "conflict_severity": conflict_data.get("severity", 0.0),
            "recommended_approach": self._determine_emotional_approach(emotion_data, stress_data, conflict_data)
        }
    
    async def _fallback_emotional_analysis(self, user_message: str) -> Dict[str, Any]:
        """Fallback emotional analysis using pattern matching"""
        message_lower = user_message.lower()
        
        # Emotion patterns
        emotion_patterns = {
            "frustrated": ["frustrated", "annoying", "difficult", "hard", "stuck", "can't", "won't work"],
            "confused": ["confused", "don't understand", "unclear", "lost", "what", "how", "why"],
            "excited": ["excited", "great", "awesome", "love", "amazing", "fantastic", "excellent"],
            "anxious": ["worried", "concerned", "nervous", "afraid", "unsure", "risky"],
            "confident": ["sure", "confident", "know", "certain", "definitely", "absolutely"]
        }
        
        # Stress indicators
        stress_patterns = ["stressed", "overwhelmed", "too much", "pressure", "deadline", "urgent", "help"]
        
        # Calculate emotion scores
        emotion_scores = {}
        for emotion, patterns in emotion_patterns.items():
            score = sum(1 for pattern in patterns if pattern in message_lower)
            if score > 0:
                emotion_scores[emotion] = score / len(patterns)
        
        # Determine dominant emotion
        dominant_emotion = "neutral"
        if emotion_scores:
            dominant_emotion = max(emotion_scores, key=emotion_scores.get)
        
        # Calculate stress level
        stress_count = sum(1 for pattern in stress_patterns if pattern in message_lower)
        stress_level = min(stress_count * 0.3, 1.0)
        
        # Calculate valence (positive/negative)
        positive_words = ["good", "great", "excellent", "love", "like", "happy", "pleased"]
        negative_words = ["bad", "terrible", "hate", "dislike", "sad", "angry", "frustrated"]
        
        positive_count = sum(1 for word in positive_words if word in message_lower)
        negative_count = sum(1 for word in negative_words if word in message_lower)
        
        valence = 0.0
        if positive_count + negative_count > 0:
            valence = (positive_count - negative_count) / (positive_count + negative_count)
        
        return {
            "emotions": emotion_scores,
            "dominant_emotion": dominant_emotion,
            "emotional_intensity": max(emotion_scores.values()) if emotion_scores else 0.0,
            "valence": valence,
            "stress_level": stress_level,
            "stress_indicators": {"linguistic": stress_level > 0.2},
            "conflict_detected": stress_level > 0.5,
            "conflict_severity": stress_level,
            "recommended_approach": self._determine_emotional_approach(
                {"dominant_emotion": dominant_emotion, "intensity": max(emotion_scores.values()) if emotion_scores else 0.0},
                {"level": stress_level},
                {"conflict_detected": stress_level > 0.5}
            )
        }
    
    def _determine_emotional_approach(self, emotion_data: Dict, stress_data: Dict, 
                                   conflict_data: Dict) -> str:
        """Determine the best emotional approach based on analysis"""
        
        dominant_emotion = emotion_data.get("dominant_emotion", "neutral")
        stress_level = stress_data.get("level", 0.0)
        conflict_detected = conflict_data.get("conflict_detected", False)
        
        # High stress or conflict - prioritize calming
        if stress_level > 0.7 or conflict_detected:
            return "calming_de_escalation"
        
        # Emotion-based approaches
        if dominant_emotion == "frustrated":
            return "empathetic_problem_solving"
        elif dominant_emotion == "confused":
            return "supportive_clarification"
        elif dominant_emotion == "excited":
            return "enthusiastic_engagement"
        elif dominant_emotion == "anxious":
            return "reassuring_guidance"
        elif dominant_emotion == "confident":
            return "collaborative_efficiency"
        else:
            return "balanced_professional"
    
    async def determine_optimal_tone(self, user_message: str, 
                                   conversation_context: Dict[str, Any] = None) -> ConversationTone:
        """Determine the optimal conversation tone based on user state and context"""
        
        # Get current emotional analysis
        emotional_state = await self.analyze_user_emotional_state(
            user_message, 
            conversation_context.get("conversation_history", []) if conversation_context else None
        )
        
        # Update conversation state
        self._update_conversation_state(emotional_state, conversation_context)
        
        # Apply adaptation rules
        recommended_tone = self._apply_adaptation_rules()
        
        # Log tone decision
        self._log_tone_decision(recommended_tone, emotional_state)
        
        return recommended_tone
    
    def _update_conversation_state(self, emotional_state: Dict[str, Any], 
                                 context: Dict[str, Any] = None):
        """Update conversation state based on emotional analysis"""
        
        # Update emotional context
        dominant_emotion = emotional_state.get("dominant_emotion", "neutral")
        self.conversation_state.emotional_context = self._map_emotion_to_context(dominant_emotion)
        
        # Update stress level
        self.conversation_state.user_stress_level = emotional_state.get("stress_level", 0.0)
        
        # Update engagement score based on message characteristics
        if context:
            message_length = len(context.get("current_message", ""))
            question_count = context.get("current_message", "").count("?")
            
            # Longer messages and questions indicate higher engagement
            engagement_factor = min(message_length / 100, 1.0) + (question_count * 0.2)
            self.conversation_state.engagement_score = min(engagement_factor, 1.0)
        
        # Update trust level based on conversation progression
        if context and context.get("conversation_stage"):
            stage = context["conversation_stage"]
            if isinstance(stage, ConversationStage):
                # Trust builds as conversation progresses
                stage_progress = stage.value / 8.0
                self.conversation_state.trust_level = min(0.3 + (stage_progress * 0.7), 1.0)
        
        # Update conversation momentum
        valence = emotional_state.get("valence", 0.0)
        if valence > 0.3:
            self.conversation_state.conversation_momentum = min(self.conversation_state.conversation_momentum + 0.1, 1.0)
        elif valence < -0.3:
            self.conversation_state.conversation_momentum = max(self.conversation_state.conversation_momentum - 0.1, 0.0)
        
        # Update session metrics
        self.conversation_state.message_count += 1
        self.conversation_state.session_duration = time.time() - getattr(self, 'session_start_time', time.time())
    
    def _map_emotion_to_context(self, dominant_emotion: str) -> EmotionalContext:
        """Map detected emotion to emotional context enum"""
        emotion_mapping = {
            "frustrated": EmotionalContext.FRUSTRATED,
            "confused": EmotionalContext.CONFUSED,
            "excited": EmotionalContext.EXCITED,
            "anxious": EmotionalContext.ANXIOUS,
            "confident": EmotionalContext.CONFIDENT,
            "uncertain": EmotionalContext.UNCERTAIN,
            "stressed": EmotionalContext.STRESSED,
            "satisfied": EmotionalContext.SATISFIED
        }
        return emotion_mapping.get(dominant_emotion, EmotionalContext.NEUTRAL)
    
    def _apply_adaptation_rules(self) -> ConversationTone:
        """Apply tone adaptation rules based on current conversation state"""
        
        # Sort rules by priority
        sorted_rules = sorted(self.adaptation_rules, key=lambda r: r.priority)
        
        for rule in sorted_rules:
            if self._evaluate_rule_conditions(rule.trigger_conditions):
                # Calculate adaptation strength
                current_tone_score = self._get_tone_appropriateness_score(self.conversation_state.current_tone)
                target_tone_score = self._get_tone_appropriateness_score(rule.target_tone)
                
                # Apply adaptation if target tone is significantly better
                if target_tone_score > current_tone_score + 0.2:
                    self._record_tone_transition(self.conversation_state.current_tone, rule.target_tone, rule.description)
                    self.conversation_state.current_tone = rule.target_tone
                    return rule.target_tone
        
        # No rule triggered - maintain current tone or use default logic
        return self._default_tone_selection()
    
    def _evaluate_rule_conditions(self, conditions: Dict[str, Any]) -> bool:
        """Evaluate if rule conditions are met"""
        for condition_key, condition_value in conditions.items():
            state_value = getattr(self.conversation_state, condition_key, None)
            
            if state_value is None:
                continue
            
            # Handle string comparisons
            if isinstance(condition_value, str):
                if condition_value.startswith(">"):
                    threshold = float(condition_value[1:].strip())
                    if not (isinstance(state_value, (int, float)) and state_value > threshold):
                        return False
                elif condition_value.startswith("<"):
                    threshold = float(condition_value[1:].strip())
                    if not (isinstance(state_value, (int, float)) and state_value < threshold):
                        return False
                else:
                    # Direct comparison
                    if str(state_value) != condition_value:
                        return False
            else:
                # Direct comparison
                if state_value != condition_value:
                    return False
        
        return True
    
    def _get_tone_appropriateness_score(self, tone: ConversationTone) -> float:
        """Calculate appropriateness score for a tone given current state"""
        score = 0.5  # Base score
        
        # Adjust based on emotional context
        if self.conversation_state.emotional_context == EmotionalContext.FRUSTRATED:
            if tone in [ConversationTone.EMPATHETIC, ConversationTone.CALMING]:
                score += 0.3
            elif tone == ConversationTone.PROFESSIONAL:
                score += 0.1
        
        elif self.conversation_state.emotional_context == EmotionalContext.CONFUSED:
            if tone in [ConversationTone.SUPPORTIVE, ConversationTone.ENCOURAGING]:
                score += 0.3
            elif tone == ConversationTone.ANALYTICAL:
                score += 0.1
        
        elif self.conversation_state.emotional_context == EmotionalContext.EXCITED:
            if tone in [ConversationTone.FRIENDLY, ConversationTone.ENCOURAGING]:
                score += 0.3
        
        elif self.conversation_state.emotional_context == EmotionalContext.ANXIOUS:
            if tone in [ConversationTone.CALMING, ConversationTone.SUPPORTIVE]:
                score += 0.3
        
        # Adjust based on stress level
        if self.conversation_state.user_stress_level > 0.7:
            if tone == ConversationTone.CALMING:
                score += 0.4
            elif tone in [ConversationTone.PROFESSIONAL, ConversationTone.ANALYTICAL]:
                score -= 0.2
        
        # Adjust based on trust level
        if self.conversation_state.trust_level < 0.3:
            if tone == ConversationTone.PROFESSIONAL:
                score += 0.2
            elif tone in [ConversationTone.CASUAL, ConversationTone.FRIENDLY]:
                score -= 0.1
        
        return min(max(score, 0.0), 1.0)
    
    def _default_tone_selection(self) -> ConversationTone:
        """Default tone selection logic when no rules trigger"""
        
        # High stress - calming
        if self.conversation_state.user_stress_level > 0.6:
            return ConversationTone.CALMING
        
        # Low trust - professional
        if self.conversation_state.trust_level < 0.4:
            return ConversationTone.PROFESSIONAL
        
        # High engagement and good momentum - friendly
        if (self.conversation_state.engagement_score > 0.7 and 
            self.conversation_state.conversation_momentum > 0.6):
            return ConversationTone.FRIENDLY
        
        # Default based on emotional context
        context_mapping = {
            EmotionalContext.FRUSTRATED: ConversationTone.EMPATHETIC,
            EmotionalContext.CONFUSED: ConversationTone.SUPPORTIVE,
            EmotionalContext.EXCITED: ConversationTone.FRIENDLY,
            EmotionalContext.ANXIOUS: ConversationTone.CALMING,
            EmotionalContext.CONFIDENT: ConversationTone.PROFESSIONAL,
            EmotionalContext.UNCERTAIN: ConversationTone.ENCOURAGING
        }
        
        return context_mapping.get(self.conversation_state.emotional_context, ConversationTone.FRIENDLY)
    
    async def adapt_response_tone(self, original_response: str, target_tone: ConversationTone,
                                emotional_state: Dict[str, Any] = None) -> str:
        """Adapt response to match target tone and emotional context"""
        
        if not self.emotional_intelligence or not imports_available:
            return self._fallback_tone_adaptation(original_response, target_tone)
        
        # Use advanced emotional intelligence for tone adaptation
        enhanced_response = await self.emotional_intelligence.apply_emotional_intelligence(
            user_message="",  # Not needed for response adaptation
            agent_response=original_response,
            context={
                "target_tone": target_tone.value,
                "emotional_state": emotional_state or {},
                "conversation_state": self.conversation_state.__dict__,
                "cultural_context": self.conversation_state.cultural_context
            }
        )
        
        return enhanced_response.get("enhanced_response", original_response)
    
    def _fallback_tone_adaptation(self, response: str, target_tone: ConversationTone) -> str:
        """Fallback tone adaptation using pattern replacement"""
        
        if target_tone not in self.tone_modifiers:
            return response
        
        modifiers = self.tone_modifiers[target_tone]
        adapted_response = response
        
        # Apply formality adjustments
        if modifiers.get("avoid_contractions", False):
            contractions = {
                "I'm": "I am", "you're": "you are", "we're": "we are",
                "can't": "cannot", "won't": "will not", "don't": "do not",
                "isn't": "is not", "aren't": "are not", "wasn't": "was not",
                "weren't": "were not", "haven't": "have not", "hasn't": "has not"
            }
            for contraction, expansion in contractions.items():
                adapted_response = adapted_response.replace(contraction, expansion)
        
        # Add tone-specific phrases
        phrases = modifiers.get("phrases", {})
        
        # Add empathy if appropriate
        if target_tone == ConversationTone.EMPATHETIC and self.conversation_state.emotional_context != EmotionalContext.NEUTRAL:
            empathy_phrases = self.empathy_phrases.get(self.conversation_state.emotional_context.value, [])
            if empathy_phrases:
                empathy_phrase = empathy_phrases[0]  # Use first phrase for simplicity
                adapted_response = f"{empathy_phrase} {adapted_response}"
        
        # Add encouragement if appropriate
        if target_tone == ConversationTone.ENCOURAGING:
            encouraging_phrases = [
                "You're doing great!", "Excellent question!", "That's a smart approach!",
                "You're on the right track!", "Great thinking!"
            ]
            adapted_response = f"{encouraging_phrases[0]} {adapted_response}"
        
        # Add calming elements if appropriate
        if target_tone == ConversationTone.CALMING:
            calming_phrases = [
                "Take your time.", "No need to worry.", "We'll work through this together.",
                "Everything will be fine.", "Let's go step by step."
            ]
            adapted_response = f"{calming_phrases[0]} {adapted_response}"
        
        return adapted_response
    
    def _record_tone_transition(self, from_tone: ConversationTone, to_tone: ConversationTone, reason: str):
        """Record tone transition for analytics"""
        transition = {
            "timestamp": datetime.now().isoformat(),
            "from_tone": from_tone.value,
            "to_tone": to_tone.value,
            "reason": reason,
            "conversation_state": self.conversation_state.__dict__.copy(),
            "session_duration": time.time() - getattr(self, 'session_start_time', time.time())
        }
        self.tone_transitions.append(transition)
    
    def _log_tone_decision(self, selected_tone: ConversationTone, emotional_state: Dict[str, Any]):
        """Log tone decision for analysis"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "selected_tone": selected_tone.value,
            "emotional_state": emotional_state,
            "conversation_state": self.conversation_state.__dict__.copy(),
            "decision_factors": {
                "stress_level": self.conversation_state.user_stress_level,
                "trust_level": self.conversation_state.trust_level,
                "engagement_score": self.conversation_state.engagement_score,
                "emotional_context": self.conversation_state.emotional_context.value
            }
        }
        self.conversation_history.append(log_entry)
    
    def get_conversation_analytics(self) -> Dict[str, Any]:
        """Get conversation analytics and insights"""
        return {
            "session_summary": {
                "duration": self.conversation_state.session_duration,
                "message_count": self.conversation_state.message_count,
                "current_tone": self.conversation_state.current_tone.value,
                "emotional_context": self.conversation_state.emotional_context.value,
                "trust_level": self.conversation_state.trust_level,
                "engagement_score": self.conversation_state.engagement_score
            },
            "tone_transitions": self.tone_transitions,
            "effectiveness_metrics": self.effectiveness_metrics,
            "recommendations": self._generate_improvement_recommendations()
        }
    
    def _generate_improvement_recommendations(self) -> List[str]:
        """Generate recommendations for improving conversation effectiveness"""
        recommendations = []
        
        if self.conversation_state.trust_level < 0.5:
            recommendations.append("Consider building more trust through consistent, reliable responses")
        
        if self.conversation_state.engagement_score < 0.4:
            recommendations.append("Try asking more engaging questions to increase user participation")
        
        if self.conversation_state.user_stress_level > 0.6:
            recommendations.append("Focus on calming and supportive communication approaches")
        
        if len(self.tone_transitions) > 5:
            recommendations.append("Consider stabilizing conversation tone for better user experience")
        
        return recommendations
    
    def reset_conversation_state(self):
        """Reset conversation state for new session"""
        self.conversation_state = ConversationState(
            current_tone=ConversationTone.FRIENDLY,
            emotional_context=EmotionalContext.NEUTRAL,
            user_stress_level=0.0,
            conversation_momentum=0.5,
            trust_level=0.5,
            engagement_score=0.5
        )
        self.session_start_time = time.time()
        self.conversation_history = []
        self.tone_transitions = []


async def main():
    """Test the conversation tone manager"""
    print("🎭 Testing Enhanced Conversation Tone Manager")
    print("=" * 60)
    
    # Initialize tone manager
    tone_manager = ConversationToneManager()
    
    # Test scenarios
    test_scenarios = [
        {
            "message": "I'm really frustrated with this whole process!",
            "expected_context": "frustrated",
            "description": "User frustration test"
        },
        {
            "message": "I'm not sure I understand what you're asking me...",
            "expected_context": "confused", 
            "description": "User confusion test"
        },
        {
            "message": "This is amazing! I'm so excited to get started!",
            "expected_context": "excited",
            "description": "User excitement test"
        },
        {
            "message": "I'm worried this might not work for our use case.",
            "expected_context": "anxious",
            "description": "User anxiety test"
        }
    ]
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n🧪 Test {i}: {scenario['description']}")
        print(f"User Message: '{scenario['message']}'")
        
        # Analyze emotional state
        emotional_state = await tone_manager.analyze_user_emotional_state(scenario["message"])
        print(f"Detected Emotion: {emotional_state['dominant_emotion']}")
        print(f"Emotional Intensity: {emotional_state['emotional_intensity']:.2f}")
        print(f"Stress Level: {emotional_state['stress_level']:.2f}")
        
        # Determine optimal tone
        optimal_tone = await tone_manager.determine_optimal_tone(
            scenario["message"],
            {"current_message": scenario["message"]}
        )
        print(f"Recommended Tone: {optimal_tone.value}")
        
        # Test tone adaptation
        original_response = "Based on your requirements, I recommend the Data Analysis Agent."
        adapted_response = await tone_manager.adapt_response_tone(
            original_response, 
            optimal_tone,
            emotional_state
        )
        print(f"Original Response: {original_response}")
        print(f"Adapted Response: {adapted_response}")
        
        print(f"✅ Test {i} completed")
    
    # Show analytics
    print(f"\n📊 Session Analytics:")
    analytics = tone_manager.get_conversation_analytics()
    print(json.dumps(analytics["session_summary"], indent=2))
    
    print(f"\n🎉 Enhanced Conversation Tone Manager testing complete!")


if __name__ == "__main__":
    asyncio.run(main())
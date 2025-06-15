"""Emotional Intelligence Module for advanced tone and conflict management."""

import logging
from typing import Dict, Any, List, Optional, Tuple
import json
from agents.master_architect.modules.base_module import BaseModule

logger = logging.getLogger(__name__)


class EmotionalIntelligenceModule(BaseModule):
    """Advanced emotional tone detection, adaptation, and conflict management."""
    
    def __init__(self):
        super().__init__()
        self.name = "emotional_intelligence"
        self.description = "Advanced emotional tone and conflict management with empathy modeling"
        self.dependencies = ["textblob>=0.17.1", "vaderSentiment>=3.3.2", "spacy>=3.7.0"]
        self.imports = ["logging", "json", "re", "collections", "typing", "asyncio"]
    
    def generate_code(self, config: Dict[str, Any]) -> str:
        """Generate emotional intelligence code."""
        tone_adaptation = config.get('tone_adaptation', True)
        conflict_detection = config.get('conflict_detection', True)
        empathy_modeling = config.get('empathy_modeling', True)
        cultural_sensitivity = config.get('cultural_sensitivity', True)
        stress_detection = config.get('stress_detection', True)
        emotion_categories = config.get('emotion_categories', 
            ['joy', 'sadness', 'anger', 'fear', 'surprise', 'disgust', 'trust', 'anticipation'])
        
        return f'''
    # Emotional Intelligence Module
    
    def _initialize_emotional_intelligence(self):
        """Initialize emotional intelligence components."""
        self.tone_adaptation = {tone_adaptation}
        self.conflict_detection = {conflict_detection}
        self.empathy_modeling = {empathy_modeling}
        self.cultural_sensitivity = {cultural_sensitivity}
        self.stress_detection = {stress_detection}
        self.emotion_categories = {emotion_categories}
        
        # Emotional state tracking
        self.emotional_state = {{
            "user_emotions": {{}},
            "conversation_tone": "neutral",
            "stress_level": 0.0,
            "empathy_level": 0.5,
            "conflict_indicators": []
        }}
        
        # Load emotional intelligence models
        self.emotion_patterns = self._load_emotion_patterns()
        self.conflict_patterns = self._load_conflict_patterns()
        self.cultural_mappings = self._load_cultural_mappings()
        self.de_escalation_strategies = self._load_de_escalation_strategies()
        
        logger.info("Emotional intelligence module initialized")
    
    def _load_emotion_patterns(self) -> Dict[str, List[str]]:
        """Load patterns for detecting emotions."""
        return {{
            "joy": ["happy", "excited", "delighted", "pleased", "cheerful", "elated", "joyful", "😊", "😄"],
            "sadness": ["sad", "unhappy", "depressed", "down", "blue", "melancholy", "grieving", "😢", "😔"],
            "anger": ["angry", "mad", "furious", "irritated", "annoyed", "outraged", "livid", "😠", "😡"],
            "fear": ["scared", "afraid", "anxious", "worried", "nervous", "terrified", "fearful", "😨", "😰"],
            "surprise": ["surprised", "amazed", "astonished", "shocked", "stunned", "bewildered", "😮", "😲"],
            "disgust": ["disgusted", "repulsed", "revolted", "nauseated", "appalled", "🤢", "🤮"],
            "trust": ["trust", "believe", "confident", "rely", "faith", "dependable", "reliable"],
            "anticipation": ["excited", "eager", "looking forward", "can't wait", "anticipating", "expecting"]
        }}
    
    def _load_conflict_patterns(self) -> Dict[str, List[str]]:
        """Load patterns for detecting conflict escalation."""
        return {{
            "accusation": ["you always", "you never", "your fault", "blame you", "because of you"],
            "dismissive": ["whatever", "don't care", "not my problem", "who cares", "so what"],
            "aggressive": ["shut up", "stupid", "idiot", "hate", "worst", "terrible"],
            "sarcasm": ["oh great", "yeah right", "sure thing", "how wonderful", "brilliant"],
            "ultimatum": ["or else", "last chance", "final warning", "no choice", "must"],
            "passive_aggressive": ["fine", "if you say so", "i guess", "apparently", "supposedly"]
        }}
    
    def _load_cultural_mappings(self) -> Dict[str, Dict[str, Any]]:
        """Load cultural sensitivity mappings."""
        return {{
            "communication_styles": {{
                "direct": ["american", "german", "dutch", "israeli"],
                "indirect": ["japanese", "korean", "british", "indian"],
                "expressive": ["italian", "spanish", "brazilian", "mexican"],
                "reserved": ["finnish", "norwegian", "swedish", "swiss"]
            }},
            "formality_preferences": {{
                "high": ["japanese", "korean", "german", "french"],
                "medium": ["british", "canadian", "australian"],
                "low": ["american", "brazilian", "australian"]
            }},
            "emotional_expression": {{
                "high": ["mediterranean", "latin", "middle_eastern"],
                "moderate": ["american", "canadian", "british"],
                "low": ["east_asian", "nordic", "germanic"]
            }}
        }}
    
    def _load_de_escalation_strategies(self) -> Dict[str, List[str]]:
        """Load de-escalation strategies for different conflict types."""
        return {{
            "accusation": [
                "I understand you're frustrated. Let's work together to find a solution.",
                "I hear your concerns. Can you help me understand what happened?",
                "Let's take a step back and look at this situation together."
            ],
            "dismissive": [
                "Your feelings are valid and important to me.",
                "I want to make sure I understand your perspective.",
                "This matters to you, and that makes it important."
            ],
            "aggressive": [
                "I can see you're upset. Let's take a moment to calm down.",
                "I want to help, but we need to communicate respectfully.",
                "Let's find a constructive way to address this issue."
            ],
            "general": [
                "I appreciate you sharing your thoughts with me.",
                "Let's work together to understand each other better.",
                "Thank you for your patience as we work through this."
            ]
        }}
    
    async def detect_emotional_state(self, text: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Detect emotional state from text.
        
        Args:
            text: Text to analyze
            context: Optional conversation context
            
        Returns:
            Dict containing emotional analysis
        """
        emotions = {{emotion: 0.0 for emotion in self.emotion_categories}}
        
        # Simple pattern matching (in production, use ML models)
        text_lower = text.lower()
        for emotion, patterns in self.emotion_patterns.items():
            if emotion in emotions:
                for pattern in patterns:
                    if pattern in text_lower:
                        emotions[emotion] += 0.2
        
        # Normalize scores
        total = sum(emotions.values())
        if total > 0:
            emotions = {{k: v/total for k, v in emotions.items()}}
        
        # Detect dominant emotion
        dominant_emotion = max(emotions, key=emotions.get) if max(emotions.values()) > 0.2 else "neutral"
        
        # Calculate emotional intensity
        intensity = max(emotions.values()) if emotions else 0.0
        
        return {{
            "emotions": emotions,
            "dominant_emotion": dominant_emotion,
            "intensity": intensity,
            "valence": self._calculate_valence(emotions)
        }}
    
    def _calculate_valence(self, emotions: Dict[str, float]) -> float:
        """Calculate emotional valence (positive/negative)."""
        positive_emotions = ["joy", "trust", "anticipation", "surprise"]
        negative_emotions = ["sadness", "anger", "fear", "disgust"]
        
        positive_score = sum(emotions.get(e, 0) for e in positive_emotions)
        negative_score = sum(emotions.get(e, 0) for e in negative_emotions)
        
        if positive_score + negative_score == 0:
            return 0.0
        
        return (positive_score - negative_score) / (positive_score + negative_score)
    
    async def detect_conflict_indicators(self, text: str, conversation_history: List[str] = None) -> Dict[str, Any]:
        """Detect conflict indicators in conversation.
        
        Args:
            text: Current message
            conversation_history: Previous messages
            
        Returns:
            Dict containing conflict analysis
        """
        indicators = []
        severity = 0.0
        
        text_lower = text.lower()
        
        # Check for conflict patterns
        for conflict_type, patterns in self.conflict_patterns.items():
            for pattern in patterns:
                if pattern in text_lower:
                    indicators.append(conflict_type)
                    severity += 0.2
                    break
        
        # Check conversation trajectory
        if conversation_history and len(conversation_history) > 2:
            # Analyze escalation patterns
            recent_emotions = []
            for msg in conversation_history[-3:]:
                emotion_state = await self.detect_emotional_state(msg)
                recent_emotions.append(emotion_state["valence"])
            
            # Detect negative trend
            if all(e < 0 for e in recent_emotions) and recent_emotions[-1] < recent_emotions[0]:
                indicators.append("escalating_negativity")
                severity += 0.3
        
        # Cap severity at 1.0
        severity = min(severity, 1.0)
        
        return {{
            "conflict_detected": len(indicators) > 0,
            "indicators": indicators,
            "severity": severity,
            "recommended_strategy": self._recommend_strategy(indicators, severity)
        }}
    
    def _recommend_strategy(self, indicators: List[str], severity: float) -> str:
        """Recommend de-escalation strategy based on conflict indicators."""
        if not indicators:
            return "maintain_positive_tone"
        
        if severity > 0.7:
            return "immediate_de_escalation"
        elif severity > 0.4:
            return "active_empathy"
        else:
            return "gentle_redirection"
    
    async def generate_empathetic_response(self, user_emotion: Dict[str, Any], 
                                         response: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Generate empathetic response based on user's emotional state.
        
        Args:
            user_emotion: Detected user emotional state
            response: Original response
            context: Optional context
            
        Returns:
            Empathetically modified response
        """
        if not self.empathy_modeling:
            return response
        
        dominant_emotion = user_emotion.get("dominant_emotion", "neutral")
        intensity = user_emotion.get("intensity", 0.0)
        
        # Empathy prefixes based on emotion
        empathy_prefixes = {{
            "sadness": "I can sense you're going through a difficult time. ",
            "anger": "I understand this is frustrating for you. ",
            "fear": "I recognize this might be concerning. ",
            "joy": "It's wonderful to see your enthusiasm! ",
            "surprise": "That must have been unexpected! ",
            "disgust": "I understand your reaction. ",
            "neutral": ""
        }}
        
        prefix = empathy_prefixes.get(dominant_emotion, "")
        
        # Add empathy prefix for strong emotions
        if intensity > 0.5 and prefix:
            return prefix + response
        
        return response
    
    async def adapt_tone(self, response: str, target_tone: str = "neutral", 
                        cultural_context: Optional[str] = None) -> str:
        """Adapt response tone based on requirements.
        
        Args:
            response: Original response
            target_tone: Desired tone
            cultural_context: Cultural background for adaptation
            
        Returns:
            Tone-adapted response
        """
        if not self.tone_adaptation:
            return response
        
        # Tone modifiers
        tone_modifiers = {{
            "formal": {{
                "replacements": {{
                    "hi": "hello",
                    "bye": "goodbye",
                    "thanks": "thank you",
                    "yeah": "yes",
                    "ok": "understood"
                }},
                "additions": ["I hope this helps", "Please let me know if you need clarification"]
            }},
            "casual": {{
                "replacements": {{
                    "hello": "hi",
                    "goodbye": "bye",
                    "thank you": "thanks"
                }},
                "additions": ["Hope that helps!", "Let me know if you need anything else!"]
            }},
            "professional": {{
                "replacements": {{
                    "i think": "In my assessment",
                    "maybe": "potentially",
                    "problem": "challenge"
                }},
                "additions": ["Best regards", "I'm at your service"]
            }}
        }}
        
        # Apply cultural adaptations
        if cultural_context and self.cultural_sensitivity:
            cultural_style = self._get_cultural_communication_style(cultural_context)
            if cultural_style == "indirect":
                # Add softening phrases
                response = response.replace("You should", "You might consider")
                response = response.replace("Do this", "One option would be to")
            elif cultural_style == "direct":
                # Remove hedging
                response = response.replace("might", "should")
                response = response.replace("perhaps", "")
        
        # Apply tone modifications
        if target_tone in tone_modifiers:
            modifiers = tone_modifiers[target_tone]
            
            # Apply replacements
            for old, new in modifiers["replacements"].items():
                response = response.replace(old, new)
            
            # Consider adding tone-appropriate endings
            # (Implementation would be more sophisticated in production)
        
        return response
    
    def _get_cultural_communication_style(self, cultural_context: str) -> str:
        """Get communication style for cultural context."""
        cultural_context_lower = cultural_context.lower()
        
        for style, cultures in self.cultural_mappings["communication_styles"].items():
            if any(culture in cultural_context_lower for culture in cultures):
                return style
        
        return "neutral"
    
    async def detect_stress_indicators(self, text: str, response_time: float = None,
                                     conversation_history: List[str] = None) -> Dict[str, Any]:
        """Detect stress indicators in user communication.
        
        Args:
            text: User message
            response_time: Time taken to compose message
            conversation_history: Previous messages
            
        Returns:
            Dict containing stress analysis
        """
        if not self.stress_detection:
            return {{"stress_detected": False, "level": 0.0}}
        
        stress_indicators = {{
            "linguistic": 0.0,
            "temporal": 0.0,
            "emotional": 0.0
        }}
        
        # Linguistic indicators
        stress_phrases = ["stressed", "overwhelmed", "too much", "can't handle", 
                         "falling apart", "losing it", "help me", "desperate"]
        text_lower = text.lower()
        
        for phrase in stress_phrases:
            if phrase in text_lower:
                stress_indicators["linguistic"] += 0.2
        
        # Typing patterns (if response time provided)
        if response_time:
            if response_time < 1.0:  # Very fast typing might indicate stress
                stress_indicators["temporal"] += 0.1
            elif response_time > 30.0:  # Very slow might indicate difficulty
                stress_indicators["temporal"] += 0.1
        
        # Emotional indicators
        emotion_state = await self.detect_emotional_state(text)
        negative_emotions = ["anger", "fear", "sadness"]
        emotional_stress = sum(emotion_state["emotions"].get(e, 0) for e in negative_emotions)
        stress_indicators["emotional"] = emotional_stress
        
        # Calculate overall stress level
        stress_level = sum(stress_indicators.values()) / 3
        stress_level = min(stress_level, 1.0)  # Cap at 1.0
        
        return {{
            "stress_detected": stress_level > 0.3,
            "level": stress_level,
            "indicators": stress_indicators,
            "recommendation": self._recommend_stress_response(stress_level)
        }}
    
    def _recommend_stress_response(self, stress_level: float) -> str:
        """Recommend response strategy based on stress level."""
        if stress_level > 0.7:
            return "immediate_support"
        elif stress_level > 0.5:
            return "calming_approach"
        elif stress_level > 0.3:
            return "supportive_tone"
        else:
            return "normal_interaction"
    
    async def apply_emotional_intelligence(self, user_message: str, agent_response: str,
                                         context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Apply emotional intelligence to enhance interaction.
        
        Args:
            user_message: User's message
            agent_response: Agent's planned response
            context: Conversation context
            
        Returns:
            Dict containing enhanced response and analysis
        """
        # Analyze user's emotional state
        user_emotion = await self.detect_emotional_state(user_message, context)
        
        # Detect conflict indicators
        conflict_analysis = await self.detect_conflict_indicators(
            user_message, 
            context.get("conversation_history", []) if context else None
        )
        
        # Detect stress
        stress_analysis = await self.detect_stress_indicators(user_message)
        
        # Update emotional state
        self.emotional_state["user_emotions"] = user_emotion
        self.emotional_state["stress_level"] = stress_analysis["level"]
        self.emotional_state["conflict_indicators"] = conflict_analysis["indicators"]
        
        # Apply empathy
        enhanced_response = await self.generate_empathetic_response(
            user_emotion, agent_response, context
        )
        
        # Apply conflict de-escalation if needed
        if conflict_analysis["conflict_detected"]:
            strategy_type = conflict_analysis["indicators"][0] if conflict_analysis["indicators"] else "general"
            if strategy_type in self.de_escalation_strategies:
                # Prepend de-escalation phrase
                de_escalation = self.de_escalation_strategies[strategy_type][0]
                enhanced_response = de_escalation + " " + enhanced_response
        
        # Adapt tone based on context
        target_tone = "calming" if stress_analysis["stress_detected"] else "neutral"
        enhanced_response = await self.adapt_tone(
            enhanced_response, 
            target_tone,
            context.get("cultural_context") if context else None
        )
        
        return {{
            "original_response": agent_response,
            "enhanced_response": enhanced_response,
            "emotional_analysis": {{
                "user_emotion": user_emotion,
                "conflict_indicators": conflict_analysis,
                "stress_level": stress_analysis,
                "applied_strategies": {{
                    "empathy": user_emotion["intensity"] > 0.3,
                    "de_escalation": conflict_analysis["conflict_detected"],
                    "stress_support": stress_analysis["stress_detected"],
                    "tone_adaptation": True
                }}
            }}
        }}
'''
    
    def generate_imports(self) -> List[str]:
        """Generate import statements."""
        return [
            "import logging",
            "import json",
            "import re",
            "from collections import defaultdict",
            "import asyncio",
            "from typing import Dict, Any, List, Optional, Tuple"
        ]
    
    def get_initialization_code(self, config: Dict[str, Any]) -> str:
        """Generate initialization code."""
        return """
        # Initialize emotional intelligence
        self._initialize_emotional_intelligence()
        self.emotional_tracking_enabled = True"""
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate emotional intelligence configuration."""
        # All configuration options are boolean or lists
        boolean_options = ['tone_adaptation', 'conflict_detection', 'empathy_modeling', 
                          'cultural_sensitivity', 'stress_detection']
        
        for option in boolean_options:
            value = config.get(option, True)
            if not isinstance(value, bool):
                logger.error(f"{option} must be a boolean")
                return False
        
        # Validate emotion categories
        emotion_categories = config.get('emotion_categories', [])
        if not isinstance(emotion_categories, list):
            logger.error("emotion_categories must be a list")
            return False
        
        return True
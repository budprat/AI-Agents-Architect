#!/usr/bin/env python3
"""
Enhanced Conversational Requirement Analyzer for Master Architect V2.0
8-Step workflow with emotional intelligence and tone management integration
"""

import asyncio
import json
import time
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

try:
    from agents.master_architect.routing.agent_name_mappings import get_agent_by_name, AGENT_NAME_ALIASES
    from agents.master_architect.adk_integration.agent_factory import ADKAgentFactory
    from agents.master_architect.routing.agent_definitions_v2 import UNIVERSAL_24_AGENTS
    from agents.master_architect.analyzers.first_principles_analyzer import FirstPrinciplesAnalyzer
    from conversation_tone_manager import ConversationToneManager, ConversationTone
    imports_available = True
except ImportError as e:
    imports_available = False
    import_error = str(e)


class ConversationStage(Enum):
    """8-step conversation workflow stages"""
    INITIAL_GREETING = 1
    PROBLEM_DISCOVERY = 2
    CONTEXT_GATHERING = 3
    GOAL_CLARIFICATION = 4
    CONSTRAINT_IDENTIFICATION = 5
    SUCCESS_CRITERIA = 6
    FIRST_PRINCIPLES_ANALYSIS = 7
    AGENT_MAPPING = 8


@dataclass
class UserRequirement:
    """Enhanced user requirement with emotional context"""
    raw_description: str
    problem_statement: str
    context: Dict[str, Any]
    goals: List[str]
    constraints: List[str]
    success_criteria: List[str]
    first_principles: Dict[str, Any]
    recommended_agents: List[str]
    confidence_score: float
    emotional_journey: List[Dict[str, Any]]  # Track emotional state throughout conversation
    tone_adaptations: List[Dict[str, Any]]   # Track tone changes


@dataclass
class EnhancedConversationState:
    """Enhanced conversation state with emotional intelligence"""
    stage: ConversationStage
    collected_data: Dict[str, Any]
    user_responses: List[str]
    clarification_needed: List[str]
    current_question: str
    progress: float
    emotional_state: Dict[str, Any]
    current_tone: ConversationTone
    conversation_flow: List[Dict[str, Any]]  # Track conversation flow
    user_engagement_level: float
    stress_indicators: List[str]


class EnhancedConversationalRequirementAnalyzer:
    """Enhanced 8-step conversational system with emotional intelligence and tone management"""
    
    def __init__(self):
        # Core components
        self.agent_factory = ADKAgentFactory() if imports_available else None
        self.first_principles_analyzer = FirstPrinciplesAnalyzer() if imports_available else None
        self.tone_manager = ConversationToneManager() if imports_available else None
        
        # Enhanced state tracking
        self.conversation_state = None
        self.conversation_history = []
        self.emotional_journey = []
        self.tone_adaptations = []
        
        # Enhanced workflow steps with emotional awareness
        self.workflow_steps = self._initialize_enhanced_workflow_steps()
        
        # Interactive elements
        self.conversation_momentum = 0.5
        self.user_satisfaction_score = 0.5
        self.clarification_requests = 0
        
    def _initialize_enhanced_workflow_steps(self) -> Dict[ConversationStage, Dict[str, Any]]:
        """Initialize enhanced workflow steps with tone-aware questions"""
        return {
            ConversationStage.INITIAL_GREETING: {
                "title": "Welcome & Initial Understanding",
                "core_purpose": "Establish rapport and understand initial problem",
                "emotional_goals": ["build_trust", "reduce_anxiety", "encourage_openness"],
                "questions": {
                    ConversationTone.FRIENDLY: [
                        "Hi there! I'm excited to help you find the perfect AI agent for your needs. What would you like to accomplish today?",
                        "Welcome! I'm here to make sure we find exactly the right solution for you. What challenge are you facing?"
                    ],
                    ConversationTone.PROFESSIONAL: [
                        "Good day. I'm here to assist you in identifying the optimal AI agent for your requirements. How may I help you today?",
                        "Welcome to our consultation. Please describe your primary objective or challenge."
                    ],
                    ConversationTone.EMPATHETIC: [
                        "Hello! I understand that finding the right solution can feel overwhelming. I'm here to guide you through this step by step. What's bringing you here today?",
                        "Welcome! I know you might have a lot on your mind. Let's work together to find the perfect solution. What would you like to accomplish?"
                    ]
                },
                "follow_ups": {
                    "clarification": [
                        "That's a great start! Can you tell me more about the specific challenges you're facing?",
                        "I'd love to understand this better. What does this look like in your day-to-day situation?",
                        "Help me picture this - what would an ideal solution accomplish for you?"
                    ],
                    "encouragement": [
                        "You're asking exactly the right questions!",
                        "That's a smart way to think about it.",
                        "I can see you've really thought this through."
                    ],
                    "validation": [
                        "That makes complete sense.",
                        "Many people face similar challenges.",
                        "You're definitely not alone in this."
                    ]
                },
                "tone_triggers": {
                    "uncertainty_indicators": ["not sure", "maybe", "think", "confused"],
                    "frustration_indicators": ["difficult", "hard", "stuck", "frustrated"],
                    "excitement_indicators": ["excited", "great", "amazing", "love"]
                }
            },
            
            ConversationStage.PROBLEM_DISCOVERY: {
                "title": "Deep Problem Understanding",
                "core_purpose": "Uncover root causes and problem depth",
                "emotional_goals": ["maintain_engagement", "build_understanding", "show_expertise"],
                "questions": {
                    ConversationTone.ANALYTICAL: [
                        "Let's analyze the core problem systematically. What do you believe is the fundamental root cause of this challenge?",
                        "To get to the heart of this issue, help me understand: what's really driving this problem?"
                    ],
                    ConversationTone.SUPPORTIVE: [
                        "I want to make sure I fully understand what you're dealing with. Can you walk me through what's at the root of this challenge?",
                        "Let's explore this together. What do you think is really causing this issue to persist?"
                    ],
                    ConversationTone.EMPATHETIC: [
                        "I can see this is important to you. Help me understand - what's the deeper issue that's making this so challenging?",
                        "I want to make sure I really get what you're going through. What's the core problem that keeps coming up?"
                    ]
                },
                "follow_ups": {
                    "deeper_exploration": [
                        "What happens when this problem occurs?",
                        "How does this ripple out to affect other areas?",
                        "What would change if this problem didn't exist?"
                    ],
                    "impact_assessment": [
                        "How is this affecting your team/organization?",
                        "What's the cost of not solving this?",
                        "Who else feels the impact of this problem?"
                    ],
                    "solution_history": [
                        "What approaches have you tried before?",
                        "What worked partially? What didn't work at all?",
                        "What would you do differently if you could start over?"
                    ]
                }
            },
            
            ConversationStage.CONTEXT_GATHERING: {
                "title": "Context & Environment Analysis",
                "core_purpose": "Understand the broader operational context",
                "emotional_goals": ["show_thoroughness", "build_confidence", "demonstrate_expertise"],
                "questions": {
                    ConversationTone.PROFESSIONAL: [
                        "To ensure we select the most appropriate solution, I need to understand your operational context. Can you describe your technical environment and organizational structure?",
                        "What's the broader context I should understand about your industry, team size, and current technology stack?"
                    ],
                    ConversationTone.FRIENDLY: [
                        "Great! Now I'd love to understand the environment this solution will work in. Tell me about your team, your current tools, and how you like to work.",
                        "Perfect! To make sure we get this right, help me understand your world - what's your setup like?"
                    ],
                    ConversationTone.ANALYTICAL: [
                        "Let's examine the environmental factors. What are the key components of your current system architecture and organizational constraints?",
                        "To optimize our approach, I need to analyze your operational parameters. What defines your working environment?"
                    ]
                },
                "follow_ups": {
                    "technical_details": [
                        "What tools and systems are you currently using?",
                        "How does information flow in your organization?",
                        "What technical constraints should I know about?"
                    ],
                    "organizational_context": [
                        "How does decision-making work in your organization?",
                        "Who would be involved in implementing this solution?",
                        "What's your organizational culture like when it comes to new technology?"
                    ],
                    "resource_assessment": [
                        "What resources do you have available for this?",
                        "What's your timeline looking like?",
                        "Are there budget considerations I should understand?"
                    ]
                }
            },
            
            ConversationStage.GOAL_CLARIFICATION: {
                "title": "Goal Definition & Prioritization",
                "core_purpose": "Define clear, measurable objectives",
                "emotional_goals": ["create_excitement", "build_momentum", "clarify_vision"],
                "questions": {
                    ConversationTone.ENCOURAGING: [
                        "This is exciting! Let's paint a picture of success. If we could wave a magic wand and solve this perfectly, what would that look like?",
                        "I love where this is going! Help me understand your ideal outcome - what would make you say 'Yes, that's exactly what we needed!'?"
                    ],
                    ConversationTone.ANALYTICAL: [
                        "Let's define your objectives with precision. What are your primary, secondary, and tertiary goals for this solution?",
                        "To ensure optimal alignment, I need to understand your goal hierarchy. What outcomes are most critical to your success?"
                    ],
                    ConversationTone.SUPPORTIVE: [
                        "You're doing great at thinking through this! Now let's get clear on what success looks like. What are your main goals?",
                        "I want to make sure we're heading in exactly the right direction. What would you most want to achieve?"
                    ]
                },
                "follow_ups": {
                    "vision_clarification": [
                        "What would this enable you to do that you can't do now?",
                        "How would this change your daily workflow?",
                        "What new opportunities would this create?"
                    ],
                    "priority_setting": [
                        "If you could only achieve one of these goals, which would it be?",
                        "What's most urgent vs. most important?",
                        "What would have the biggest impact on your success?"
                    ],
                    "success_metrics": [
                        "How will you know when you've achieved this?",
                        "What would you measure to track progress?",
                        "What would convince your stakeholders this was successful?"
                    ]
                }
            },
            
            ConversationStage.CONSTRAINT_IDENTIFICATION: {
                "title": "Constraints & Limitations",
                "core_purpose": "Identify boundaries and limitations",
                "emotional_goals": ["maintain_realism", "prevent_frustration", "build_trust"],
                "questions": {
                    ConversationTone.PROFESSIONAL: [
                        "To ensure our recommendation is viable, I need to understand your constraints. What limitations must we work within?",
                        "What boundaries or restrictions should I consider when developing recommendations?"
                    ],
                    ConversationTone.EMPATHETIC: [
                        "I know constraints can be frustrating, but understanding them helps us find the best possible solution. What limitations are you working with?",
                        "Let's be realistic about any constraints so we can work around them effectively. What should I know about?"
                    ],
                    ConversationTone.SUPPORTIVE: [
                        "Every situation has its constraints, and that's okay! Understanding them helps us find creative solutions. What are your main limitations?",
                        "Let's map out any constraints so we can design around them. What boundaries do you need to stay within?"
                    ]
                },
                "follow_ups": {
                    "resource_constraints": [
                        "What budget parameters should I consider?",
                        "How much time do you have for implementation?",
                        "What team resources are available?"
                    ],
                    "technical_constraints": [
                        "Are there technical limitations I should know about?",
                        "What systems must this integrate with?",
                        "Are there performance requirements?"
                    ],
                    "organizational_constraints": [
                        "What compliance or regulatory requirements apply?",
                        "Are there organizational policies that affect this?",
                        "What approval processes are required?"
                    ]
                }
            },
            
            ConversationStage.SUCCESS_CRITERIA: {
                "title": "Success Metrics & Validation",
                "core_purpose": "Define measurable success criteria",
                "emotional_goals": ["build_confidence", "ensure_alignment", "create_accountability"],
                "questions": {
                    ConversationTone.ANALYTICAL: [
                        "Let's establish clear success metrics. How will you measure and validate the effectiveness of this solution?",
                        "What quantitative and qualitative indicators will demonstrate successful implementation?"
                    ],
                    ConversationTone.ENCOURAGING: [
                        "You're almost there! Now let's nail down exactly how we'll know this is working perfectly for you. What would success look like?",
                        "Excellent progress! Let's define what victory looks like. How will you measure success?"
                    ],
                    ConversationTone.PROFESSIONAL: [
                        "To ensure accountability and track progress, we need to define success criteria. What metrics will you use to evaluate this solution?",
                        "What benchmarks and key performance indicators will demonstrate successful outcomes?"
                    ]
                },
                "follow_ups": {
                    "measurement_methods": [
                        "How will you collect and track these metrics?",
                        "What tools will you use to measure success?",
                        "How often will you assess progress?"
                    ],
                    "stakeholder_validation": [
                        "Who needs to be convinced this is working?",
                        "What would make your stakeholders happy?",
                        "How will you communicate success to your team?"
                    ],
                    "timeline_expectations": [
                        "When do you expect to see initial results?",
                        "What's your timeline for full success?",
                        "Are there milestone markers along the way?"
                    ]
                }
            },
            
            ConversationStage.FIRST_PRINCIPLES_ANALYSIS: {
                "title": "First Principles Breakdown",
                "core_purpose": "Break down to fundamental components",
                "emotional_goals": ["demonstrate_expertise", "build_confidence", "ensure_thoroughness"],
                "questions": {
                    ConversationTone.ANALYTICAL: [
                        "Now let's break this down to first principles. At its most fundamental level, what problem are we solving and what capabilities do we need?",
                        "Let's analyze the core components. What are the essential building blocks required for your solution?"
                    ],
                    ConversationTone.ENCOURAGING: [
                        "You've provided amazing detail! Now let's distill this down to the essence. What's the fundamental challenge we're addressing?",
                        "Great work so far! Let's step back and look at the big picture. What's at the heart of what you need?"
                    ],
                    ConversationTone.SUPPORTIVE: [
                        "Let me help you see the forest for the trees. When we strip away all the complexity, what are we really trying to accomplish?",
                        "I want to make sure we're solving the right problem. At its core, what fundamental need are we addressing?"
                    ]
                },
                "follow_ups": {
                    "capability_mapping": [
                        "What fundamental capabilities does the solution need?",
                        "What core functions are absolutely essential?",
                        "What would happen if we removed any of these components?"
                    ],
                    "assumption_testing": [
                        "What assumptions are we making that might not be true?",
                        "What if we approached this completely differently?",
                        "What conventional wisdom should we question?"
                    ],
                    "essence_identification": [
                        "If you had to explain this to a child, what would you say?",
                        "What's the simplest way to describe what we're doing?",
                        "What's the one thing that absolutely must work?"
                    ]
                }
            },
            
            ConversationStage.AGENT_MAPPING: {
                "title": "Agent Recommendation & Mapping",
                "core_purpose": "Match requirements to optimal agents",
                "emotional_goals": ["create_excitement", "build_confidence", "ensure_satisfaction"],
                "questions": {
                    ConversationTone.ENCOURAGING: [
                        "Perfect! Based on everything you've shared, I'm excited to show you what I've found. I think you're going to love these recommendations!",
                        "This is the moment we've been building toward! I've analyzed your needs and I have some fantastic agent recommendations for you."
                    ],
                    ConversationTone.PROFESSIONAL: [
                        "Based on our comprehensive analysis, I can now provide you with data-driven agent recommendations that align with your requirements.",
                        "Having thoroughly analyzed your needs, I'm prepared to present optimized agent selections with detailed justification."
                    ],
                    ConversationTone.FRIENDLY: [
                        "Okay, this is exciting! I've been thinking through everything you've told me, and I think I've found some perfect matches for you.",
                        "Alright! Based on our conversation, I've got some really great agent recommendations that I think will work beautifully for your situation."
                    ]
                },
                "follow_ups": {
                    "recommendation_explanation": [
                        "Here's why this agent is perfect for your situation...",
                        "This recommendation addresses your core needs by...",
                        "The key capabilities that make this ideal are..."
                    ],
                    "alternative_options": [
                        "If you'd like to explore alternatives, here are other strong options...",
                        "For different scenarios, you might also consider...",
                        "Depending on your priorities, these alternatives might work..."
                    ],
                    "implementation_guidance": [
                        "Here's how you could get started with this agent...",
                        "The implementation process would look like...",
                        "To make this successful, you'd want to..."
                    ]
                }
            }
        }
    
    async def start_conversation(self, initial_message: str = None) -> Dict[str, Any]:
        """Start enhanced conversation with emotional intelligence"""
        
        # Initialize tone manager if available
        if self.tone_manager:
            self.tone_manager.reset_conversation_state()
        
        # Create enhanced conversation state
        self.conversation_state = EnhancedConversationState(
            stage=ConversationStage.INITIAL_GREETING,
            collected_data={
                "initial_message": initial_message,
                "problem_statement": "",
                "context": {},
                "goals": [],
                "constraints": [],
                "success_criteria": [],
                "first_principles": {},
                "session_start": datetime.now().isoformat(),
                "emotional_journey": [],
                "tone_adaptations": []
            },
            user_responses=[],
            clarification_needed=[],
            current_question="",
            progress=0.0,
            emotional_state={},
            current_tone=ConversationTone.FRIENDLY,
            conversation_flow=[],
            user_engagement_level=0.5,
            stress_indicators=[]
        )
        
        self.conversation_history = []
        
        if initial_message:
            return await self.process_user_input(initial_message)
        else:
            return await self.get_next_question()
    
    async def process_user_input(self, user_input: str) -> Dict[str, Any]:
        """Enhanced user input processing with emotional intelligence"""
        if not self.conversation_state:
            return await self.start_conversation(user_input)
        
        # Analyze emotional state
        emotional_state = {}
        if self.tone_manager:
            emotional_state = await self.tone_manager.analyze_user_emotional_state(
                user_input, 
                [entry.get("user_input", "") for entry in self.conversation_history[-5:]]
            )
            
            # Track emotional journey
            self.emotional_journey.append({
                "timestamp": datetime.now().isoformat(),
                "stage": self.conversation_state.stage.name,
                "emotional_state": emotional_state,
                "user_input": user_input[:100] + "..." if len(user_input) > 100 else user_input
            })
        
        # Determine optimal tone
        optimal_tone = ConversationTone.FRIENDLY
        if self.tone_manager:
            optimal_tone = await self.tone_manager.determine_optimal_tone(
                user_input,
                {
                    "conversation_history": self.conversation_history,
                    "current_stage": self.conversation_state.stage,
                    "current_message": user_input
                }
            )
            
            # Track tone adaptations
            if optimal_tone != self.conversation_state.current_tone:
                self.tone_adaptations.append({
                    "timestamp": datetime.now().isoformat(),
                    "stage": self.conversation_state.stage.name,
                    "from_tone": self.conversation_state.current_tone.value,
                    "to_tone": optimal_tone.value,
                    "trigger": emotional_state.get("recommended_approach", "unknown")
                })
                self.conversation_state.current_tone = optimal_tone
        
        # Store user response with enhanced context
        self.conversation_state.user_responses.append(user_input)
        self.conversation_state.emotional_state = emotional_state
        
        # Enhanced conversation history
        self.conversation_history.append({
            "timestamp": datetime.now().isoformat(),
            "stage": self.conversation_state.stage.name,
            "user_input": user_input,
            "stage_title": self.workflow_steps[self.conversation_state.stage]["title"],
            "emotional_state": emotional_state,
            "tone_used": optimal_tone.value,
            "engagement_level": self._calculate_engagement_level(user_input),
            "stress_indicators": emotional_state.get("stress_indicators", [])
        })
        
        # Extract stage-specific information
        await self._extract_enhanced_stage_information(user_input, emotional_state)
        
        # Check if we need clarification or can advance
        if await self._enhanced_stage_complete():
            return await self._advance_to_next_stage()
        else:
            return await self._get_enhanced_clarification(optimal_tone)
    
    def _calculate_engagement_level(self, user_input: str) -> float:
        """Calculate user engagement level based on message characteristics"""
        engagement = 0.5  # Base level
        
        # Message length indicates engagement
        length_factor = min(len(user_input) / 200, 0.3)
        engagement += length_factor
        
        # Questions indicate engagement
        question_count = user_input.count("?")
        engagement += min(question_count * 0.1, 0.2)
        
        # Specific details indicate engagement
        detail_indicators = ["because", "specifically", "for example", "such as", "like", "including"]
        detail_count = sum(1 for indicator in detail_indicators if indicator in user_input.lower())
        engagement += min(detail_count * 0.05, 0.2)
        
        # Emotional expressions indicate engagement
        emotion_indicators = ["excited", "frustrated", "concerned", "interested", "hoping", "worried"]
        emotion_count = sum(1 for indicator in emotion_indicators if indicator in user_input.lower())
        engagement += min(emotion_count * 0.1, 0.2)
        
        return min(engagement, 1.0)
    
    async def _extract_enhanced_stage_information(self, user_input: str, emotional_state: Dict[str, Any]):
        """Enhanced information extraction with emotional context"""
        stage = self.conversation_state.stage
        
        # Base extraction (same as original)
        if stage == ConversationStage.INITIAL_GREETING:
            self.conversation_state.collected_data["initial_problem"] = user_input
            
        elif stage == ConversationStage.PROBLEM_DISCOVERY:
            if "root_cause" not in self.conversation_state.collected_data:
                self.conversation_state.collected_data["root_cause"] = user_input
            else:
                self.conversation_state.collected_data["problem_details"] = user_input
                
        elif stage == ConversationStage.CONTEXT_GATHERING:
            self.conversation_state.collected_data["context"].update({
                "environment": user_input,
                "extracted_at": datetime.now().isoformat()
            })
            
        elif stage == ConversationStage.GOAL_CLARIFICATION:
            goals = self._extract_goals_from_text(user_input)
            self.conversation_state.collected_data["goals"].extend(goals)
            
        elif stage == ConversationStage.CONSTRAINT_IDENTIFICATION:
            constraints = self._extract_constraints_from_text(user_input)
            self.conversation_state.collected_data["constraints"].extend(constraints)
            
        elif stage == ConversationStage.SUCCESS_CRITERIA:
            criteria = self._extract_success_criteria_from_text(user_input)
            self.conversation_state.collected_data["success_criteria"].extend(criteria)
            
        elif stage == ConversationStage.FIRST_PRINCIPLES_ANALYSIS:
            self.conversation_state.collected_data["first_principles"].update(
                await self._perform_enhanced_first_principles_analysis(user_input, emotional_state)
            )
        
        # Enhanced extraction - add emotional context
        self.conversation_state.collected_data["emotional_journey"] = self.emotional_journey
        self.conversation_state.collected_data["tone_adaptations"] = self.tone_adaptations
        
        # Track stress indicators
        if emotional_state.get("stress_level", 0) > 0.5:
            self.conversation_state.stress_indicators.append({
                "stage": stage.name,
                "level": emotional_state["stress_level"],
                "indicators": emotional_state.get("stress_indicators", [])
            })
    
    async def _perform_enhanced_first_principles_analysis(self, user_input: str, 
                                                        emotional_state: Dict[str, Any]) -> Dict[str, Any]:
        """Enhanced first principles analysis incorporating emotional context"""
        
        # Base analysis
        analysis = {
            "core_problem": "",
            "fundamental_needs": [],
            "basic_capabilities": [],
            "assumptions_identified": [],
            "alternative_approaches": [],
            "emotional_considerations": {}
        }
        
        # Collect all conversation data
        all_data = " ".join([
            self.conversation_state.collected_data.get("initial_problem", ""),
            self.conversation_state.collected_data.get("root_cause", ""),
            " ".join(self.conversation_state.collected_data.get("goals", [])),
            user_input
        ])
        
        # Core problem identification
        analysis["core_problem"] = self._identify_core_problem(all_data)
        analysis["fundamental_needs"] = self._identify_fundamental_needs(all_data)
        analysis["basic_capabilities"] = self._identify_required_capabilities(all_data)
        
        # Enhanced: Emotional considerations
        if emotional_state:
            analysis["emotional_considerations"] = {
                "user_stress_level": emotional_state.get("stress_level", 0.0),
                "dominant_emotion": emotional_state.get("dominant_emotion", "neutral"),
                "engagement_level": self.conversation_state.user_engagement_level,
                "trust_building_required": emotional_state.get("stress_level", 0.0) > 0.5,
                "support_level_needed": self._determine_support_level(emotional_state),
                "communication_preferences": self._infer_communication_preferences()
            }
        
        return analysis
    
    def _determine_support_level(self, emotional_state: Dict[str, Any]) -> str:
        """Determine level of support needed based on emotional state"""
        stress_level = emotional_state.get("stress_level", 0.0)
        dominant_emotion = emotional_state.get("dominant_emotion", "neutral")
        
        if stress_level > 0.7 or dominant_emotion in ["frustrated", "anxious"]:
            return "high_support"
        elif stress_level > 0.4 or dominant_emotion in ["confused", "uncertain"]:
            return "medium_support"
        elif dominant_emotion in ["excited", "confident"]:
            return "collaborative"
        else:
            return "standard"
    
    def _infer_communication_preferences(self) -> Dict[str, Any]:
        """Infer user communication preferences from conversation"""
        preferences = {
            "formality": "medium",
            "detail_level": "medium",
            "pace": "normal",
            "encouragement_needed": False
        }
        
        # Analyze tone adaptations
        if self.tone_adaptations:
            formal_adaptations = sum(1 for adapt in self.tone_adaptations 
                                   if adapt["to_tone"] in ["professional", "analytical"])
            if formal_adaptations > len(self.tone_adaptations) / 2:
                preferences["formality"] = "high"
        
        # Analyze engagement levels
        avg_engagement = sum(entry.get("engagement_level", 0.5) 
                           for entry in self.conversation_history) / max(len(self.conversation_history), 1)
        
        if avg_engagement < 0.4:
            preferences["encouragement_needed"] = True
        
        return preferences
    
    async def _enhanced_stage_complete(self) -> bool:
        """Enhanced stage completion logic with emotional intelligence"""
        
        # Base completion logic
        stage = self.conversation_state.stage
        responses = len(self.conversation_state.user_responses)
        
        min_responses = {
            ConversationStage.INITIAL_GREETING: 1,
            ConversationStage.PROBLEM_DISCOVERY: 2,
            ConversationStage.CONTEXT_GATHERING: 2,
            ConversationStage.GOAL_CLARIFICATION: 1,
            ConversationStage.CONSTRAINT_IDENTIFICATION: 1,
            ConversationStage.SUCCESS_CRITERIA: 1,
            ConversationStage.FIRST_PRINCIPLES_ANALYSIS: 1,
            ConversationStage.AGENT_MAPPING: 1
        }
        
        basic_complete = responses >= min_responses.get(stage, 1)
        
        # Enhanced completion logic
        if not basic_complete:
            return False
        
        # Check emotional readiness
        if self.conversation_state.emotional_state.get("stress_level", 0.0) > 0.8:
            # High stress - may need more support before advancing
            return self.clarification_requests > 2
        
        # Check engagement level
        if self.conversation_state.user_engagement_level < 0.3:
            # Low engagement - may need re-engagement before advancing
            return responses >= min_responses.get(stage, 1) + 1
        
        return True
    
    async def _get_enhanced_clarification(self, optimal_tone: ConversationTone) -> Dict[str, Any]:
        """Enhanced clarification with tone-aware questions"""
        stage = self.conversation_state.stage
        step_data = self.workflow_steps[stage]
        
        # Select tone-appropriate questions
        tone_questions = step_data["questions"].get(optimal_tone, step_data["questions"][ConversationTone.FRIENDLY])
        
        # Select question based on response count
        if len(self.conversation_state.user_responses) < len(tone_questions):
            question_index = len(self.conversation_state.user_responses)
            question = tone_questions[question_index]
        else:
            # Use follow-up questions
            follow_up_category = self._select_follow_up_category(step_data)
            follow_ups = step_data["follow_ups"].get(follow_up_category, ["Can you tell me more about that?"])
            question = follow_ups[0]
        
        # Enhance question with emotional intelligence
        if self.tone_manager:
            question = await self.tone_manager.adapt_response_tone(
                question, 
                optimal_tone,
                self.conversation_state.emotional_state
            )
        
        self.conversation_state.current_question = question
        self.clarification_requests += 1
        
        return {
            "question": question,
            "stage": stage.name,
            "stage_title": step_data["title"],
            "progress": self.conversation_state.progress,
            "stage_number": stage.value,
            "total_stages": len(ConversationStage),
            "requires_clarification": True,
            "emotional_context": self.conversation_state.emotional_state,
            "current_tone": optimal_tone.value,
            "engagement_level": self.conversation_state.user_engagement_level,
            "conversation_flow": self.conversation_state.conversation_flow[-3:],  # Last 3 exchanges
            "support_level": self._determine_support_level(self.conversation_state.emotional_state)
        }
    
    def _select_follow_up_category(self, step_data: Dict[str, Any]) -> str:
        """Select appropriate follow-up category based on context"""
        
        # Default categories for each stage
        stage_defaults = {
            ConversationStage.INITIAL_GREETING: "clarification",
            ConversationStage.PROBLEM_DISCOVERY: "deeper_exploration",
            ConversationStage.CONTEXT_GATHERING: "technical_details",
            ConversationStage.GOAL_CLARIFICATION: "vision_clarification",
            ConversationStage.CONSTRAINT_IDENTIFICATION: "resource_constraints",
            ConversationStage.SUCCESS_CRITERIA: "measurement_methods",
            ConversationStage.FIRST_PRINCIPLES_ANALYSIS: "capability_mapping",
            ConversationStage.AGENT_MAPPING: "recommendation_explanation"
        }
        
        # Emotional state influences follow-up selection
        emotional_state = self.conversation_state.emotional_state
        
        if emotional_state.get("stress_level", 0.0) > 0.6:
            # High stress - use supportive follow-ups
            supportive_categories = ["validation", "encouragement", "reassurance"]
            for category in supportive_categories:
                if category in step_data.get("follow_ups", {}):
                    return category
        
        if emotional_state.get("dominant_emotion") == "confused":
            # Confusion - use clarification follow-ups
            clarification_categories = ["clarification", "vision_clarification", "deeper_exploration"]
            for category in clarification_categories:
                if category in step_data.get("follow_ups", {}):
                    return category
        
        # Use stage default
        default_category = stage_defaults.get(self.conversation_state.stage, "clarification")
        return default_category if default_category in step_data.get("follow_ups", {}) else list(step_data.get("follow_ups", {}).keys())[0]
    
    async def get_next_question(self) -> Dict[str, Any]:
        """Enhanced next question with tone awareness"""
        stage = self.conversation_state.stage
        step_data = self.workflow_steps[stage]
        
        # Determine optimal tone
        optimal_tone = ConversationTone.FRIENDLY
        if self.tone_manager:
            optimal_tone = await self.tone_manager.determine_optimal_tone(
                "",  # No user message yet
                {"conversation_stage": stage}
            )
        
        # Get tone-appropriate question
        tone_questions = step_data["questions"].get(optimal_tone, step_data["questions"][ConversationTone.FRIENDLY])
        question = tone_questions[0]
        
        # Enhance with emotional intelligence
        if self.tone_manager:
            question = await self.tone_manager.adapt_response_tone(question, optimal_tone)
        
        self.conversation_state.current_question = question
        self.conversation_state.current_tone = optimal_tone
        
        return {
            "question": question,
            "stage": stage.name,
            "stage_title": step_data["title"],
            "progress": (stage.value - 1) / len(ConversationStage) * 100,
            "stage_number": stage.value,
            "total_stages": len(ConversationStage),
            "requires_clarification": False,
            "current_tone": optimal_tone.value,
            "emotional_goals": step_data.get("emotional_goals", []),
            "core_purpose": step_data.get("core_purpose", ""),
            "conversation_tips": self._get_conversation_tips(stage)
        }
    
    def _get_conversation_tips(self, stage: ConversationStage) -> List[str]:
        """Get conversation tips for users based on current stage"""
        tips = {
            ConversationStage.INITIAL_GREETING: [
                "Be as specific as possible about your challenge",
                "Don't worry about technical details yet",
                "Focus on what you're trying to accomplish"
            ],
            ConversationStage.PROBLEM_DISCOVERY: [
                "Think about the root cause, not just symptoms",
                "Consider the broader impact of this problem",
                "Share what you've already tried"
            ],
            ConversationStage.CONTEXT_GATHERING: [
                "Describe your current tools and processes",
                "Mention team size and organizational structure",
                "Include any technical constraints"
            ],
            ConversationStage.GOAL_CLARIFICATION: [
                "Paint a picture of your ideal outcome",
                "Prioritize your goals if you have multiple",
                "Think about both short-term and long-term goals"
            ],
            ConversationStage.CONSTRAINT_IDENTIFICATION: [
                "Be honest about budget and timeline constraints",
                "Mention any compliance or regulatory requirements",
                "Consider organizational and technical limitations"
            ],
            ConversationStage.SUCCESS_CRITERIA: [
                "Think about measurable outcomes",
                "Consider both quantitative and qualitative measures",
                "Include stakeholder satisfaction criteria"
            ],
            ConversationStage.FIRST_PRINCIPLES_ANALYSIS: [
                "Think about the fundamental problem we're solving",
                "Consider what's absolutely essential vs. nice-to-have",
                "Question any assumptions you might be making"
            ],
            ConversationStage.AGENT_MAPPING: [
                "Ask questions about the recommendations",
                "Consider how each option fits your specific situation",
                "Think about implementation and next steps"
            ]
        }
        return tips.get(stage, [])
    
    # Include all the original helper methods for compatibility
    def _extract_goals_from_text(self, text: str) -> List[str]:
        """Extract goals from user text"""
        goal_keywords = ["want to", "need to", "goal is", "achieve", "accomplish", "solve"]
        goals = []
        
        for keyword in goal_keywords:
            if keyword in text.lower():
                parts = text.lower().split(keyword)
                if len(parts) > 1:
                    goal = parts[1].split('.')[0].strip()
                    if goal and len(goal) > 3:
                        goals.append(goal)
        
        if not goals:
            goals.append(text.strip())
        
        return goals
    
    def _extract_constraints_from_text(self, text: str) -> List[str]:
        """Extract constraints from user text"""
        constraint_keywords = ["can't", "cannot", "limited by", "constraint", "restriction", "must not", "only have"]
        constraints = []
        
        for keyword in constraint_keywords:
            if keyword in text.lower():
                parts = text.lower().split(keyword)
                if len(parts) > 1:
                    constraint = parts[1].split('.')[0].strip()
                    if constraint and len(constraint) > 3:
                        constraints.append(constraint)
        
        if not constraints and any(word in text.lower() for word in ["budget", "time", "resource", "team"]):
            constraints.append(text.strip())
        
        return constraints
    
    def _extract_success_criteria_from_text(self, text: str) -> List[str]:
        """Extract success criteria from user text"""
        success_keywords = ["success", "measure", "metric", "indicator", "know when", "complete when"]
        criteria = []
        
        for keyword in success_keywords:
            if keyword in text.lower():
                parts = text.lower().split(keyword)
                if len(parts) > 1:
                    criterion = parts[1].split('.')[0].strip()
                    if criterion and len(criterion) > 3:
                        criteria.append(criterion)
        
        if not criteria:
            criteria.append(text.strip())
        
        return criteria
    
    def _identify_core_problem(self, text: str) -> str:
        """Identify the core problem using first principles"""
        if "data" in text.lower() and "analyz" in text.lower():
            return "Data analysis and insights generation"
        elif "plan" in text.lower() or "strategy" in text.lower():
            return "Strategic planning and goal setting"
        elif "automate" in text.lower() or "process" in text.lower():
            return "Process automation and efficiency"
        elif "decision" in text.lower():
            return "Decision support and recommendations"
        elif "monitor" in text.lower() or "track" in text.lower():
            return "Monitoring and observability"
        else:
            return "General problem solving and optimization"
    
    def _identify_fundamental_needs(self, text: str) -> List[str]:
        """Identify fundamental needs from the text"""
        needs = []
        
        need_patterns = {
            "information processing": ["process", "analyze", "understand", "interpret"],
            "decision making": ["decide", "choose", "recommend", "suggest"],
            "planning": ["plan", "strategy", "roadmap", "schedule"],
            "automation": ["automate", "streamline", "optimize", "improve"],
            "monitoring": ["monitor", "track", "observe", "measure"],
            "communication": ["communicate", "interface", "interact", "respond"]
        }
        
        for need, keywords in need_patterns.items():
            if any(keyword in text.lower() for keyword in keywords):
                needs.append(need)
        
        return needs
    
    def _identify_required_capabilities(self, text: str) -> List[str]:
        """Identify required capabilities"""
        capabilities = []
        
        capability_patterns = {
            "data retrieval": ["data", "information", "collect", "gather"],
            "analysis": ["analyze", "evaluate", "assess", "examine"],
            "reasoning": ["think", "reason", "logic", "conclude"],
            "planning": ["plan", "organize", "structure", "design"],
            "execution": ["execute", "implement", "run", "perform"],
            "monitoring": ["monitor", "watch", "track", "observe"],
            "optimization": ["optimize", "improve", "enhance", "boost"]
        }
        
        for capability, keywords in capability_patterns.items():
            if any(keyword in text.lower() for keyword in keywords):
                capabilities.append(capability)
        
        return capabilities
    
    async def _advance_to_next_stage(self) -> Dict[str, Any]:
        """Enhanced stage advancement with emotional intelligence"""
        current_stage = self.conversation_state.stage
        stage_values = list(ConversationStage)
        current_index = stage_values.index(current_stage)
        
        if current_index < len(stage_values) - 1:
            # Move to next stage
            next_stage = stage_values[current_index + 1]
            self.conversation_state.stage = next_stage
            self.conversation_state.user_responses = []  # Reset for new stage
            self.conversation_state.progress = (current_index + 1) / len(stage_values) * 100
            
            # Track stage transition
            self.conversation_state.conversation_flow.append({
                "timestamp": datetime.now().isoformat(),
                "from_stage": current_stage.name,
                "to_stage": next_stage.name,
                "emotional_state": self.conversation_state.emotional_state,
                "engagement_level": self.conversation_state.user_engagement_level
            })
            
            if next_stage == ConversationStage.AGENT_MAPPING:
                return await self._perform_enhanced_agent_mapping()
            else:
                return await self.get_next_question()
        else:
            # Conversation complete
            return await self._complete_enhanced_conversation()
    
    async def _perform_enhanced_agent_mapping(self) -> Dict[str, Any]:
        """Enhanced agent mapping with emotional intelligence"""
        
        # Perform base agent mapping
        collected_data = self.conversation_state.collected_data
        
        # Get all data for analysis
        all_text = " ".join([
            collected_data.get("initial_problem", ""),
            collected_data.get("root_cause", ""),
            " ".join(collected_data.get("goals", [])),
            " ".join(collected_data.get("constraints", [])),
            " ".join(collected_data.get("success_criteria", []))
        ]).lower()
        
        # Enhanced agent mapping with emotional context
        agent_mappings = {
            "Goal Planner Agent": {
                "keywords": ["plan", "strategy", "goal", "roadmap", "milestone", "timeline"],
                "emotional_fit": ["confident", "excited", "analytical"],
                "support_level": "collaborative"
            },
            "Reasoning Engine Agent": {
                "keywords": ["analyze", "logic", "reasoning", "think", "conclude", "hypothesis"],
                "emotional_fit": ["analytical", "confused", "uncertain"],
                "support_level": "medium_support"
            },
            "Memory & Recall Agent": {
                "keywords": ["remember", "store", "recall", "knowledge", "information", "data"],
                "emotional_fit": ["neutral", "analytical"],
                "support_level": "standard"
            },
            "Critical Evaluation Agent": {
                "keywords": ["evaluate", "assess", "quality", "review", "validate", "critique"],
                "emotional_fit": ["analytical", "uncertain", "confident"],
                "support_level": "collaborative"
            },
            "Adaptive Learning Agent": {
                "keywords": ["learn", "adapt", "improve", "feedback", "adjust", "evolve"],
                "emotional_fit": ["excited", "curious", "uncertain"],
                "support_level": "high_support"
            },
            "Debugging & Diagnostics Agent": {
                "keywords": ["debug", "diagnose", "error", "problem", "issue", "troubleshoot"],
                "emotional_fit": ["frustrated", "analytical", "urgent"],
                "support_level": "high_support"
            },
            "Abstraction & Simplification Agent": {
                "keywords": ["simplify", "explain", "abstract", "clarify", "understand"],
                "emotional_fit": ["confused", "overwhelmed", "uncertain"],
                "support_level": "high_support"
            },
            "Task Executor Agent": {
                "keywords": ["execute", "run", "perform", "implement", "do", "action"],
                "emotional_fit": ["confident", "urgent", "excited"],
                "support_level": "standard"
            },
            "Observability & Monitoring Agent": {
                "keywords": ["monitor", "observe", "track", "watch", "measure", "alert"],
                "emotional_fit": ["analytical", "concerned", "proactive"],
                "support_level": "collaborative"
            },
            "Security & Compliance Agent": {
                "keywords": ["secure", "compliance", "policy", "audit", "permission", "access"],
                "emotional_fit": ["concerned", "analytical", "responsible"],
                "support_level": "medium_support"
            },
            "Interaction Manager Agent": {
                "keywords": ["interact", "interface", "communicate", "chat", "respond", "dialogue"],
                "emotional_fit": ["social", "frustrated", "confused"],
                "support_level": "high_support"
            },
            "Report Generation Agent": {
                "keywords": ["report", "document", "summary", "generate", "export", "publish"],
                "emotional_fit": ["analytical", "systematic", "confident"],
                "support_level": "standard"
            },
            "Workflow Orchestration Agent": {
                "keywords": ["workflow", "orchestrate", "coordinate", "manage", "sequence"],
                "emotional_fit": ["analytical", "systematic", "confident"],
                "support_level": "collaborative"
            },
            "Data Retrieval Specialist Agent": {
                "keywords": ["data", "retrieve", "collect", "gather", "fetch", "query"],
                "emotional_fit": ["analytical", "systematic", "neutral"],
                "support_level": "standard"
            },
            "Decision Support Agent": {
                "keywords": ["decision", "recommend", "suggest", "advice", "choice", "option"],
                "emotional_fit": ["uncertain", "analytical", "confused"],
                "support_level": "medium_support"
            },
            "Quality Assurance Agent": {
                "keywords": ["quality", "test", "validate", "verify", "check", "ensure"],
                "emotional_fit": ["analytical", "concerned", "responsible"],
                "support_level": "collaborative"
            },
            "User Profiling & Personalization Agent": {
                "keywords": ["user", "profile", "personalize", "customize", "preference"],
                "emotional_fit": ["social", "analytical", "excited"],
                "support_level": "collaborative"
            },
            "Scheduler & Habit Formation Agent": {
                "keywords": ["schedule", "time", "habit", "routine", "calendar", "appointment"],
                "emotional_fit": ["organized", "systematic", "stressed"],
                "support_level": "medium_support"
            },
            "AI Safety Enforcer Agent": {
                "keywords": ["safety", "ethical", "responsible", "guideline", "principle", "alignment"],
                "emotional_fit": ["concerned", "responsible", "analytical"],
                "support_level": "high_support"
            },
            "Ideation & Creative Thinking Agent": {
                "keywords": ["creative", "idea", "brainstorm", "innovative", "concept", "design"],
                "emotional_fit": ["excited", "creative", "inspired"],
                "support_level": "collaborative"
            },
            "Performance Optimization Agent": {
                "keywords": ["optimize", "performance", "efficiency", "speed", "improve", "enhance"],
                "emotional_fit": ["analytical", "concerned", "systematic"],
                "support_level": "collaborative"
            },
            "Real-Time Responsiveness Agent": {
                "keywords": ["realtime", "instant", "immediate", "live", "streaming", "responsive"],
                "emotional_fit": ["urgent", "excited", "impatient"],
                "support_level": "standard"
            },
            "Feedback Loop Manager Agent": {
                "keywords": ["feedback", "loop", "cycle", "iterate", "continuous", "improvement"],
                "emotional_fit": ["analytical", "systematic", "improvement-focused"],
                "support_level": "collaborative"
            },
            "Multi-Agent Collaboration Router": {
                "keywords": ["collaborate", "team", "multiple", "coordinate", "distribute", "route"],
                "emotional_fit": ["collaborative", "systematic", "complex"],
                "support_level": "medium_support"
            }
        }
        
        # Score agents with emotional context
        agent_scores = {}
        user_emotional_state = self.conversation_state.emotional_state
        dominant_emotion = user_emotional_state.get("dominant_emotion", "neutral")
        support_level_needed = self._determine_support_level(user_emotional_state)
        
        for agent_name, agent_data in agent_mappings.items():
            score = 0
            matches = []
            
            # Keyword matching
            for keyword in agent_data["keywords"]:
                if keyword in all_text:
                    score += 1
                    matches.append(keyword)
            
            # Emotional fit bonus
            if dominant_emotion in agent_data.get("emotional_fit", []):
                score += 2
                matches.append(f"emotion_fit: {dominant_emotion}")
            
            # Support level matching
            if agent_data.get("support_level") == support_level_needed:
                score += 1
                matches.append(f"support_level: {support_level_needed}")
            
            # Stress level consideration
            stress_level = user_emotional_state.get("stress_level", 0.0)
            if stress_level > 0.6:
                # Prefer agents with high support capability
                if agent_data.get("support_level") in ["high_support", "medium_support"]:
                    score += 1
                    matches.append("stress_support")
            
            if score > 0:
                agent_scores[agent_name] = {
                    "score": score,
                    "matches": matches,
                    "confidence": min(score / (len(agent_data["keywords"]) + 2), 1.0),
                    "emotional_fit": dominant_emotion in agent_data.get("emotional_fit", []),
                    "support_level": agent_data.get("support_level", "standard")
                }
        
        # Sort agents by score
        recommended_agents = sorted(agent_scores.items(), key=lambda x: x[1]["score"], reverse=True)[:3]
        
        # Create enhanced recommendation
        if recommended_agents:
            top_agent = recommended_agents[0]
            recommendations = {
                "primary_agent": {
                    "name": top_agent[0],
                    "confidence": top_agent[1]["confidence"],
                    "reasons": top_agent[1]["matches"],
                    "score": top_agent[1]["score"],
                    "emotional_fit": top_agent[1]["emotional_fit"],
                    "support_level": top_agent[1]["support_level"]
                },
                "alternative_agents": [
                    {
                        "name": agent[0],
                        "confidence": agent[1]["confidence"],
                        "reasons": agent[1]["matches"],
                        "score": agent[1]["score"],
                        "emotional_fit": agent[1]["emotional_fit"],
                        "support_level": agent[1]["support_level"]
                    } for agent in recommended_agents[1:]
                ],
                "analysis_summary": await self._generate_enhanced_analysis_summary(collected_data, recommended_agents, user_emotional_state),
                "emotional_considerations": {
                    "user_emotional_state": user_emotional_state,
                    "recommended_support_level": support_level_needed,
                    "conversation_effectiveness": self._calculate_conversation_effectiveness(),
                    "next_steps_guidance": self._generate_next_steps_guidance(top_agent[0], user_emotional_state)
                }
            }
        else:
            # Fallback recommendation with emotional consideration
            recommendations = {
                "primary_agent": {
                    "name": "Goal Planner Agent",
                    "confidence": 0.5,
                    "reasons": ["default recommendation for general planning"],
                    "score": 1,
                    "emotional_fit": True,
                    "support_level": "collaborative"
                },
                "alternative_agents": [],
                "analysis_summary": "Based on your requirements, I recommend starting with general planning and goal setting.",
                "emotional_considerations": {
                    "user_emotional_state": user_emotional_state,
                    "recommended_support_level": support_level_needed,
                    "conversation_effectiveness": self._calculate_conversation_effectiveness(),
                    "next_steps_guidance": "Let's start with basic planning and see how it feels."
                }
            }
        
        return {
            "stage": "AGENT_MAPPING",
            "stage_title": "Agent Recommendation",
            "recommendations": recommendations,
            "conversation_complete": True,
            "progress": 100,
            "collected_requirements": collected_data,
            "conversation_history": self.conversation_history,
            "emotional_journey": self.emotional_journey,
            "tone_adaptations": self.tone_adaptations,
            "conversation_analytics": {
                "total_duration": time.time() - datetime.fromisoformat(collected_data["session_start"]).timestamp(),
                "total_interactions": len(self.conversation_history),
                "avg_engagement": sum(entry.get("engagement_level", 0.5) for entry in self.conversation_history) / max(len(self.conversation_history), 1),
                "tone_changes": len(self.tone_adaptations),
                "stress_incidents": len(self.conversation_state.stress_indicators)
            }
        }
    
    async def _generate_enhanced_analysis_summary(self, collected_data: Dict, 
                                                recommended_agents: List, 
                                                emotional_state: Dict[str, Any]) -> str:
        """Generate enhanced analysis summary with emotional context"""
        
        goals = collected_data.get("goals", [])
        constraints = collected_data.get("constraints", [])
        
        summary = f"Based on our comprehensive 8-step analysis with emotional intelligence:\\n\\n"
        summary += f"🎯 Core Problem: {collected_data.get('first_principles', {}).get('core_problem', 'General optimization')}\\n"
        summary += f"📋 Goals: {len(goals)} identified\\n"
        summary += f"⚠️ Constraints: {len(constraints)} identified\\n"
        summary += f"🤖 Top Agent Match: {recommended_agents[0][0]} (confidence: {recommended_agents[0][1]['confidence']:.1%})\\n"
        
        # Add emotional context
        dominant_emotion = emotional_state.get("dominant_emotion", "neutral")
        stress_level = emotional_state.get("stress_level", 0.0)
        
        summary += f"\\n💭 Emotional Context:\\n"
        summary += f"• Dominant emotion: {dominant_emotion}\\n"
        summary += f"• Stress level: {stress_level:.1%}\\n"
        summary += f"• Support needed: {self._determine_support_level(emotional_state)}\\n"
        
        summary += f"\\n✨ Why this recommendation works:\\n"
        summary += f"This agent is perfect because it matches your requirements for: {', '.join(recommended_agents[0][1]['matches'][:3])}\\n"
        
        if recommended_agents[0][1]["emotional_fit"]:
            summary += f"Plus, it's designed to work well with users who are {dominant_emotion}, providing the right level of support and interaction style."
        
        return summary
    
    def _calculate_conversation_effectiveness(self) -> float:
        """Calculate overall conversation effectiveness"""
        if not self.conversation_history:
            return 0.5
        
        # Factors that contribute to effectiveness
        factors = []
        
        # Engagement trend
        engagement_levels = [entry.get("engagement_level", 0.5) for entry in self.conversation_history]
        avg_engagement = sum(engagement_levels) / len(engagement_levels)
        factors.append(avg_engagement)
        
        # Stress management
        stress_levels = [entry.get("emotional_state", {}).get("stress_level", 0.0) 
                        for entry in self.conversation_history]
        if stress_levels:
            # Effectiveness is higher if stress decreases over time
            initial_stress = stress_levels[0] if stress_levels else 0.0
            final_stress = stress_levels[-1] if stress_levels else 0.0
            stress_improvement = max(0, initial_stress - final_stress)
            factors.append(min(1.0, 0.5 + stress_improvement))
        else:
            factors.append(0.7)  # Neutral if no stress data
        
        # Tone adaptation effectiveness
        if self.tone_adaptations:
            # Effectiveness is higher with appropriate tone adaptations
            appropriate_adaptations = sum(1 for adapt in self.tone_adaptations 
                                        if "stress" in adapt.get("trigger", "").lower() or 
                                           "frustrated" in adapt.get("trigger", "").lower())
            adaptation_ratio = appropriate_adaptations / len(self.tone_adaptations)
            factors.append(adaptation_ratio)
        else:
            factors.append(0.6)  # Good if no adaptations needed
        
        # Conversation completion
        if self.conversation_state and self.conversation_state.stage == ConversationStage.AGENT_MAPPING:
            factors.append(1.0)  # Completed successfully
        else:
            factors.append(0.3)  # Incomplete
        
        return sum(factors) / len(factors)
    
    def _generate_next_steps_guidance(self, recommended_agent: str, emotional_state: Dict[str, Any]) -> str:
        """Generate personalized next steps guidance"""
        
        stress_level = emotional_state.get("stress_level", 0.0)
        dominant_emotion = emotional_state.get("dominant_emotion", "neutral")
        
        if stress_level > 0.6:
            return f"Take your time to review this recommendation. The {recommended_agent} is designed to provide gentle, supportive guidance. When you're ready, we can start with a simple test to see how it feels."
        
        elif dominant_emotion == "excited":
            return f"Great energy! The {recommended_agent} will match your enthusiasm. You can dive right in and start exploring its capabilities - it's designed for users who are ready to engage actively."
        
        elif dominant_emotion == "confused":
            return f"No worries about any confusion - the {recommended_agent} specializes in providing clear, step-by-step guidance. It will help clarify things as you go. Start with the basics and build from there."
        
        elif dominant_emotion == "uncertain":
            return f"The {recommended_agent} is perfect for when you're not completely sure about the path forward. It will help you explore options and build confidence in your decisions."
        
        else:
            return f"The {recommended_agent} is a great fit for your situation. You can start by exploring its core features and see how they align with your immediate needs."
    
    async def _complete_enhanced_conversation(self) -> Dict[str, Any]:
        """Complete conversation with enhanced analytics"""
        
        # Get conversation analytics from tone manager
        tone_analytics = {}
        if self.tone_manager:
            tone_analytics = self.tone_manager.get_conversation_analytics()
        
        return {
            "conversation_complete": True,
            "stage": "COMPLETED",
            "progress": 100,
            "requirements": self.conversation_state.collected_data,
            "conversation_history": self.conversation_history,
            "emotional_journey": self.emotional_journey,
            "tone_adaptations": self.tone_adaptations,
            "conversation_effectiveness": self._calculate_conversation_effectiveness(),
            "tone_analytics": tone_analytics,
            "next_steps": "Enhanced agent mapping and creation with emotional intelligence support",
            "session_summary": {
                "total_interactions": len(self.conversation_history),
                "emotional_adaptations": len(self.tone_adaptations),
                "stress_incidents": len(self.conversation_state.stress_indicators),
                "final_emotional_state": self.conversation_state.emotional_state,
                "recommendations_for_future": self._generate_future_recommendations()
            }
        }
    
    def _generate_future_recommendations(self) -> List[str]:
        """Generate recommendations for future conversations"""
        recommendations = []
        
        if len(self.tone_adaptations) > 3:
            recommendations.append("Consider more stable conversation approaches to reduce emotional volatility")
        
        if self.conversation_state.user_engagement_level < 0.4:
            recommendations.append("Implement more interactive elements to boost user engagement")
        
        if len(self.conversation_state.stress_indicators) > 0:
            recommendations.append("Focus on stress-reduction techniques in future interactions")
        
        effectiveness = self._calculate_conversation_effectiveness()
        if effectiveness < 0.6:
            recommendations.append("Review conversation flow to improve overall effectiveness")
        
        return recommendations


async def main():
    """Test the enhanced conversational requirement analyzer"""
    print("🧠 Testing Enhanced Conversational Requirement Analyzer")
    print("=" * 70)
    
    analyzer = EnhancedConversationalRequirementAnalyzer()
    
    # Test with emotional scenarios
    test_scenarios = [
        "I'm really frustrated because our current system keeps breaking down!",
        "I think we need some kind of planning tool but I'm not really sure what exactly...",
        "This is so exciting! We're launching a new product and need to track everything!",
        "I'm worried our team isn't going to be able to handle all the data analysis we need."
    ]
    
    for i, initial_message in enumerate(test_scenarios, 1):
        print(f"\\n🧪 Test Scenario {i}")
        print(f"Initial Message: '{initial_message}'")
        
        # Start conversation
        response = analyzer.start_conversation(initial_message)
        print(f"Agent Response: {response.get('question', 'No question')}")
        print(f"Emotional Context: {response.get('emotional_context', {})}")
        print(f"Current Tone: {response.get('current_tone', 'Unknown')}")
        
        # Simulate a few more exchanges
        follow_up_responses = [
            "Yes, that's exactly the problem we're facing.",
            "We're a team of about 20 people working with various databases.",
            "Our main goal is to make better decisions faster.",
            "Our main constraint is budget - we need something cost-effective.",
            "Success would mean reducing analysis time by 50%.",
            "At its core, we need to transform raw data into actionable insights.",
            "That sounds perfect for our needs!"
        ]
        
        for follow_up in follow_up_responses:
            response = analyzer.process_user_input(follow_up)
            if response.get("conversation_complete"):
                print(f"\\n✅ Conversation completed!")
                recommendations = response.get("recommendations", {})
                if recommendations:
                    primary = recommendations.get("primary_agent", {})
                    print(f"Recommended Agent: {primary.get('name', 'Unknown')}")
                    print(f"Confidence: {primary.get('confidence', 0):.1%}")
                    print(f"Emotional Fit: {primary.get('emotional_fit', False)}")
                break
            elif not response.get("requires_clarification", True):
                print(f"Next Stage: {response.get('stage_title', 'Unknown')}")
                print(f"Tone: {response.get('current_tone', 'Unknown')}")
        
        # Reset for next test
        analyzer = EnhancedConversationalRequirementAnalyzer()
        print(f"\\n---")
    
    print(f"\\n🎉 Enhanced Conversational Requirement Analyzer testing complete!")


if __name__ == "__main__":
    asyncio.run(main())
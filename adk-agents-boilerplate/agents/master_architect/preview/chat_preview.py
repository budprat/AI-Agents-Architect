"""Chat Preview System for Master Architect v2.0

This module creates lightweight preview agents during the planning phase,
allowing users to test agent behavior and personality before full implementation.
"""

import logging
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
import json

from agents.master_architect.models import AgentDesignSpec
from agents.master_architect.builders.instruction_builder import InstructionBuilder
from agents.master_architect.modules.specialized.mode_controller_module import ModeControllerModule

logger = logging.getLogger(__name__)


class PreviewAgent:
    """Lightweight agent for preview/testing during planning."""
    
    def __init__(self, 
                 agent_id: str,
                 instruction: str,
                 personality: Dict[str, Any],
                 capabilities: List[str],
                 modes: Optional[Dict[str, Any]] = None):
        self.agent_id = agent_id
        self.instruction = instruction
        self.personality = personality
        self.capabilities = capabilities
        self.modes = modes or {}
        self.conversation_history = []
        self.current_mode = "default"
        
        # Mode controller if agent has modes
        self.mode_controller = ModeControllerModule() if modes else None
        if self.mode_controller and modes:
            for mode_name, mode_config in modes.items():
                self.mode_controller.define_mode(mode_name, mode_config)
    
    async def process(self, user_input: str) -> str:
        """Process user input and generate response."""
        # Add to history
        self.conversation_history.append({
            "role": "user",
            "content": user_input,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        # Detect mode if applicable
        if self.mode_controller:
            detected_mode = self.mode_controller.detect_mode(user_input)
            if detected_mode != self.current_mode:
                self.current_mode = detected_mode
                logger.info(f"Preview agent switched to mode: {detected_mode}")
        
        # Generate response based on current configuration
        response = await self._generate_response(user_input)
        
        # Add to history
        self.conversation_history.append({
            "role": "assistant",
            "content": response,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        return response
    
    async def _generate_response(self, user_input: str) -> str:
        """Generate a response based on agent configuration."""
        # This is a simplified preview response generator
        # In production, this would use the actual LLM with the instruction
        
        # For demo purposes, generate contextual responses
        if "help" in user_input.lower() or "what can you" in user_input.lower():
            return self._generate_capabilities_response()
        
        if "example" in user_input.lower():
            return self._generate_example_response()
        
        if self.current_mode != "default":
            return self._generate_mode_specific_response(user_input)
        
        # Default response showing personality
        return self._generate_personality_response(user_input)
    
    def _generate_capabilities_response(self) -> str:
        """Generate response about capabilities."""
        response = "I can help you with:\n\n"
        for i, capability in enumerate(self.capabilities[:5], 1):
            response += f"{i}. {capability}\n"
        
        if len(self.capabilities) > 5:
            response += f"\n...and {len(self.capabilities) - 5} more capabilities."
        
        return response
    
    def _generate_example_response(self) -> str:
        """Generate an example response."""
        if not self.capabilities:
            return "I'm still being configured. Try asking me something specific!"
        
        capability = self.capabilities[0]
        return f"Here's an example of {capability}:\n\n[This would be a real example in the full implementation]"
    
    def _generate_mode_specific_response(self, user_input: str) -> str:
        """Generate response based on current mode."""
        mode_config = self.modes.get(self.current_mode, {})
        
        response = f"[{self.current_mode.upper()} MODE]\n\n"
        
        # Add mode-specific behavior
        if "output_style" in mode_config:
            style = mode_config["output_style"]
            response += f"Response style: {style.get('format', 'standard')}\n\n"
        
        response += f"Processing your request in {self.current_mode} mode..."
        
        return response
    
    def _generate_personality_response(self, user_input: str) -> str:
        """Generate response showing personality traits."""
        tone = self.personality.get("tone", "professional")
        traits = self.personality.get("traits", [])
        
        # Simple personality demonstration
        if tone == "friendly":
            return f"Happy to help! Let me assist you with that. 😊"
        elif tone == "tactical":
            return f"Here's a step-by-step approach:\n1. Analyze the request\n2. Generate solution\n3. Validate output"
        elif tone == "philosophical":
            return f"An interesting question that touches on deeper principles..."
        else:
            return f"I understand your request. Processing..."


class ChatPreview:
    """
    Manages chat-based agent previews during the planning phase.
    Creates lightweight agents for testing and refinement.
    """
    
    def __init__(self):
        self.instruction_builder = InstructionBuilder()
        self.active_previews: Dict[str, PreviewAgent] = {}
        self.preview_sessions: Dict[str, Dict[str, Any]] = {}
    
    async def create_preview(self,
                           design_spec: AgentDesignSpec,
                           discovered_requirements: Dict[str, Any],
                           special_modes: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Create a preview agent from current design specifications.
        
        Args:
            design_spec: Current agent design
            discovered_requirements: Discovered requirements
            special_modes: Optional special modes configuration
            
        Returns:
            Preview agent details and test interface
        """
        # Generate unique preview ID
        preview_id = f"preview_{uuid.uuid4().hex[:8]}"
        
        # Build instruction from current spec
        instruction = await self._build_preview_instruction(
            design_spec, 
            discovered_requirements
        )
        
        # Extract personality configuration
        personality = self._extract_personality(design_spec, discovered_requirements)
        
        # Get capabilities list
        capabilities = design_spec.core_tasks or []
        
        # Create preview agent
        preview_agent = PreviewAgent(
            agent_id=preview_id,
            instruction=instruction,
            personality=personality,
            capabilities=capabilities,
            modes=special_modes
        )
        
        # Store preview
        self.active_previews[preview_id] = preview_agent
        
        # Create session info
        session_info = {
            "preview_id": preview_id,
            "created_at": datetime.utcnow().isoformat(),
            "design_spec": design_spec.dict(),
            "test_count": 0,
            "feedback": []
        }
        self.preview_sessions[preview_id] = session_info
        
        # Generate test interface
        test_interface = {
            "id": preview_id,
            "test_url": f"/preview/{preview_id}/chat",  # Would be actual URL
            "config": {
                "name": design_spec.display_name or "Preview Agent",
                "personality": personality,
                "capabilities": len(capabilities),
                "modes": len(special_modes) if special_modes else 0
            },
            "status": "ready"
        }
        
        logger.info(f"Created preview agent: {preview_id}")
        
        return test_interface
    
    async def test_conversation(self, 
                              preview_id: str, 
                              user_input: str) -> Dict[str, Any]:
        """
        Process a test conversation with a preview agent.
        
        Args:
            preview_id: Preview agent ID
            user_input: User's test input
            
        Returns:
            Response and conversation state
        """
        preview_agent = self.active_previews.get(preview_id)
        if not preview_agent:
            return {
                "error": "Preview not found",
                "message": "This preview session has expired or doesn't exist"
            }
        
        # Process input
        try:
            response = await preview_agent.process(user_input)
            
            # Update session
            session = self.preview_sessions[preview_id]
            session["test_count"] += 1
            
            return {
                "response": response,
                "mode": preview_agent.current_mode,
                "conversation_length": len(preview_agent.conversation_history),
                "test_count": session["test_count"]
            }
            
        except Exception as e:
            logger.error(f"Error in preview conversation: {str(e)}")
            return {
                "error": "Processing error",
                "message": "An error occurred while processing your request"
            }
    
    async def update_preview(self,
                           preview_id: str,
                           updates: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update a preview agent with new configuration.
        
        Args:
            preview_id: Preview agent ID
            updates: Configuration updates
            
        Returns:
            Updated preview status
        """
        preview_agent = self.active_previews.get(preview_id)
        if not preview_agent:
            return {"error": "Preview not found"}
        
        # Apply updates
        if "instruction" in updates:
            preview_agent.instruction = updates["instruction"]
        
        if "personality" in updates:
            preview_agent.personality.update(updates["personality"])
        
        if "capabilities" in updates:
            preview_agent.capabilities = updates["capabilities"]
        
        if "modes" in updates:
            preview_agent.modes = updates["modes"]
            # Rebuild mode controller
            preview_agent.mode_controller = ModeControllerModule()
            for mode_name, mode_config in updates["modes"].items():
                preview_agent.mode_controller.define_mode(mode_name, mode_config)
        
        # Update session
        session = self.preview_sessions[preview_id]
        session["last_updated"] = datetime.utcnow().isoformat()
        
        return {
            "status": "updated",
            "preview_id": preview_id,
            "updates_applied": list(updates.keys())
        }
    
    def collect_feedback(self, 
                        preview_id: str, 
                        feedback: Dict[str, Any]) -> bool:
        """
        Collect user feedback on preview agent.
        
        Args:
            preview_id: Preview agent ID
            feedback: User feedback
            
        Returns:
            Success status
        """
        session = self.preview_sessions.get(preview_id)
        if not session:
            return False
        
        feedback_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "type": feedback.get("type", "general"),
            "content": feedback.get("content", ""),
            "rating": feedback.get("rating"),
            "suggestions": feedback.get("suggestions", [])
        }
        
        session["feedback"].append(feedback_entry)
        return True
    
    def get_preview_insights(self, preview_id: str) -> Dict[str, Any]:
        """
        Get insights from preview testing.
        
        Args:
            preview_id: Preview agent ID
            
        Returns:
            Testing insights and recommendations
        """
        session = self.preview_sessions.get(preview_id)
        preview_agent = self.active_previews.get(preview_id)
        
        if not session or not preview_agent:
            return {"error": "Preview not found"}
        
        insights = {
            "test_summary": {
                "total_tests": session["test_count"],
                "conversation_turns": len(preview_agent.conversation_history),
                "modes_used": self._get_modes_used(preview_agent),
                "feedback_count": len(session["feedback"])
            },
            "behavior_analysis": {
                "consistency": self._analyze_consistency(preview_agent),
                "mode_switching": self._analyze_mode_switching(preview_agent),
                "response_patterns": self._analyze_patterns(preview_agent)
            },
            "recommendations": self._generate_recommendations(session, preview_agent)
        }
        
        return insights
    
    def export_preview_config(self, preview_id: str) -> Dict[str, Any]:
        """
        Export preview configuration for final agent generation.
        
        Args:
            preview_id: Preview agent ID
            
        Returns:
            Refined configuration
        """
        preview_agent = self.active_previews.get(preview_id)
        session = self.preview_sessions.get(preview_id)
        
        if not preview_agent or not session:
            return {"error": "Preview not found"}
        
        # Export refined configuration
        config = {
            "instruction": preview_agent.instruction,
            "personality": preview_agent.personality,
            "capabilities": preview_agent.capabilities,
            "modes": preview_agent.modes,
            "tested": True,
            "test_insights": self.get_preview_insights(preview_id),
            "feedback_incorporated": len(session["feedback"]) > 0
        }
        
        return config
    
    # Private helper methods
    
    async def _build_preview_instruction(self,
                                       design_spec: AgentDesignSpec,
                                       requirements: Dict[str, Any]) -> str:
        """Build instruction for preview agent."""
        # Use the instruction builder to create a preview instruction
        # For now, create a simplified version
        
        instruction = f"""You are {design_spec.display_name or 'an AI assistant'}.

Purpose: {design_spec.purpose or 'To assist users with their requests'}

Domain: {design_spec.domain or 'General'}

Key Capabilities:
{chr(10).join(f'- {task}' for task in (design_spec.core_tasks or ['General assistance'])[:5])}

Personality: {design_spec.emotional_tone or 'professional'}

Always maintain consistency with your defined personality and capabilities."""
        
        # Add discovered requirements if any
        if requirements.get("identity"):
            instruction = requirements["identity"] + "\n\n" + instruction
        
        return instruction
    
    def _extract_personality(self, 
                           design_spec: AgentDesignSpec,
                           requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Extract personality configuration."""
        personality = {
            "tone": design_spec.emotional_tone or "professional",
            "traits": [],
            "anti_patterns": []
        }
        
        # Add from requirements
        if "cultural_elements" in requirements:
            personality["cultural_elements"] = requirements["cultural_elements"]
        
        # Extract traits from various sources
        if design_spec.ethical_guidelines:
            personality["traits"].extend([
                guideline for guideline in design_spec.ethical_guidelines
                if "trait" in guideline.lower()
            ])
        
        return personality
    
    def _get_modes_used(self, preview_agent: PreviewAgent) -> List[str]:
        """Get list of modes used during testing."""
        modes_used = {"default"}
        
        for entry in preview_agent.conversation_history:
            if entry["role"] == "assistant":
                # Check for mode indicators in responses
                for mode in preview_agent.modes:
                    if f"[{mode.upper()}" in entry["content"]:
                        modes_used.add(mode)
        
        return list(modes_used)
    
    def _analyze_consistency(self, preview_agent: PreviewAgent) -> str:
        """Analyze response consistency."""
        if len(preview_agent.conversation_history) < 4:
            return "Insufficient data"
        
        # Simple consistency check
        responses = [
            entry["content"] 
            for entry in preview_agent.conversation_history 
            if entry["role"] == "assistant"
        ]
        
        # Check for personality consistency
        tone_consistent = all(
            self._matches_tone(response, preview_agent.personality.get("tone", ""))
            for response in responses
        )
        
        return "Consistent" if tone_consistent else "Inconsistent"
    
    def _analyze_mode_switching(self, preview_agent: PreviewAgent) -> Dict[str, Any]:
        """Analyze mode switching behavior."""
        if not preview_agent.modes:
            return {"enabled": False}
        
        switches = []
        current_mode = "default"
        
        for entry in preview_agent.conversation_history:
            if entry["role"] == "assistant":
                # Detect mode from response
                for mode in preview_agent.modes:
                    if f"[{mode.upper()}" in entry["content"] and mode != current_mode:
                        switches.append({
                            "from": current_mode,
                            "to": mode,
                            "timestamp": entry["timestamp"]
                        })
                        current_mode = mode
                        break
        
        return {
            "enabled": True,
            "switch_count": len(switches),
            "switches": switches
        }
    
    def _analyze_patterns(self, preview_agent: PreviewAgent) -> List[str]:
        """Analyze response patterns."""
        patterns = []
        
        responses = [
            entry["content"] 
            for entry in preview_agent.conversation_history 
            if entry["role"] == "assistant"
        ]
        
        # Check for common patterns
        if any("step" in r.lower() for r in responses):
            patterns.append("Step-by-step responses")
        
        if any("?" in r for r in responses):
            patterns.append("Clarifying questions")
        
        if any(len(r) > 500 for r in responses):
            patterns.append("Detailed responses")
        
        return patterns
    
    def _generate_recommendations(self, 
                                session: Dict[str, Any],
                                preview_agent: PreviewAgent) -> List[str]:
        """Generate recommendations based on testing."""
        recommendations = []
        
        # Based on test count
        if session["test_count"] < 5:
            recommendations.append("Test more scenarios to ensure consistency")
        
        # Based on modes
        if preview_agent.modes and len(self._get_modes_used(preview_agent)) == 1:
            recommendations.append("Test different modes to verify switching behavior")
        
        # Based on feedback
        if not session["feedback"]:
            recommendations.append("Collect feedback to refine the agent")
        
        # Based on capabilities
        if len(preview_agent.capabilities) > 10:
            recommendations.append("Consider grouping capabilities for better organization")
        
        return recommendations
    
    def _matches_tone(self, response: str, tone: str) -> bool:
        """Check if response matches expected tone."""
        tone_indicators = {
            "friendly": ["!", "😊", "happy", "glad"],
            "professional": ["I understand", "Let me", "I'll"],
            "tactical": ["step", "1.", "approach", "method"],
            "philosophical": ["consider", "perspective", "deeper", "meaning"]
        }
        
        indicators = tone_indicators.get(tone, [])
        return any(indicator in response for indicator in indicators)
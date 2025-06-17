"""Mode Controller Module for Master Architect v2.0

This module enables agents to operate in different modes with distinct behaviors,
supporting context switching and mode-specific operations.
"""

import logging
from typing import Dict, Any, List, Optional, Set, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import re

logger = logging.getLogger(__name__)


class ModeTransitionType(str, Enum):
    """Types of mode transitions."""
    EXPLICIT = "explicit"  # User explicitly requests mode
    IMPLICIT = "implicit"  # System detects need for mode
    SCHEDULED = "scheduled"  # Time-based transition
    TRIGGERED = "triggered"  # Event-based transition


@dataclass
class ModeConfiguration:
    """Configuration for a specific operational mode."""
    name: str
    description: str
    trigger_patterns: List[str] = field(default_factory=list)
    trigger_keywords: Set[str] = field(default_factory=set)
    behavior_overrides: Dict[str, Any] = field(default_factory=dict)
    output_style: Dict[str, Any] = field(default_factory=dict)
    constraints: List[str] = field(default_factory=list)
    priority: int = 1  # Higher priority modes override lower ones
    entry_actions: List[str] = field(default_factory=list)
    exit_actions: List[str] = field(default_factory=list)
    allowed_transitions: Set[str] = field(default_factory=set)  # Empty means all allowed
    context_preservation: bool = True
    time_limit: Optional[int] = None  # Seconds, None means no limit


@dataclass
class ModeTransition:
    """Records a mode transition."""
    from_mode: str
    to_mode: str
    transition_type: ModeTransitionType
    timestamp: datetime
    trigger: str
    context_preserved: Dict[str, Any] = field(default_factory=dict)


class ModeContext:
    """Manages context for mode operations."""
    
    def __init__(self):
        self.mode_data: Dict[str, Dict[str, Any]] = {}
        self.shared_context: Dict[str, Any] = {}
        self.transition_history: List[ModeTransition] = []
    
    def save_mode_context(self, mode: str, data: Dict[str, Any]):
        """Save context for a specific mode."""
        if mode not in self.mode_data:
            self.mode_data[mode] = {}
        self.mode_data[mode].update(data)
    
    def get_mode_context(self, mode: str) -> Dict[str, Any]:
        """Get context for a specific mode."""
        return self.mode_data.get(mode, {})
    
    def preserve_context(self, from_mode: str, to_mode: str, preserve_keys: List[str]):
        """Preserve specific context during transition."""
        from_context = self.mode_data.get(from_mode, {})
        preserved = {key: from_context.get(key) for key in preserve_keys if key in from_context}
        
        if to_mode not in self.mode_data:
            self.mode_data[to_mode] = {}
        self.mode_data[to_mode].update(preserved)
        
        return preserved


class ModeControllerModule:
    """
    Advanced mode controller for multi-mode agent operations.
    Manages mode definitions, transitions, and context preservation.
    """
    
    def __init__(self):
        self.modes: Dict[str, ModeConfiguration] = {}
        self.current_mode: str = "default"
        self.mode_context = ModeContext()
        self.mode_stack: List[str] = ["default"]  # For nested modes
        self.transition_handlers: Dict[str, Callable] = {}
        
        # Default mode
        self._define_default_mode()
        
        # Common mode templates
        self.mode_templates = {
            "analytical": {
                "description": "Deep analysis and data-driven insights",
                "output_style": {"format": "structured", "detail": "high"},
                "behavior_overrides": {"reasoning": "explicit", "evidence": "required"}
            },
            "creative": {
                "description": "Creative and innovative responses",
                "output_style": {"format": "narrative", "style": "imaginative"},
                "behavior_overrides": {"constraints": "relaxed", "exploration": "encouraged"}
            },
            "educational": {
                "description": "Teaching and explanation mode",
                "output_style": {"format": "step-by-step", "examples": "included"},
                "behavior_overrides": {"complexity": "progressive", "verification": "frequent"}
            },
            "executive": {
                "description": "Concise executive summaries",
                "output_style": {"format": "bullet-points", "length": "brief"},
                "behavior_overrides": {"focus": "key-points", "detail": "minimal"}
            }
        }
    
    def define_mode(self, name: str, config: Dict[str, Any]) -> bool:
        """
        Define a new operational mode.
        
        Args:
            name: Mode name
            config: Mode configuration
            
        Returns:
            Success status
        """
        try:
            mode = ModeConfiguration(
                name=name,
                description=config.get("description", f"{name} mode"),
                trigger_patterns=config.get("triggers", []),
                trigger_keywords=set(config.get("keywords", [])),
                behavior_overrides=config.get("behaviors", {}),
                output_style=config.get("output_style", {}),
                constraints=config.get("constraints", []),
                priority=config.get("priority", 1),
                entry_actions=config.get("entry_actions", []),
                exit_actions=config.get("exit_actions", []),
                allowed_transitions=set(config.get("allowed_transitions", [])),
                context_preservation=config.get("preserve_context", True),
                time_limit=config.get("time_limit")
            )
            
            self.modes[name] = mode
            logger.info(f"Defined mode: {name}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to define mode {name}: {str(e)}")
            return False
    
    def define_mode_from_template(self, name: str, template: str, overrides: Dict[str, Any] = None) -> bool:
        """
        Define a mode from a template.
        
        Args:
            name: Mode name
            template: Template name
            overrides: Custom overrides
            
        Returns:
            Success status
        """
        if template not in self.mode_templates:
            logger.error(f"Template {template} not found")
            return False
        
        config = self.mode_templates[template].copy()
        if overrides:
            config.update(overrides)
        
        return self.define_mode(name, config)
    
    def detect_mode(self, input: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Detect which mode to activate based on input.
        
        Args:
            input: User input
            context: Optional context
            
        Returns:
            Detected mode name
        """
        input_lower = input.lower()
        context = context or {}
        
        # Check for explicit mode requests
        explicit_mode = self._check_explicit_mode_request(input_lower)
        if explicit_mode:
            return explicit_mode
        
        # Score each mode based on triggers
        mode_scores: Dict[str, float] = {}
        
        for mode_name, mode_config in self.modes.items():
            if mode_name == "default":
                continue
            
            score = 0.0
            
            # Check patterns
            for pattern in mode_config.trigger_patterns:
                if re.search(pattern, input_lower):
                    score += 2.0
            
            # Check keywords
            for keyword in mode_config.trigger_keywords:
                if keyword in input_lower:
                    score += 1.0
            
            # Context-based scoring
            if context:
                score += self._score_context_match(mode_config, context)
            
            # Apply priority multiplier
            score *= mode_config.priority
            
            if score > 0:
                mode_scores[mode_name] = score
        
        # Return highest scoring mode or default
        if mode_scores:
            best_mode = max(mode_scores.items(), key=lambda x: x[1])
            if best_mode[1] >= 1.0:  # Minimum threshold
                return best_mode[0]
        
        return "default"
    
    def switch_mode(self, 
                   new_mode: str, 
                   trigger: str = "manual",
                   preserve_context: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Switch to a new mode.
        
        Args:
            new_mode: Target mode name
            trigger: What triggered the switch
            preserve_context: Keys to preserve from current context
            
        Returns:
            Transition details
        """
        if new_mode not in self.modes:
            logger.warning(f"Mode {new_mode} not defined")
            return {"success": False, "error": "Mode not found"}
        
        old_mode = self.current_mode
        
        # Check if transition is allowed
        if not self._is_transition_allowed(old_mode, new_mode):
            return {"success": False, "error": "Transition not allowed"}
        
        # Execute exit actions for current mode
        if old_mode in self.modes:
            self._execute_exit_actions(old_mode)
        
        # Preserve context if needed
        preserved = {}
        if preserve_context and self.modes[new_mode].context_preservation:
            preserved = self.mode_context.preserve_context(old_mode, new_mode, preserve_context)
        
        # Record transition
        transition = ModeTransition(
            from_mode=old_mode,
            to_mode=new_mode,
            transition_type=ModeTransitionType.EXPLICIT if trigger == "manual" else ModeTransitionType.IMPLICIT,
            timestamp=datetime.utcnow(),
            trigger=trigger,
            context_preserved=preserved
        )
        self.mode_context.transition_history.append(transition)
        
        # Update current mode
        self.current_mode = new_mode
        self.mode_stack.append(new_mode)
        
        # Execute entry actions for new mode
        self._execute_entry_actions(new_mode)
        
        # Call transition handler if defined
        handler_key = f"{old_mode}_to_{new_mode}"
        if handler_key in self.transition_handlers:
            self.transition_handlers[handler_key](transition)
        
        logger.info(f"Mode switched from {old_mode} to {new_mode}")
        
        return {
            "success": True,
            "from_mode": old_mode,
            "to_mode": new_mode,
            "preserved_context": preserved,
            "timestamp": transition.timestamp.isoformat()
        }
    
    def get_current_mode_config(self) -> ModeConfiguration:
        """Get configuration for current mode."""
        return self.modes.get(self.current_mode, self.modes["default"])
    
    def get_mode_behavior(self, aspect: str) -> Any:
        """
        Get behavior override for current mode.
        
        Args:
            aspect: Behavior aspect to query
            
        Returns:
            Behavior value or None
        """
        config = self.get_current_mode_config()
        return config.behavior_overrides.get(aspect)
    
    def get_output_style(self) -> Dict[str, Any]:
        """Get output style for current mode."""
        config = self.get_current_mode_config()
        return config.output_style
    
    def apply_mode_constraints(self, output: str) -> str:
        """
        Apply mode-specific constraints to output.
        
        Args:
            output: Original output
            
        Returns:
            Constrained output
        """
        config = self.get_current_mode_config()
        
        for constraint in config.constraints:
            output = self._apply_constraint(output, constraint)
        
        return output
    
    def register_transition_handler(self, from_mode: str, to_mode: str, handler: Callable):
        """Register a handler for specific mode transitions."""
        key = f"{from_mode}_to_{to_mode}"
        self.transition_handlers[key] = handler
    
    def get_mode_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent mode transition history."""
        history = []
        
        for transition in self.mode_context.transition_history[-limit:]:
            history.append({
                "from": transition.from_mode,
                "to": transition.to_mode,
                "type": transition.transition_type.value,
                "timestamp": transition.timestamp.isoformat(),
                "trigger": transition.trigger
            })
        
        return history
    
    def push_mode(self, mode: str) -> bool:
        """Push a new mode onto the stack (for nested modes)."""
        if mode not in self.modes:
            return False
        
        self.mode_stack.append(mode)
        self.current_mode = mode
        self._execute_entry_actions(mode)
        return True
    
    def pop_mode(self) -> Optional[str]:
        """Pop current mode and return to previous."""
        if len(self.mode_stack) <= 1:
            return None
        
        old_mode = self.mode_stack.pop()
        self._execute_exit_actions(old_mode)
        
        self.current_mode = self.mode_stack[-1]
        self._execute_entry_actions(self.current_mode)
        
        return self.current_mode
    
    def create_mode_summary(self) -> Dict[str, Any]:
        """Create a summary of all defined modes."""
        summary = {
            "current_mode": self.current_mode,
            "mode_count": len(self.modes),
            "modes": {}
        }
        
        for name, config in self.modes.items():
            summary["modes"][name] = {
                "description": config.description,
                "priority": config.priority,
                "trigger_count": len(config.trigger_patterns) + len(config.trigger_keywords),
                "has_constraints": len(config.constraints) > 0,
                "allows_all_transitions": len(config.allowed_transitions) == 0
            }
        
        return summary
    
    # Private helper methods
    
    def _define_default_mode(self):
        """Define the default mode."""
        self.modes["default"] = ModeConfiguration(
            name="default",
            description="Standard operational mode",
            priority=0,
            context_preservation=True
        )
    
    def _check_explicit_mode_request(self, input_lower: str) -> Optional[str]:
        """Check for explicit mode switch requests."""
        patterns = [
            r"switch to (\w+) mode",
            r"activate (\w+) mode",
            r"enter (\w+) mode",
            r"use (\w+) mode"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, input_lower)
            if match:
                requested_mode = match.group(1)
                if requested_mode in self.modes:
                    return requested_mode
        
        return None
    
    def _score_context_match(self, mode_config: ModeConfiguration, context: Dict[str, Any]) -> float:
        """Score how well context matches mode requirements."""
        score = 0.0
        
        # Check for behavior matches
        for behavior, value in mode_config.behavior_overrides.items():
            if context.get(behavior) == value:
                score += 0.5
        
        # Check for output style matches
        for style, value in mode_config.output_style.items():
            if context.get(f"preferred_{style}") == value:
                score += 0.3
        
        return score
    
    def _is_transition_allowed(self, from_mode: str, to_mode: str) -> bool:
        """Check if transition is allowed."""
        if from_mode not in self.modes:
            return True  # Allow if current mode undefined
        
        config = self.modes[from_mode]
        
        # If allowed_transitions is empty, all transitions allowed
        if not config.allowed_transitions:
            return True
        
        return to_mode in config.allowed_transitions
    
    def _execute_entry_actions(self, mode: str):
        """Execute entry actions for a mode."""
        if mode not in self.modes:
            return
        
        config = self.modes[mode]
        for action in config.entry_actions:
            logger.info(f"Executing entry action for {mode}: {action}")
            # In a real implementation, these would trigger actual actions
    
    def _execute_exit_actions(self, mode: str):
        """Execute exit actions for a mode."""
        if mode not in self.modes:
            return
        
        config = self.modes[mode]
        for action in config.exit_actions:
            logger.info(f"Executing exit action for {mode}: {action}")
            # In a real implementation, these would trigger actual actions
    
    def _apply_constraint(self, output: str, constraint: str) -> str:
        """Apply a specific constraint to output."""
        constraint_lower = constraint.lower()
        
        # Length constraints
        if "max_length:" in constraint_lower:
            max_len = int(constraint.split(":")[1])
            if len(output) > max_len:
                output = output[:max_len-3] + "..."
        
        # Format constraints
        elif "no_emoji" in constraint_lower:
            # Remove emojis (simplified)
            output = re.sub(r'[^\x00-\x7F]+', '', output)
        
        elif "lowercase" in constraint_lower:
            output = output.lower()
        
        elif "no_urls" in constraint_lower:
            output = re.sub(r'https?://\S+', '[URL removed]', output)
        
        return output


class ModeSwitchCommand:
    """Helper class for parsing mode switch commands."""
    
    @staticmethod
    def parse(command: str) -> Optional[Dict[str, Any]]:
        """Parse a mode switch command."""
        patterns = {
            "switch": r"switch to (\w+)(?: mode)?(?: with context (.+))?",
            "activate": r"activate (\w+)(?: mode)?(?: preserving (.+))?",
            "enter": r"enter (\w+)(?: mode)?(?: keeping (.+))?"
        }
        
        command_lower = command.lower()
        
        for cmd_type, pattern in patterns.items():
            match = re.match(pattern, command_lower)
            if match:
                mode = match.group(1)
                context = match.group(2) if len(match.groups()) > 1 else None
                
                return {
                    "command": cmd_type,
                    "mode": mode,
                    "context": context.split(",") if context else []
                }
        
        return None
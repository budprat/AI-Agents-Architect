"""Conversational interface for Master Architect v2.0

This package provides a natural language conversational interface for the Master Architect,
making it accessible to users of all skill levels while maintaining the powerful agent
creation capabilities.

Key Components:
- ConversationOrchestrator: Main conversational interface
- ConversationalStateEngine: Maintains sacred continuity across conversations
- ClarificationEngine: Active clarification and ambiguity resolution
- ReasoningLoops: Incremental reasoning and validation
- PipelineOrchestrator: Structured multi-step pipeline control
"""

from .conversation_orchestrator import ConversationOrchestrator, ConversationMode
from .state_engine import ConversationalStateEngine
from .clarification_engine import ClarificationEngine
from .reasoning_loops import ReasoningLoops
from .pipeline_orchestrator import PipelineOrchestrator
from .conversation_bridge import ConversationBridge

__all__ = [
    "ConversationOrchestrator",
    "ConversationMode",
    "ConversationalStateEngine", 
    "ClarificationEngine",
    "ReasoningLoops",
    "PipelineOrchestrator",
    "ConversationBridge"
]
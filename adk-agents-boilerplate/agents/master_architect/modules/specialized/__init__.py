"""Specialized modules for advanced agent patterns."""

# Core specialized modules
from .mcp_module import MCPIntegrationModule
from .rag_module import RAGModule
from .streaming_module import StreamingModule
from .multimodal_module import MultiModalModule
from .code_execution_module import CodeExecutionModule
from .ethical_scaffolding_module import EthicalScaffoldingModule
from .emotional_intelligence_module import EmotionalIntelligenceModule
from .continuous_learning_module import ContinuousLearningModule
from .sacred_space_controller import SacredSpaceController
from .multi_agent_orchestration import MultiAgentOrchestration
from .meta_intelligence_layer import MetaIntelligenceLayer

# Meta modules
from .meta_modules import (
    AgentLifecycleModule,
    DynamicRoutingModule,
    ConsensusModule,
    AgentFactoryModule
)

# Registry of specialized modules for dynamic loading
SPECIALIZED_MODULES = {
    "mcp_integration": MCPIntegrationModule,
    "rag_module": RAGModule,
    "streaming_module": StreamingModule,
    "multimodal_module": MultiModalModule,
    "code_execution_module": CodeExecutionModule,
    "ethical_scaffolding": EthicalScaffoldingModule,
    "emotional_intelligence": EmotionalIntelligenceModule,
    "continuous_learning": ContinuousLearningModule,
    "sacred_space_controller": SacredSpaceController,
    "multi_agent_orchestration": MultiAgentOrchestration,
    "meta_intelligence_layer": MetaIntelligenceLayer
}

__all__ = [
    # Core modules
    "MCPIntegrationModule",
    "RAGModule",
    "StreamingModule",
    "MultiModalModule",
    "CodeExecutionModule",
    "EthicalScaffoldingModule",
    "EmotionalIntelligenceModule",
    "ContinuousLearningModule",
    "SacredSpaceController",
    "MultiAgentOrchestration",
    "MetaIntelligenceLayer",
    # Meta modules
    "AgentLifecycleModule",
    "DynamicRoutingModule",
    "ConsensusModule",
    "AgentFactoryModule",
    # Registry
    "SPECIALIZED_MODULES"
]
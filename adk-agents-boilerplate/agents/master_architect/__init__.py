"""Master Architect Agent - A meta-agent for building custom agents interactively."""

from .architect_core import MasterArchitectAgent
from .patterns.advanced_patterns import AdvancedPatternLibrary
# from .workflows.advanced_design_workflow import AdvancedDesignWorkflow, AdvancedDesignApproach  # Module doesn't exist
from .modules.specialized.meta_modules import (
    AgentLifecycleModule,
    DynamicRoutingModule, 
    ConsensusModule,
    AgentFactoryModule
)

__all__ = [
    "MasterArchitectAgent",
    "AdvancedPatternLibrary",
    # "AdvancedDesignWorkflow",  # Module doesn't exist
    # "AdvancedDesignApproach",  # Module doesn't exist
    "AgentLifecycleModule",
    "DynamicRoutingModule",
    "ConsensusModule",
    "AgentFactoryModule"
]
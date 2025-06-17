"""Master Architect Agent - A meta-agent for building custom agents interactively."""

# Delay imports to avoid circular dependencies
def get_master_architect_agent():
    from .architect_core import MasterArchitectAgent
    return MasterArchitectAgent

def get_advanced_pattern_library():
    from .patterns.advanced_patterns import AdvancedPatternLibrary
    return AdvancedPatternLibrary

def get_meta_modules():
    from .modules.specialized.meta_modules import (
        AgentLifecycleModule,
        DynamicRoutingModule, 
        ConsensusModule,
        AgentFactoryModule
    )
    return {
        "AgentLifecycleModule": AgentLifecycleModule,
        "DynamicRoutingModule": DynamicRoutingModule,
        "ConsensusModule": ConsensusModule,
        "AgentFactoryModule": AgentFactoryModule
    }

# Lazy loading to avoid circular imports
MasterArchitectAgent = None
AdvancedPatternLibrary = None
AgentLifecycleModule = None
DynamicRoutingModule = None
ConsensusModule = None
AgentFactoryModule = None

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
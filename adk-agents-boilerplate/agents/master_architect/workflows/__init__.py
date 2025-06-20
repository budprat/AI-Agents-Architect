"""Workflow implementations for Master Architect."""

# Optional imports with fallback
try:
    from .state_graph_workflow import StateGraphWorkflow
    from .state_graph_workflow import StateGraphWorkflow as DesignWorkflow
    LANGGRAPH_AVAILABLE = True
except ImportError:
    StateGraphWorkflow = None
    DesignWorkflow = None
    LANGGRAPH_AVAILABLE = False

try:
    from .first_principles_workflow import FirstPrinciplesWorkflow
except ImportError:
    FirstPrinciplesWorkflow = None

try:
    from .first_principles_workflow_v2 import FirstPrinciplesWorkflowV2
except ImportError:
    FirstPrinciplesWorkflowV2 = None

# Always available
try:
    from .research_workflow import DeepResearchPipeline, quick_research
except ImportError:
    # Fallback to simplified version
    from .research_workflow_simple import DeepResearchPipeline, quick_research

__all__ = [
    "DesignWorkflow", 
    "FirstPrinciplesWorkflow", 
    "FirstPrinciplesWorkflowV2",
    "StateGraphWorkflow",
    "DeepResearchPipeline",
    "quick_research",
    "LANGGRAPH_AVAILABLE"
]
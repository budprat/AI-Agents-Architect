"""Workflow implementations for Master Architect."""

from .state_graph_workflow import StateGraphWorkflow
from .state_graph_workflow import StateGraphWorkflow as DesignWorkflow
from .first_principles_workflow import FirstPrinciplesWorkflow
from .first_principles_workflow_v2 import FirstPrinciplesWorkflowV2

__all__ = [
    "DesignWorkflow", 
    "FirstPrinciplesWorkflow", 
    "FirstPrinciplesWorkflowV2",
    "StateGraphWorkflow"
]
"""Specialized modules for advanced agent capabilities."""

from typing import Dict, Type

from .mcp_module import MCPIntegrationModule
from .rag_module import RAGModule
from .streaming_module import StreamingModule
from .multimodal_module import MultiModalModule
from .code_execution_module import CodeExecutionModule

# Module registry
SPECIALIZED_MODULES: Dict[str, Type] = {
    "mcp_integration": MCPIntegrationModule,
    "rag_module": RAGModule,
    "streaming_module": StreamingModule,
    "multimodal_module": MultiModalModule,
    "code_execution_module": CodeExecutionModule,
}

__all__ = [
    "MCPIntegrationModule",
    "RAGModule",
    "StreamingModule",
    "MultiModalModule",
    "CodeExecutionModule",
    "SPECIALIZED_MODULES",
]
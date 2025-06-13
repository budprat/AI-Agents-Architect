"""ADK adapter for Master Architect Agent."""

from agents.master_architect.architect_core import MasterArchitectAgent
from agents.adk_adapter import ADKAdapter

# Create root agent for ADK
root_agent = ADKAdapter.create_root_agent(
    agent_class=MasterArchitectAgent,
    name="master_architect",
    description="A meta-agent that guides users through creating custom agents using an interactive 8-step design process",
    supports_concurrent=True
)

# Expose for ADK discovery
__all__ = ["root_agent"]
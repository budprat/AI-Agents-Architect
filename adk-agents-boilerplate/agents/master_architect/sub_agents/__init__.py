"""Specialized sub-agents for Master Architect V2.0"""

from agents.master_architect.sub_agents.base_sub_agent import BaseSubAgent
from agents.master_architect.sub_agents.domain_analyzer_v2 import DomainAnalyzerV2Agent
from agents.master_architect.sub_agents.domain_discovery_agent import DomainDiscoveryAgent
from agents.master_architect.sub_agents.ethics_guardian import EthicsGuardianAgent
from agents.master_architect.sub_agents.module_selector import ModuleSelectorAgent
from agents.master_architect.sub_agents.sub_agent_registry import SubAgentRegistry

__all__ = [
    'BaseSubAgent',
    'DomainAnalyzerV2Agent',
    'DomainDiscoveryAgent',
    'EthicsGuardianAgent',
    'ModuleSelectorAgent',
    'SubAgentRegistry'
]
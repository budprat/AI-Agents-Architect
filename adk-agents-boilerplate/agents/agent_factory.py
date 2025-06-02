from typing import Dict, Type, Optional
from .base_agent import BaseAgent
import logging

logger = logging.getLogger(__name__)


class AgentFactory:
    _agents: Dict[str, Type[BaseAgent]] = {}

    @classmethod
    def register(cls, name: str, agent_class: Type[BaseAgent]):
        if name in cls._agents:
            logger.warning(f"Agent '{name}' is already registered. Overwriting.")
        cls._agents[name] = agent_class
        logger.info(f"Registered agent: {name}")

    @classmethod
    def create(cls, name: str, **kwargs) -> Optional[BaseAgent]:
        if name not in cls._agents:
            logger.error(f"Agent '{name}' not found in registry")
            return None
        
        try:
            agent_class = cls._agents[name]
            return agent_class(**kwargs)
        except Exception as e:
            logger.error(f"Failed to create agent '{name}': {str(e)}")
            return None

    @classmethod
    def list_agents(cls) -> list:
        return list(cls._agents.keys())

    @classmethod
    def get_agent_class(cls, name: str) -> Optional[Type[BaseAgent]]:
        return cls._agents.get(name)
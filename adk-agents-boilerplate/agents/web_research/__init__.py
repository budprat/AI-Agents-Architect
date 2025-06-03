try:
    from web_research_agent import WebResearchAgent
except ImportError:
    from .web_research_agent import WebResearchAgent

__all__ = ["WebResearchAgent"]
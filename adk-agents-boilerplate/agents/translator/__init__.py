try:
    from translator_agent import TranslatorAgent
except ImportError:
    from .translator_agent import TranslatorAgent

__all__ = ["TranslatorAgent"]
# Use conditional import to support both ADK and standard loading
try:
    # When loaded as a module by ADK
    from agent import CalculatorAgent
except ImportError:
    # When loaded with package structure
    from .agent import CalculatorAgent

__all__ = ["CalculatorAgent"]
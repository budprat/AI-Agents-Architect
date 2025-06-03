# Use conditional import to support both ADK and standard loading
try:
    # When loaded as a module by ADK
    from calculator_agent import CalculatorAgent
except ImportError:
    # When loaded with package structure
    from .calculator_agent import CalculatorAgent

__all__ = ["CalculatorAgent"]
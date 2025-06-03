from typing import List, Dict, Any
import math
import re
import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from agents.base_agent import BaseAgent
from agents.agent_factory import AgentFactory


def calculate(expression: str) -> float:
    """
    Safely evaluate a mathematical expression.
    
    Args:
        expression: A mathematical expression to evaluate
        
    Returns:
        The result of the calculation
    """
    # Remove whitespace
    expression = expression.replace(" ", "")
    
    # Define allowed names
    allowed_names = {
        k: v for k, v in math.__dict__.items() if not k.startswith("__")
    }
    allowed_names.update({
        "abs": abs,
        "round": round,
        "min": min,
        "max": max,
    })
    
    # Validate expression contains only allowed characters
    if not re.match(r'^[0-9+\-*/().,\w\s]+$', expression):
        raise ValueError("Invalid characters in expression")
    
    try:
        # Evaluate the expression safely
        result = eval(expression, {"__builtins__": {}}, allowed_names)
        return float(result)
    except Exception as e:
        raise ValueError(f"Error evaluating expression: {str(e)}")


def format_number(number: float, decimals: int = 2) -> str:
    """
    Format a number with specified decimal places.
    
    Args:
        number: The number to format
        decimals: Number of decimal places
        
    Returns:
        Formatted number as string
    """
    if number == int(number):
        return str(int(number))
    return f"{number:.{decimals}f}"


class CalculatorAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(
            name="calculator",
            description="A mathematical calculator agent that can evaluate expressions",
            tools=[calculate, format_number],
            **kwargs
        )

    def get_default_instruction(self) -> str:
        return """You are a helpful calculator assistant. You can:
1. Evaluate mathematical expressions
2. Perform calculations with various mathematical functions
3. Format numbers for display

When given a calculation request:
- Use the calculate tool to evaluate the expression
- Format the result appropriately using format_number
- Explain the calculation if needed
- Handle errors gracefully

Available math functions: sin, cos, tan, sqrt, log, exp, pow, etc."""

    def get_capabilities(self) -> List[str]:
        return [
            "basic_arithmetic",
            "scientific_calculations",
            "mathematical_functions",
            "number_formatting",
            "expression_evaluation"
        ]

    async def _run_agent(self, message: str, context: Dict[str, Any], session_id: str) -> Dict[str, Any]:
        # Extract calculation history from context
        history = context.get("calculation_history", [])
        
        # Run the base agent
        result = await super()._run_agent(message, context, session_id)
        
        # Try to extract the calculated value from the response
        try:
            # Look for numbers in the response
            numbers = re.findall(r'-?\d+\.?\d*', result.get("message", ""))
            if numbers:
                last_result = float(numbers[-1])
                history.append({
                    "expression": message,
                    "result": last_result
                })
                
                # Keep only last 10 calculations
                history = history[-10:]
                
                result["context_update"] = {"calculation_history": history}
                result["data"]["last_result"] = last_result
                result["data"]["history"] = history
        except:
            pass
        
        return result


# Register the agent
AgentFactory.register("calculator", CalculatorAgent)
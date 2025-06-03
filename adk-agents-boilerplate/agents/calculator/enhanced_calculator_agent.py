"""
Enhanced calculator agent with DSPy optimization.
Demonstrates how to integrate DSPy optimization into a specific agent type.
"""

from typing import List, Dict, Any
import math
import re
import dspy
from datetime import datetime

from .calculator_agent import calculate, format_number
from ..enhanced_base_agent import EnhancedBaseAgent
from ..agent_factory import AgentFactory
from ...common.dspy_optimization import CalculatorModule, CalculatorSignature


class EnhancedCalculatorAgent(EnhancedBaseAgent):
    """Calculator agent with DSPy optimization capabilities."""
    
    def __init__(self, **kwargs):
        # Enhanced optimization config for calculator
        optimization_config = kwargs.get("optimization_config", {})
        optimization_config.update({
            "optimization_interval": 50,  # More frequent optimization for math
            "min_examples_for_optimization": 15,
            "optimization_method": "bootstrap"  # Good for mathematical reasoning
        })
        kwargs["optimization_config"] = optimization_config
        
        super().__init__(
            name="enhanced_calculator",
            description="An advanced mathematical calculator agent with self-optimizing prompts",
            tools=[calculate, format_number],
            **kwargs
        )
    
    def create_dspy_module(self) -> CalculatorModule:
        """Create the DSPy module for calculator operations."""
        return CalculatorModule()
    
    def get_agent_type(self) -> str:
        """Get the agent type for DSPy example creation."""
        return "calculator"
    
    def get_default_instruction(self) -> str:
        """Get default instruction, enhanced with DSPy optimizations if available."""
        base_instruction = """You are an advanced mathematical calculator assistant with optimized reasoning capabilities. You can:

1. Evaluate mathematical expressions with step-by-step reasoning
2. Perform calculations with various mathematical functions
3. Format numbers appropriately for display
4. Provide clear explanations of mathematical processes
5. Handle complex multi-step problems

Enhanced capabilities through optimization:
- Improved step-by-step breakdown of complex problems
- Better error handling and validation
- Context-aware calculations using previous results
- Adaptive explanation depth based on problem complexity

When given a calculation request:
- Break down complex problems into clear steps
- Use the calculate tool to evaluate expressions safely
- Format results appropriately using format_number
- Provide comprehensive explanations for complex calculations
- Reference previous calculations when relevant
- Handle edge cases and errors gracefully

Available functions: sin, cos, tan, sqrt, log, exp, pow, factorial, gcd, lcm, etc.
"""
        
        # Enhance with DSPy optimizations if available
        if self.optimization_result:
            from ..enhanced_base_agent import create_optimized_instruction
            return create_optimized_instruction(base_instruction, self.optimization_result)
        
        return base_instruction
    
    def get_capabilities(self) -> List[str]:
        return [
            "basic_arithmetic",
            "scientific_calculations", 
            "mathematical_functions",
            "number_formatting",
            "expression_evaluation",
            "step_by_step_reasoning",
            "context_aware_calculations",
            "error_recovery",
            "multi_step_problems"
        ]
    
    async def _run_agent(self, message: str, context: Dict[str, Any], session_id: str) -> Dict[str, Any]:
        """Enhanced agent execution with DSPy integration."""
        
        # Use DSPy module if available and optimized
        if self.dspy_module and self.optimization_result:
            try:
                # Prepare context string
                context_str = self._prepare_calculation_context(context)
                
                # Run through DSPy module for optimized reasoning
                dspy_result = self.dspy_module.forward(
                    problem=message,
                    context=context_str
                )
                
                # Extract structured response
                structured_result = {
                    "message": self._format_dspy_response(dspy_result),
                    "data": {
                        "calculation_steps": getattr(dspy_result, 'calculation', ''),
                        "explanation": getattr(dspy_result, 'explanation', ''),
                        "final_result": self._extract_numerical_result(dspy_result.result)
                    }
                }
                
                # Update context with calculation history
                self._update_calculation_context(structured_result, context)
                
                return structured_result
                
            except Exception as e:
                # Fallback to regular processing if DSPy fails
                logger.warning(f"DSPy processing failed, falling back to regular mode: {str(e)}")
        
        # Regular processing
        result = await super()._run_agent(message, context, session_id)
        
        # Enhance the result with better calculation tracking
        self._enhance_calculation_result(result, message, context)
        
        return result
    
    def _prepare_calculation_context(self, context: Dict[str, Any]) -> str:
        """Prepare calculation context for DSPy module."""
        context_parts = []
        
        # Add calculation history
        if "calculation_history" in context:
            history = context["calculation_history"][-5:]  # Last 5 calculations
            if history:
                context_parts.append("Recent calculations:")
                for calc in history:
                    context_parts.append(f"  {calc['expression']} = {calc['result']}")
        
        # Add user preferences
        if "preferred_precision" in context:
            context_parts.append(f"Preferred precision: {context['preferred_precision']} decimal places")
        
        # Add any mathematical constants or variables in context
        if "variables" in context:
            context_parts.append("Available variables:")
            for var, value in context["variables"].items():
                context_parts.append(f"  {var} = {value}")
        
        return "\n".join(context_parts)
    
    def _format_dspy_response(self, dspy_result) -> str:
        """Format DSPy response into a clear message."""
        parts = []
        
        # Add calculation steps if available
        if hasattr(dspy_result, 'calculation') and dspy_result.calculation:
            parts.append(f"Calculation steps:\n{dspy_result.calculation}")
        
        # Add final result
        if hasattr(dspy_result, 'result') and dspy_result.result:
            parts.append(f"Result: {dspy_result.result}")
        
        # Add explanation
        if hasattr(dspy_result, 'explanation') and dspy_result.explanation:
            parts.append(f"Explanation: {dspy_result.explanation}")
        
        return "\n\n".join(parts)
    
    def _extract_numerical_result(self, result_text: str) -> float:
        """Extract numerical result from text."""
        try:
            # Look for numbers in the result text
            numbers = re.findall(r'-?\d+\.?\d*(?:[eE][+-]?\d+)?', str(result_text))
            if numbers:
                return float(numbers[-1])
        except:
            pass
        return 0.0
    
    def _update_calculation_context(self, result: Dict[str, Any], context: Dict[str, Any]):
        """Update calculation context with new result."""
        if "data" in result and "final_result" in result["data"]:
            history = context.get("calculation_history", [])
            
            # Infer the expression from the result
            expression = self._infer_expression_from_result(result)
            
            history.append({
                "expression": expression,
                "result": result["data"]["final_result"],
                "timestamp": datetime.now().isoformat(),
                "explanation": result["data"].get("explanation", "")
            })
            
            # Keep only last 10 calculations
            history = history[-10:]
            
            result["context_update"] = {"calculation_history": history}
    
    def _infer_expression_from_result(self, result: Dict[str, Any]) -> str:
        """Infer the mathematical expression from the result."""
        # Try to extract expression from calculation steps
        calc_steps = result["data"].get("calculation_steps", "")
        
        # Look for expressions in the calculation steps
        expressions = re.findall(r'[^=\n]+=[^=\n]+', calc_steps)
        if expressions:
            return expressions[0].split('=')[0].strip()
        
        # Fallback to using the message content
        return "calculation"
    
    def _enhance_calculation_result(self, result: Dict[str, Any], message: str, context: Dict[str, Any]):
        """Enhance regular calculation results with additional metadata."""
        try:
            # Extract numbers from the response
            response_text = result.get("message", "")
            numbers = re.findall(r'-?\d+\.?\d*(?:[eE][+-]?\d+)?', response_text)
            
            if numbers:
                final_result = float(numbers[-1])
                
                # Add enhanced data
                if "data" not in result:
                    result["data"] = {}
                
                result["data"].update({
                    "final_result": final_result,
                    "input_expression": message,
                    "calculation_complexity": self._assess_complexity(message),
                    "precision_used": len(str(final_result).split('.')[-1]) if '.' in str(final_result) else 0
                })
                
                # Update context
                history = context.get("calculation_history", [])
                history.append({
                    "expression": message,
                    "result": final_result,
                    "timestamp": datetime.now().isoformat()
                })
                history = history[-10:]
                
                result["context_update"] = {"calculation_history": history}
        
        except Exception as e:
            # Don't fail the request if enhancement fails
            logger.warning(f"Failed to enhance calculation result: {str(e)}")
    
    def _assess_complexity(self, expression: str) -> str:
        """Assess the complexity of a mathematical expression."""
        expression = expression.lower()
        
        complex_functions = ['sin', 'cos', 'tan', 'log', 'exp', 'sqrt', 'pow']
        operators = ['+', '-', '*', '/', '(', ')']
        
        function_count = sum(1 for func in complex_functions if func in expression)
        operator_count = sum(1 for op in operators if op in expression)
        
        if function_count > 2 or operator_count > 5:
            return "high"
        elif function_count > 0 or operator_count > 2:
            return "medium"
        else:
            return "low"


# Example DSPy signature for advanced calculator operations
class AdvancedCalculatorSignature(dspy.Signature):
    """Advanced signature for complex mathematical operations."""
    problem = dspy.InputField(desc="Complex mathematical problem requiring multi-step solution")
    context = dspy.InputField(desc="Previous calculations, variables, and mathematical context")
    user_preferences = dspy.InputField(desc="User preferences for precision, units, and explanation detail")
    
    problem_analysis = dspy.OutputField(desc="Analysis of the problem structure and required approach")
    solution_steps = dspy.OutputField(desc="Detailed step-by-step solution process")
    calculations = dspy.OutputField(desc="Individual calculation steps with intermediate results")
    final_result = dspy.OutputField(desc="Final numerical result with appropriate precision")
    verification = dspy.OutputField(desc="Verification of the result through alternative method if applicable")
    explanation = dspy.OutputField(desc="Clear explanation of the mathematical concepts involved")


class AdvancedCalculatorModule(dspy.Module):
    """Advanced DSPy module for complex mathematical reasoning."""
    
    def __init__(self):
        super().__init__()
        self.analyze_problem = dspy.ChainOfThought(AdvancedCalculatorSignature)
    
    def forward(self, problem: str, context: str = "", user_preferences: str = "") -> dspy.Prediction:
        """Process complex mathematical problems with advanced reasoning."""
        return self.analyze_problem(
            problem=problem,
            context=context,
            user_preferences=user_preferences
        )


# Register the enhanced agent
AgentFactory.register("enhanced_calculator", EnhancedCalculatorAgent)
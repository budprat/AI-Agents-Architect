#!/usr/bin/env python3
"""
ADK-compatible Calculator Agent

This file exposes the calculator agent as 'root_agent' for Google ADK's api_server.
Uses hybrid approach to preserve advanced functionality while maintaining ADK compatibility.
Usage: adk api_server agents/
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, List
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from dotenv import load_dotenv

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

# Load environment variables
load_dotenv()

def _create_calculation_tool(advanced_agent):
    """Create calculation tool from advanced agent"""
    def calculate(expression: str) -> str:
        """Perform mathematical calculations"""
        try:
            # Import the calculate function from calculator_agent module
            from agents.calculator.calculator_agent import calculate as calc_function
            result = calc_function(expression)
            return f"The result is: {result}"
        except Exception as e:
            return f"Error during calculation: {str(e)}"
    
    return calculate

def _create_solver_tool(advanced_agent):
    """Create equation solver tool"""
    def solve_equation(equation: str) -> str:
        """Solve mathematical equations"""
        try:
            # For now, use the calculate function for solving
            from agents.calculator.calculator_agent import calculate
            result = calculate(equation)
            return f"Solution: {result}"
        except Exception as e:
            return f"Error solving equation: {str(e)}"
    
    return solve_equation

def _create_advanced_math_tool(advanced_agent):
    """Create advanced mathematical operations tool"""
    def advanced_math(operation: str, expression: str) -> str:
        """Perform advanced mathematical operations: matrix, complex, statistics, conversions"""
        try:
            import numpy as np
            import math
            
            if operation == "matrix":
                # Matrix operations
                try:
                    # Parse matrix from expression like "[[1,2],[3,4]]"
                    import ast
                    matrix = np.array(ast.literal_eval(expression))
                    
                    result = f"Matrix Analysis:\n"
                    result += f"Shape: {matrix.shape}\n"
                    
                    if matrix.shape[0] == matrix.shape[1]:
                        result += f"Determinant: {np.linalg.det(matrix):.4f}\n"
                        result += f"Trace: {np.trace(matrix):.4f}\n"
                        try:
                            eigenvalues = np.linalg.eigvals(matrix)
                            result += f"Eigenvalues: {eigenvalues}\n"
                        except:
                            pass
                    
                    result += f"Transpose:\n{matrix.T}\n"
                    result += f"Sum: {np.sum(matrix):.4f}\n"
                    result += f"Mean: {np.mean(matrix):.4f}\n"
                    
                    return result
                except Exception as e:
                    return f"Error in matrix operation: {str(e)}"
                    
            elif operation == "complex":
                # Complex number operations
                try:
                    # Parse complex number like "3+4j"
                    z = complex(expression.replace('i', 'j'))
                    
                    result = f"Complex Number Analysis:\n"
                    result += f"Number: {z}\n"
                    result += f"Real part: {z.real}\n"
                    result += f"Imaginary part: {z.imag}\n"
                    result += f"Magnitude: {abs(z):.4f}\n"
                    result += f"Phase (radians): {math.atan2(z.imag, z.real):.4f}\n"
                    result += f"Phase (degrees): {math.degrees(math.atan2(z.imag, z.real)):.2f}°\n"
                    result += f"Conjugate: {z.conjugate()}\n"
                    
                    return result
                except Exception as e:
                    return f"Error in complex operation: {str(e)}"
                    
            elif operation == "statistics":
                # Statistical calculations
                try:
                    import ast
                    data = ast.literal_eval(expression)
                    if not isinstance(data, list):
                        data = [data]
                    
                    arr = np.array(data)
                    
                    result = f"Statistical Analysis:\n"
                    result += f"Count: {len(arr)}\n"
                    result += f"Mean: {np.mean(arr):.4f}\n"
                    result += f"Median: {np.median(arr):.4f}\n"
                    result += f"Std Dev: {np.std(arr):.4f}\n"
                    result += f"Variance: {np.var(arr):.4f}\n"
                    result += f"Min: {np.min(arr)}\n"
                    result += f"Max: {np.max(arr)}\n"
                    result += f"25th percentile: {np.percentile(arr, 25):.4f}\n"
                    result += f"75th percentile: {np.percentile(arr, 75):.4f}\n"
                    
                    return result
                except Exception as e:
                    return f"Error in statistics: {str(e)}"
                    
            elif operation == "convert":
                # Unit conversions
                conversions = {
                    # Length
                    "m_to_ft": 3.28084,
                    "ft_to_m": 0.3048,
                    "km_to_mi": 0.621371,
                    "mi_to_km": 1.60934,
                    
                    # Temperature (special handling needed)
                    "c_to_f": lambda c: c * 9/5 + 32,
                    "f_to_c": lambda f: (f - 32) * 5/9,
                    "c_to_k": lambda c: c + 273.15,
                    "k_to_c": lambda k: k - 273.15,
                    
                    # Weight
                    "kg_to_lb": 2.20462,
                    "lb_to_kg": 0.453592,
                    
                    # Volume
                    "l_to_gal": 0.264172,
                    "gal_to_l": 3.78541,
                }
                
                # Parse "100 m_to_ft" format
                parts = expression.strip().split()
                if len(parts) == 2:
                    value = float(parts[0])
                    conversion = parts[1].lower()
                    
                    if conversion in conversions:
                        conv = conversions[conversion]
                        if callable(conv):
                            result = conv(value)
                        else:
                            result = value * conv
                        
                        unit_from, unit_to = conversion.split('_to_')
                        return f"{value} {unit_from} = {result:.4f} {unit_to}"
                    else:
                        return f"Unknown conversion: {conversion}. Available: {', '.join(conversions.keys())}"
                else:
                    return "Format: 'value conversion' (e.g., '100 m_to_ft')"
                    
            else:
                return f"Unknown operation: {operation}. Use: matrix, complex, statistics, convert"
                
        except Exception as e:
            return f"Error in advanced math: {str(e)}"
    
    return advanced_math

def _create_financial_tool(advanced_agent):
    """Create financial calculations tool"""
    def financial_calc(calc_type: str, principal: float, rate: float, time: float, additional: float = 0) -> str:
        """Financial calculations: compound_interest, loan_payment, future_value, present_value"""
        try:
            rate_decimal = rate / 100  # Convert percentage to decimal
            
            if calc_type == "compound_interest":
                # A = P(1 + r/n)^(nt) - for annual compounding (n=1)
                amount = principal * (1 + rate_decimal) ** time
                interest = amount - principal
                
                result = f"Compound Interest Calculation:\n"
                result += f"Principal: ${principal:,.2f}\n"
                result += f"Rate: {rate}% per year\n"
                result += f"Time: {time} years\n"
                result += f"Final Amount: ${amount:,.2f}\n"
                result += f"Interest Earned: ${interest:,.2f}\n"
                
                return result
                
            elif calc_type == "loan_payment":
                # Monthly payment for a loan
                monthly_rate = rate_decimal / 12
                months = int(time * 12)
                
                if monthly_rate > 0:
                    payment = principal * (monthly_rate * (1 + monthly_rate)**months) / ((1 + monthly_rate)**months - 1)
                else:
                    payment = principal / months
                
                total_paid = payment * months
                total_interest = total_paid - principal
                
                result = f"Loan Payment Calculation:\n"
                result += f"Loan Amount: ${principal:,.2f}\n"
                result += f"Annual Rate: {rate}%\n"
                result += f"Loan Term: {time} years ({months} months)\n"
                result += f"Monthly Payment: ${payment:,.2f}\n"
                result += f"Total Paid: ${total_paid:,.2f}\n"
                result += f"Total Interest: ${total_interest:,.2f}\n"
                
                return result
                
            elif calc_type == "future_value":
                # FV of regular deposits
                # FV = PMT × [((1 + r)^n - 1) / r]
                periods = int(time)
                if rate_decimal > 0:
                    fv = additional * (((1 + rate_decimal)**periods - 1) / rate_decimal)
                else:
                    fv = additional * periods
                
                result = f"Future Value (Annuity):\n"
                result += f"Regular Deposit: ${additional:,.2f} per year\n"
                result += f"Rate: {rate}% per year\n"
                result += f"Time: {time} years\n"
                result += f"Future Value: ${fv:,.2f}\n"
                
                return result
                
            elif calc_type == "present_value":
                # PV = FV / (1 + r)^n
                pv = principal / (1 + rate_decimal)**time
                
                result = f"Present Value Calculation:\n"
                result += f"Future Value: ${principal:,.2f}\n"
                result += f"Discount Rate: {rate}%\n"
                result += f"Time: {time} years\n"
                result += f"Present Value: ${pv:,.2f}\n"
                
                return result
                
            else:
                return f"Unknown calculation: {calc_type}. Use: compound_interest, loan_payment, future_value, present_value"
                
        except Exception as e:
            return f"Error in financial calculation: {str(e)}"
    
    return financial_calc

def _create_step_by_step_tool(advanced_agent):
    """Create step-by-step solution tool"""
    def show_steps(expression: str) -> str:
        """Show step-by-step solution for mathematical problems"""
        try:
            steps = []
            steps.append(f"Problem: {expression}")
            
            # Basic expression parsing for demonstration
            if '+' in expression or '-' in expression or '*' in expression or '/' in expression:
                steps.append("\nStep-by-step solution:")
                
                # Simple demonstration of steps
                try:
                    # Evaluate the expression
                    from agents.calculator.calculator_agent import calculate
                    result = calculate(expression)
                    
                    # Add some generic steps based on operation type
                    if '**' in expression or '^' in expression:
                        steps.append("1. Evaluate exponents first (order of operations)")
                    if '*' in expression or '/' in expression:
                        steps.append("2. Perform multiplication and division from left to right")
                    if '+' in expression or '-' in expression:
                        steps.append("3. Perform addition and subtraction from left to right")
                    
                    steps.append(f"\nFinal result: {result}")
                    
                except:
                    steps.append("Unable to evaluate the expression")
            
            return "\n".join(steps)
            
        except Exception as e:
            return f"Error showing steps: {str(e)}"
    
    return show_steps

def create_calculator_agent():
    """Create a calculator agent compatible with ADK with full functionality"""
    
    # Import the full-featured calculator agent
    try:
        # Try relative import first (when loaded by ADK from agents dir)
        try:
            from .calculator_agent import CalculatorAgent
        except ImportError:
            # Fall back to absolute import (when loaded from project root)
            from agents.calculator.calculator_agent import CalculatorAgent
        
        # Create instance of our advanced agent
        advanced_agent = CalculatorAgent()
        
        # Define a LiteLlm instance for ADK compatibility
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))

        # Enhanced instruction with all capabilities
        enhanced_instruction = f"""{advanced_agent.get_default_instruction()}

I have enhanced mathematical capabilities including:

1. **Basic Calculations**: Arithmetic, algebra, trigonometry, logarithms
2. **Advanced Mathematics**: Matrix operations, complex numbers, eigenvalues
3. **Statistical Analysis**: Mean, median, standard deviation, percentiles
4. **Unit Conversions**: Length, temperature, weight, volume conversions
5. **Financial Calculations**: Compound interest, loan payments, present/future value
6. **Step-by-Step Solutions**: Detailed problem-solving breakdowns

Use these tools to provide comprehensive mathematical assistance:
- `calculate`: General mathematical expressions
- `solve_equation`: Solve equations algebraically
- `advanced_math`: Matrix, complex, statistics, and unit conversions
- `financial_calc`: Financial calculations and analysis
- `show_steps`: Step-by-step solution explanations

Always strive to provide clear explanations and accurate results."""

        # Create ADK Agent but with tools from our advanced agent
        calculator_agent = Agent(
            name="calculator",
            description="Advanced mathematical calculation agent with matrix operations, statistics, financial calculations, and unit conversions",
            model=llm,
            instruction=enhanced_instruction,
            tools=[
                _create_calculation_tool(advanced_agent),
                _create_solver_tool(advanced_agent),
                _create_advanced_math_tool(advanced_agent),
                _create_financial_tool(advanced_agent),
                _create_step_by_step_tool(advanced_agent)
            ]
        )
        
        # Store reference to advanced agent for tool access
        calculator_agent._advanced_agent = advanced_agent
        
        return calculator_agent
        
    except Exception as e:
        print(f"Error creating advanced calculator agent, falling back to basic: {e}")
        
        # Fallback to basic agent if advanced fails
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        
        return Agent(
            name="calculator",
            description="Basic calculator agent",
            model=llm,
            instruction="You are a mathematical calculation specialist. Help users with arithmetic, algebra, calculus, and other mathematical computations."
        )

# Expose root_agent for ADK
root_agent = create_calculator_agent()
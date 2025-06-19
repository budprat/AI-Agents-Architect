#!/usr/bin/env python3
"""
Calculator Agent - Advanced mathematical calculation agent
Inherits from BaseAgent for consistency with the codebase architecture.
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, List
import math
import numpy as np

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from agents.base_agent import BaseAgent
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class CalculatorAgent(BaseAgent):
    """Advanced mathematical calculation agent with comprehensive features"""
    
    def __init__(self):
        # Define tools
        tools = [
            self.calculate,
            self.solve_equation,
            self.advanced_math,
            self.financial_calc,
            self.show_steps
        ]
        
        super().__init__(
            name="calculator",
            description="Advanced mathematical calculation agent with matrix operations, statistics, financial calculations, and unit conversions",
            model=os.getenv("DEFAULT_MODEL", "gemini-1.5-flash-latest"),
            tools=tools
        )
    
    def get_default_instruction(self) -> str:
        """Get the default instruction for the calculator agent"""
        return """You are an advanced mathematical calculation specialist with comprehensive capabilities.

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
    
    def get_capabilities(self) -> List[str]:
        """Get the list of capabilities for this agent"""
        return [
            "Basic arithmetic operations (+, -, *, /, **, %)",
            "Advanced mathematical functions (sin, cos, tan, log, exp)",
            "Matrix operations (determinant, eigenvalues, transpose)",
            "Complex number calculations",
            "Statistical analysis (mean, median, std dev, percentiles)",
            "Unit conversions (length, temperature, weight, volume)",
            "Financial calculations (compound interest, loan payments)",
            "Step-by-step solution explanations",
            "Equation solving",
            "Scientific notation support"
        ]
    
    def calculate(self, expression: str) -> str:
        """Perform mathematical calculations"""
        try:
            # Safe evaluation using a restricted namespace
            safe_dict = {
                'abs': abs, 'round': round, 'min': min, 'max': max,
                'sum': sum, 'pow': pow, 'len': len,
                'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
                'asin': math.asin, 'acos': math.acos, 'atan': math.atan,
                'sinh': math.sinh, 'cosh': math.cosh, 'tanh': math.tanh,
                'exp': math.exp, 'log': math.log, 'log10': math.log10,
                'sqrt': math.sqrt, 'ceil': math.ceil, 'floor': math.floor,
                'pi': math.pi, 'e': math.e,
                'degrees': math.degrees, 'radians': math.radians
            }
            
            # Replace common notation
            expression = expression.replace('^', '**')
            
            # Evaluate the expression
            result = eval(expression, {"__builtins__": {}}, safe_dict)
            
            return f"The result is: {result}"
        except Exception as e:
            return f"Error during calculation: {str(e)}"
    
    def solve_equation(self, equation: str) -> str:
        """Solve mathematical equations"""
        try:
            # For now, use the calculate function for solving
            # In a full implementation, this would use symbolic math
            result = self.calculate(equation)
            return f"Solution: {result}"
        except Exception as e:
            return f"Error solving equation: {str(e)}"
    
    def advanced_math(self, operation: str, expression: str) -> str:
        """Perform advanced mathematical operations: matrix, complex, statistics, conversions"""
        try:
            if operation == "matrix":
                # Matrix operations
                try:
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
    
    def financial_calc(self, calc_type: str, principal: float, rate: float, time: float, additional: float = 0) -> str:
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
    
    def show_steps(self, expression: str) -> str:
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
                    result = self.calculate(expression)
                    
                    # Add some generic steps based on operation type
                    if '**' in expression or '^' in expression:
                        steps.append("1. Evaluate exponents first (order of operations)")
                    if '*' in expression or '/' in expression:
                        steps.append("2. Perform multiplication and division from left to right")
                    if '+' in expression or '-' in expression:
                        steps.append("3. Perform addition and subtraction from left to right")
                    
                    steps.append(f"\n{result}")
                    
                except:
                    steps.append("Unable to evaluate the expression")
            
            return "\n".join(steps)
            
        except Exception as e:
            return f"Error showing steps: {str(e)}"


# Create instance for ADK compatibility
calculator_agent_instance = CalculatorAgent()

# Expose root_agent for ADK
root_agent = calculator_agent_instance.agent
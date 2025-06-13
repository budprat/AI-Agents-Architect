"""Code validator for generated agents."""

import ast
import logging
from typing import List, Tuple, Optional

logger = logging.getLogger(__name__)


class CodeValidator:
    """Validates generated Python code."""
    
    def validate_code(self, code: str) -> Tuple[bool, List[str]]:
        """Validate Python code syntax and structure."""
        errors = []
        
        # Check syntax
        try:
            ast.parse(code)
        except SyntaxError as e:
            errors.append(f"Syntax error at line {e.lineno}: {e.msg}")
            return False, errors
        
        # Check for required components
        tree = ast.parse(code)
        
        # Check for class definition
        classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        if not classes:
            errors.append("No class definition found")
        
        # Check for required methods
        for cls in classes:
            methods = [node.name for node in cls.body if isinstance(node, ast.FunctionDef)]
            
            required_methods = ["__init__", "get_default_instruction", "get_capabilities", "process_request"]
            missing_methods = [m for m in required_methods if m not in methods]
            
            if missing_methods:
                errors.append(f"Missing required methods in {cls.name}: {', '.join(missing_methods)}")
        
        # Check imports
        imports = [node for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))]
        required_imports = ["BaseAgent", "AgentResponse"]
        
        import_names = []
        for imp in imports:
            if isinstance(imp, ast.Import):
                import_names.extend(alias.name for alias in imp.names)
            else:
                import_names.extend(alias.name for alias in imp.names)
        
        # Basic security checks
        dangerous_imports = ["os", "subprocess", "eval", "exec"]
        for dangerous in dangerous_imports:
            if dangerous in import_names:
                errors.append(f"Potentially dangerous import: {dangerous}")
        
        return len(errors) == 0, errors
    
    def validate_config(self, config_code: str) -> Tuple[bool, List[str]]:
        """Validate configuration code."""
        errors = []
        
        try:
            # Parse as Python
            tree = ast.parse(config_code)
            
            # Check for required config variables
            assignments = [node for node in ast.walk(tree) if isinstance(node, ast.Assign)]
            config_vars = set()
            
            for assign in assignments:
                for target in assign.targets:
                    if isinstance(target, ast.Name):
                        config_vars.add(target.id)
            
            required_configs = ["AGENT_CONFIG", "MODEL_CONFIG", "SAFETY_CONFIG"]
            missing_configs = [c for c in required_configs if c not in config_vars]
            
            if missing_configs:
                errors.append(f"Missing required configurations: {', '.join(missing_configs)}")
                
        except SyntaxError as e:
            errors.append(f"Config syntax error: {e.msg}")
        
        return len(errors) == 0, errors
    
    def validate_test_code(self, test_code: str) -> Tuple[bool, List[str]]:
        """Validate test code."""
        errors = []
        
        try:
            tree = ast.parse(test_code)
            
            # Check for test functions
            functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
            test_functions = [f for f in functions if f.name.startswith("test_")]
            
            if not test_functions:
                errors.append("No test functions found (should start with 'test_')")
            
            # Check for pytest imports
            imports = [node for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))]
            has_pytest = any(
                (isinstance(imp, ast.Import) and any(alias.name == "pytest" for alias in imp.names)) or
                (isinstance(imp, ast.ImportFrom) and imp.module == "pytest")
                for imp in imports
            )
            
            if not has_pytest:
                errors.append("Missing pytest import")
                
        except SyntaxError as e:
            errors.append(f"Test syntax error: {e.msg}")
        
        return len(errors) == 0, errors
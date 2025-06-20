"""Enhanced Module Registry with Dynamic Loading and Plugin Support."""

import ast
import importlib
import importlib.util
import inspect
import logging
import os
from pathlib import Path
from typing import Dict, List, Optional, Any, Type, Callable, Union
import json
import yaml

from agents.master_architect.models import CapabilityModule
from .base_module import BaseModule

logger = logging.getLogger(__name__)


class ModuleMetadata:
    """Metadata for a module."""
    
    def __init__(self, 
                 id: str,
                 name: str,
                 version: str = "1.0.0",
                 author: str = "",
                 tags: List[str] = None,
                 requirements: List[str] = None,
                 config_schema: Dict[str, Any] = None):
        self.id = id
        self.name = name
        self.version = version
        self.author = author
        self.tags = tags or []
        self.requirements = requirements or []
        self.config_schema = config_schema or {}


class ModuleLoader:
    """Handles dynamic loading of modules."""
    
    @staticmethod
    def load_module_from_file(file_path: Path) -> Optional[Type[BaseModule]]:
        """Load a module class from a Python file."""
        try:
            spec = importlib.util.spec_from_file_location(
                file_path.stem,
                file_path
            )
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                # Find BaseModule subclasses
                for name, obj in inspect.getmembers(module):
                    if (inspect.isclass(obj) and 
                        issubclass(obj, BaseModule) and 
                        obj != BaseModule):
                        return obj
                        
        except Exception as e:
            logger.error(f"Failed to load module from {file_path}: {str(e)}")
        
        return None
    
    @staticmethod
    def load_module_from_string(code: str, module_name: str) -> Optional[Type[BaseModule]]:
        """Load a module class from a code string."""
        try:
            # Parse the code
            tree = ast.parse(code)
            
            # Create a module
            module = type(sys.modules[__name__])(module_name)
            
            # Execute the code in the module's namespace
            exec(compile(tree, module_name, 'exec'), module.__dict__)
            
            # Find BaseModule subclasses
            for name, obj in inspect.getmembers(module):
                if (inspect.isclass(obj) and 
                    issubclass(obj, BaseModule) and 
                    obj != BaseModule):
                    return obj
                    
        except Exception as e:
            logger.error(f"Failed to load module from string: {str(e)}")
        
        return None
    
    @staticmethod
    def extract_metadata(module_class: Type[BaseModule]) -> ModuleMetadata:
        """Extract metadata from a module class."""
        # Check for metadata in docstring
        metadata = {
            "id": getattr(module_class, 'id', module_class.__name__),
            "name": getattr(module_class, 'name', module_class.__name__),
            "version": getattr(module_class, 'version', "1.0.0"),
            "author": getattr(module_class, 'author', ""),
            "tags": getattr(module_class, 'tags', []),
            "requirements": getattr(module_class, 'requirements', []),
            "config_schema": getattr(module_class, 'config_schema', {})
        }
        
        # Try to parse metadata from docstring
        if module_class.__doc__:
            lines = module_class.__doc__.strip().split('\n')
            for line in lines:
                if ':' in line:
                    key, value = line.split(':', 1)
                    key = key.strip().lower()
                    value = value.strip()
                    
                    if key == 'tags':
                        metadata['tags'] = [t.strip() for t in value.split(',')]
                    elif key == 'requirements':
                        metadata['requirements'] = [r.strip() for r in value.split(',')]
                    elif key in metadata:
                        metadata[key] = value
        
        return ModuleMetadata(**metadata)


class EnhancedModuleRegistry:
    """Enhanced module registry with dynamic loading and plugin support."""
    
    def __init__(self):
        self.modules: Dict[str, CapabilityModule] = {}
        self.module_classes: Dict[str, Type[BaseModule]] = {}
        self.module_metadata: Dict[str, ModuleMetadata] = {}
        self.plugin_directories: List[Path] = []
        self.hooks: Dict[str, List[Callable]] = {
            'pre_register': [],
            'post_register': [],
            'pre_load': [],
            'post_load': []
        }
        
        # Initialize with default directories
        self.add_plugin_directory(Path(__file__).parent / "plugins")
        self.add_plugin_directory(Path.home() / ".adk_modules")
        
        # Load built-in modules
        self._load_builtin_modules()
    
    def add_plugin_directory(self, directory: Union[str, Path]):
        """Add a directory to search for plugin modules."""
        path = Path(directory)
        if path.exists() and path.is_dir():
            self.plugin_directories.append(path)
            logger.info(f"Added plugin directory: {path}")
    
    def add_hook(self, hook_name: str, callback: Callable):
        """Add a hook callback."""
        if hook_name in self.hooks:
            self.hooks[hook_name].append(callback)
    
    def _run_hooks(self, hook_name: str, *args, **kwargs):
        """Run all callbacks for a hook."""
        for callback in self.hooks.get(hook_name, []):
            try:
                callback(*args, **kwargs)
            except Exception as e:
                logger.error(f"Hook {hook_name} failed: {str(e)}")
    
    def _load_builtin_modules(self):
        """Load built-in modules."""
        from .module_registry import ModuleRegistry
        
        # Use existing module registry to get built-in modules
        basic_registry = ModuleRegistry()
        for module in basic_registry.list_all_modules():
            self.modules[module.id] = module
    
    def scan_and_load_plugins(self):
        """Scan plugin directories and load modules."""
        for directory in self.plugin_directories:
            if not directory.exists():
                continue
            
            # Look for Python files
            for file_path in directory.glob("**/*.py"):
                if file_path.name.startswith('_'):
                    continue
                
                self.load_module_from_file(file_path)
            
            # Look for module definition files
            for config_path in directory.glob("**/*.module.json"):
                self.load_module_from_config(config_path)
            
            for config_path in directory.glob("**/*.module.yaml"):
                self.load_module_from_config(config_path)
    
    def load_module_from_file(self, file_path: Path) -> Optional[str]:
        """Load a module from a Python file."""
        self._run_hooks('pre_load', file_path)
        
        module_class = ModuleLoader.load_module_from_file(file_path)
        if module_class:
            module_id = self.register_module_class(module_class)
            self._run_hooks('post_load', module_id, file_path)
            return module_id
        
        return None
    
    def load_module_from_config(self, config_path: Path) -> Optional[str]:
        """Load a module from a configuration file."""
        try:
            # Load configuration
            with open(config_path, 'r') as f:
                if config_path.suffix == '.json':
                    config = json.load(f)
                else:
                    config = yaml.safe_load(f)
            
            # Create capability module
            module = CapabilityModule(
                id=config.get('id'),
                name=config.get('name'),
                category=config.get('category', 'custom'),
                description=config.get('description', ''),
                implementation=config.get('implementation', ''),
                configuration=config.get('configuration', {}),
                compatible_domains=config.get('compatible_domains', [])
            )
            
            # Load associated code file if specified
            if 'code_file' in config:
                code_path = config_path.parent / config['code_file']
                if code_path.exists():
                    with open(code_path, 'r') as f:
                        module.implementation = f.read()
            
            # Register module
            self.register_module(module)
            
            # Store metadata
            self.module_metadata[module.id] = ModuleMetadata(
                id=module.id,
                name=module.name,
                version=config.get('version', '1.0.0'),
                author=config.get('author', ''),
                tags=config.get('tags', []),
                requirements=config.get('requirements', [])
            )
            
            return module.id
            
        except Exception as e:
            logger.error(f"Failed to load module from config {config_path}: {str(e)}")
            return None
    
    def register_module_class(self, module_class: Type[BaseModule]) -> str:
        """Register a module class."""
        try:
            # Extract metadata
            metadata = ModuleLoader.extract_metadata(module_class)
            
            # Create instance
            instance = module_class()
            
            # Create capability module
            module = CapabilityModule(
                id=metadata.id,
                name=metadata.name,
                category=getattr(instance, 'category', 'custom'),
                description=instance.description,
                implementation=instance.generate_code({}),
                configuration={
                    "imports": instance.generate_imports(),
                    "dependencies": instance.get_dependencies(),
                    "init_code": instance.get_initialization_code({})
                },
                compatible_domains=getattr(instance, 'compatible_domains', [])
            )
            
            # Store class and metadata
            self.module_classes[module.id] = module_class
            self.module_metadata[module.id] = metadata
            
            # Register module
            self.register_module(module)
            
            return module.id
            
        except Exception as e:
            logger.error(f"Failed to register module class: {str(e)}")
            return ""
    
    def register_module(self, module: CapabilityModule):
        """Register a capability module."""
        self._run_hooks('pre_register', module)
        
        if module.id in self.modules:
            logger.warning(f"Module {module.id} already registered, overwriting")
        
        self.modules[module.id] = module
        logger.info(f"Registered module: {module.name}")
        
        self._run_hooks('post_register', module)
    
    def get_module(self, module_id: str) -> Optional[CapabilityModule]:
        """Get a module by ID."""
        return self.modules.get(module_id)
    
    def get_module_class(self, module_id: str) -> Optional[Type[BaseModule]]:
        """Get a module class by ID."""
        return self.module_classes.get(module_id)
    
    def get_module_metadata(self, module_id: str) -> Optional[ModuleMetadata]:
        """Get module metadata by ID."""
        return self.module_metadata.get(module_id)
    
    def search_modules(self, 
                      query: str = "",
                      category: Optional[str] = None,
                      tags: Optional[List[str]] = None,
                      domain: Optional[str] = None) -> List[CapabilityModule]:
        """Search for modules based on criteria."""
        results = []
        
        for module in self.modules.values():
            # Category filter
            if category and module.category != category:
                continue
            
            # Domain filter
            if domain and module.compatible_domains:
                if domain not in module.compatible_domains:
                    continue
            
            # Tag filter
            if tags and module.id in self.module_metadata:
                metadata = self.module_metadata[module.id]
                if not any(tag in metadata.tags for tag in tags):
                    continue
            
            # Query filter
            if query:
                query_lower = query.lower()
                if not (query_lower in module.name.lower() or
                        query_lower in module.description.lower() or
                        (module.id in self.module_metadata and 
                         any(query_lower in tag for tag in self.module_metadata[module.id].tags))):
                    continue
            
            results.append(module)
        
        return results
    
    def get_module_dependencies(self, module_id: str) -> List[str]:
        """Get dependencies for a module."""
        if module_id in self.module_metadata:
            return self.module_metadata[module_id].requirements
        
        module = self.get_module(module_id)
        if module and "dependencies" in module.configuration:
            return module.configuration["dependencies"]
        
        return []
    
    def validate_module_configuration(self, module_id: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Validate configuration for a module."""
        metadata = self.get_module_metadata(module_id)
        if not metadata or not metadata.config_schema:
            return {"valid": True, "errors": []}
        
        errors = []
        
        # Simple validation based on schema
        for key, schema in metadata.config_schema.items():
            if schema.get("required", False) and key not in config:
                errors.append(f"Missing required field: {key}")
            
            if key in config:
                expected_type = schema.get("type")
                if expected_type:
                    if expected_type == "string" and not isinstance(config[key], str):
                        errors.append(f"{key} must be a string")
                    elif expected_type == "number" and not isinstance(config[key], (int, float)):
                        errors.append(f"{key} must be a number")
                    elif expected_type == "boolean" and not isinstance(config[key], bool):
                        errors.append(f"{key} must be a boolean")
                    elif expected_type == "array" and not isinstance(config[key], list):
                        errors.append(f"{key} must be an array")
                    elif expected_type == "object" and not isinstance(config[key], dict):
                        errors.append(f"{key} must be an object")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors
        }
    
    def export_module(self, module_id: str, output_path: Path) -> bool:
        """Export a module to a file."""
        module = self.get_module(module_id)
        metadata = self.get_module_metadata(module_id)
        
        if not module:
            return False
        
        try:
            export_data = {
                "id": module.id,
                "name": module.name,
                "category": module.category,
                "description": module.description,
                "implementation": module.implementation,
                "configuration": module.configuration,
                "compatible_domains": module.compatible_domains
            }
            
            if metadata:
                export_data.update({
                    "version": metadata.version,
                    "author": metadata.author,
                    "tags": metadata.tags,
                    "requirements": metadata.requirements,
                    "config_schema": metadata.config_schema
                })
            
            # Write to file
            with open(output_path, 'w') as f:
                if output_path.suffix == '.json':
                    json.dump(export_data, f, indent=2)
                else:
                    yaml.dump(export_data, f, default_flow_style=False)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to export module {module_id}: {str(e)}")
            return False
    
    def create_module_package(self, module_ids: List[str], package_name: str, output_dir: Path) -> bool:
        """Create a package containing multiple modules."""
        try:
            package_dir = output_dir / package_name
            package_dir.mkdir(parents=True, exist_ok=True)
            
            # Create __init__.py
            init_content = f'"""Module package: {package_name}"""\n\n'
            init_content += "from typing import Dict, Any\n\n"
            init_content += "MODULES = {}\n\n"
            
            # Export each module
            for module_id in module_ids:
                if self.export_module(module_id, package_dir / f"{module_id}.module.json"):
                    init_content += f'MODULES["{module_id}"] = "{module_id}.module.json"\n'
            
            # Write init file
            with open(package_dir / "__init__.py", 'w') as f:
                f.write(init_content)
            
            # Create setup.py
            setup_content = f"""from setuptools import setup, find_packages

setup(
    name="{package_name}",
    version="1.0.0",
    packages=find_packages(),
    package_data={{
        "{package_name}": ["*.module.json", "*.module.yaml"]
    }},
    install_requires=[
        # Add dependencies here
    ]
)
"""
            
            with open(package_dir / "setup.py", 'w') as f:
                f.write(setup_content)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to create module package: {str(e)}")
            return False


# Global registry instance
_enhanced_registry: Optional[EnhancedModuleRegistry] = None


def get_enhanced_module_registry() -> EnhancedModuleRegistry:
    """Get the global enhanced module registry."""
    global _enhanced_registry
    if _enhanced_registry is None:
        _enhanced_registry = EnhancedModuleRegistry()
        # Scan for plugins on first access
        _enhanced_registry.scan_and_load_plugins()
    return _enhanced_registry
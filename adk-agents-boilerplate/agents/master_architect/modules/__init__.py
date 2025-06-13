"""Module system for Master Architect."""

from .module_registry import ModuleRegistry
from .capability_modules import get_builtin_modules

__all__ = ["ModuleRegistry", "get_builtin_modules"]
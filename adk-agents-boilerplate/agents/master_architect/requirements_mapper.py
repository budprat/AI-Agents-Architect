"""Requirements mapping system for translating natural language to technical specifications."""

import logging
import re
from typing import Dict, Any, List, Optional, Tuple, Set
from collections import defaultdict
from dataclasses import dataclass
from agents.master_architect.models import ModuleConfig

logger = logging.getLogger(__name__)


@dataclass
class ValidationResult:
    """Result of requirements validation."""
    is_valid: bool
    issues: List[str]
    suggestions: List[str]


@dataclass
class MappedRequirements:
    """Structured requirements after mapping."""
    intents: List[str]
    capabilities: List[str]
    modules: List[ModuleConfig]
    constraints: Dict[str, Any]
    metadata: Dict[str, Any]


class IntentRecognizer:
    """Maps natural language descriptions to technical intents."""
    
    INTENT_PATTERNS = {
        "data_processing": ["analyze", "process", "transform", "aggregate", "filter", "compute", "calculate"],
        "communication": ["chat", "respond", "converse", "interact", "communicate", "talk", "message"],
        "automation": ["automate", "schedule", "trigger", "workflow", "pipeline", "orchestrate"],
        "integration": ["connect", "integrate", "sync", "api", "webhook", "interface", "bridge"],
        "intelligence": ["learn", "predict", "classify", "recommend", "optimize", "understand", "infer"],
        "creative": ["generate", "create", "design", "compose", "imagine", "write", "produce"],
        "monitoring": ["monitor", "track", "alert", "observe", "measure", "watch", "detect"],
        "security": ["authenticate", "authorize", "encrypt", "secure", "protect", "verify", "validate"],
        "assistance": ["help", "assist", "support", "guide", "advise", "counsel", "aid"],
        "research": ["search", "find", "discover", "investigate", "explore", "query", "lookup"]
    }
    
    def __init__(self):
        # Compile regex patterns for efficiency
        self.compiled_patterns = {
            intent: re.compile(r'\b(' + '|'.join(keywords) + r')\b', re.IGNORECASE)
            for intent, keywords in self.INTENT_PATTERNS.items()
        }
    
    async def recognize_intents(self, description: str) -> List[str]:
        """Extract technical intents from natural language description."""
        recognized_intents = []
        
        for intent, pattern in self.compiled_patterns.items():
            if pattern.search(description):
                recognized_intents.append(intent)
                logger.debug(f"Recognized intent: {intent}")
        
        # Add default intent if none recognized
        if not recognized_intents:
            recognized_intents.append("general_assistance")
        
        return recognized_intents


class CapabilityExtractor:
    """Extracts required capabilities from agent description."""
    
    CAPABILITY_MAPPINGS = {
        # Natural Language -> Technical Capabilities
        "talk to users": ["natural_language_processing", "response_generation"],
        "chat with people": ["natural_language_processing", "conversation_management"],
        "remember conversations": ["memory_module", "context_tracking"],
        "search the web": ["web_search_tool", "information_retrieval"],
        "browse websites": ["web_browsing", "content_extraction"],
        "analyze data": ["data_processing", "analytics_module"],
        "process information": ["data_processing", "information_extraction"],
        "make decisions": ["reasoning_engine", "decision_tree"],
        "solve problems": ["problem_solving", "reasoning_engine"],
        "learn from feedback": ["continuous_learning", "feedback_loop"],
        "improve over time": ["continuous_learning", "self_improvement"],
        "handle multiple tasks": ["multi_agent_orchestration", "task_queue"],
        "multitask": ["multi_agent_orchestration", "parallel_processing"],
        "work with documents": ["document_processing", "file_handling"],
        "read files": ["file_handling", "content_parsing"],
        "understand emotions": ["emotional_intelligence", "sentiment_analysis"],
        "be empathetic": ["emotional_intelligence", "empathy_module"],
        "follow ethical guidelines": ["ethical_scaffolding", "bias_detection"],
        "be safe": ["ethical_scaffolding", "content_filtering"],
        "medical knowledge": ["medical_domain", "healthcare_module"],
        "legal expertise": ["legal_domain", "compliance_module"],
        "financial analysis": ["financial_domain", "risk_assessment"],
        "creative writing": ["creative_domain", "content_generation"],
        "code generation": ["code_generation", "programming_assistance"],
        "debug code": ["code_analysis", "debugging_tools"],
        "translate languages": ["translation_module", "multilingual_support"],
        "summarize text": ["summarization", "content_condensation"],
        "answer questions": ["question_answering", "knowledge_retrieval"],
        "provide recommendations": ["recommendation_engine", "personalization"],
        "schedule tasks": ["scheduling", "calendar_management"],
        "send notifications": ["notification_system", "alert_management"]
    }
    
    def __init__(self):
        # Create reverse mapping for efficiency
        self.capability_keywords = defaultdict(list)
        for phrase, capabilities in self.CAPABILITY_MAPPINGS.items():
            keywords = phrase.lower().split()
            for keyword in keywords:
                if len(keyword) > 2:  # Skip short words
                    self.capability_keywords[keyword].extend(capabilities)
    
    async def extract_capabilities(self, request: str) -> List[str]:
        """Map natural language to technical capabilities."""
        capabilities = set()
        request_lower = request.lower()
        
        # Check exact phrase matches first
        for phrase, caps in self.CAPABILITY_MAPPINGS.items():
            if phrase in request_lower:
                capabilities.update(caps)
                logger.debug(f"Matched phrase '{phrase}' -> {caps}")
        
        # Check keyword matches
        words = request_lower.split()
        for word in words:
            if word in self.capability_keywords:
                capabilities.update(self.capability_keywords[word])
                logger.debug(f"Matched keyword '{word}' -> {self.capability_keywords[word]}")
        
        # Add base capabilities
        capabilities.add("base_agent")  # All agents need base functionality
        
        return list(capabilities)


class ConstraintInterpreter:
    """Interprets constraints from natural language."""
    
    CONSTRAINT_PATTERNS = {
        "performance": {
            "fast": {"response_time_ms": 100, "optimization_level": "high"},
            "quick": {"response_time_ms": 200, "optimization_level": "high"},
            "real-time": {"response_time_ms": 50, "streaming": True},
            "efficient": {"resource_usage": "minimal", "caching": True},
            "low latency": {"response_time_ms": 100, "network_optimization": True},
            "high performance": {"optimization_level": "maximum", "parallel_processing": True}
        },
        "safety": {
            "safe": {"ethical_scaffolding": True, "content_filtering": True},
            "family-friendly": {"content_rating": "G", "profanity_filter": True},
            "professional": {"tone": "formal", "business_appropriate": True},
            "secure": {"encryption": True, "authentication_required": True},
            "private": {"data_protection": True, "no_logging": True},
            "ethical": {"bias_detection": True, "fairness_checks": True}
        },
        "reliability": {
            "reliable": {"error_handling": "comprehensive", "fallback_strategies": True},
            "always available": {"uptime_target": 0.999, "redundancy": True},
            "consistent": {"response_variance": "low", "deterministic": True},
            "accurate": {"accuracy_target": 0.95, "validation_required": True},
            "stable": {"crash_protection": True, "state_recovery": True},
            "robust": {"error_tolerance": "high", "graceful_degradation": True}
        },
        "scalability": {
            "scalable": {"horizontal_scaling": True, "load_balancing": True},
            "high volume": {"concurrent_users": 1000, "queue_management": True},
            "enterprise": {"multi_tenant": True, "sla_compliance": True}
        },
        "compliance": {
            "compliant": {"regulatory_checks": True, "audit_logging": True},
            "hipaa": {"hipaa_compliance": True, "phi_protection": True},
            "gdpr": {"gdpr_compliance": True, "data_minimization": True},
            "legal": {"legal_review": True, "disclaimer_required": True}
        }
    }
    
    async def interpret_constraints(self, constraints_text: str) -> Dict[str, Any]:
        """Convert natural language constraints to technical specifications."""
        interpreted_constraints = {}
        constraints_lower = constraints_text.lower() if constraints_text else ""
        
        for category, patterns in self.CONSTRAINT_PATTERNS.items():
            category_constraints = {}
            
            for pattern, specs in patterns.items():
                if pattern in constraints_lower:
                    category_constraints.update(specs)
                    logger.debug(f"Matched constraint pattern '{pattern}' -> {specs}")
            
            if category_constraints:
                interpreted_constraints[category] = category_constraints
        
        # Add defaults if no constraints specified
        if not interpreted_constraints:
            interpreted_constraints = {
                "performance": {"response_time_ms": 500, "optimization_level": "standard"},
                "safety": {"content_filtering": True},
                "reliability": {"error_handling": "standard"}
            }
        
        return interpreted_constraints


class ModuleSelector:
    """Selects appropriate modules based on requirements."""
    
    CAPABILITY_TO_MODULE_MAP = {
        # Core Capabilities -> Required Modules
        "natural_language_processing": [
            {"type": "core", "name": "response_generation", "priority": 1},
            {"type": "core", "name": "language_understanding", "priority": 1}
        ],
        "memory_module": [
            {"type": "core", "name": "memory", "priority": 1},
            {"type": "core", "name": "context_manager", "priority": 2}
        ],
        "web_search_tool": [
            {"type": "tool", "name": "web_search", "priority": 1},
            {"type": "tool", "name": "result_parser", "priority": 2}
        ],
        "data_processing": [
            {"type": "core", "name": "data_processor", "priority": 1},
            {"type": "core", "name": "analytics", "priority": 2}
        ],
        "ethical_scaffolding": [
            {"type": "specialized", "name": "ethical_scaffolding", "priority": 1}
        ],
        "emotional_intelligence": [
            {"type": "specialized", "name": "emotional_intelligence", "priority": 1}
        ],
        "continuous_learning": [
            {"type": "specialized", "name": "continuous_learning", "priority": 1}
        ],
        "multi_agent_orchestration": [
            {"type": "specialized", "name": "multi_agent_orchestration", "priority": 1}
        ],
        "reasoning_engine": [
            {"type": "specialized", "name": "meta_intelligence_layer", "priority": 1}
        ],
        # Domain-specific modules
        "medical_domain": [
            {"type": "domain", "name": "medical_triage", "priority": 1}
        ],
        "legal_domain": [
            {"type": "domain", "name": "legal_analyzer", "priority": 1}
        ],
        "financial_domain": [
            {"type": "domain", "name": "financial_risk", "priority": 1}
        ],
        "creative_domain": [
            {"type": "domain", "name": "creative_continuity", "priority": 1}
        ]
    }
    
    async def select_modules(self, capabilities: List[str], 
                           constraints: Dict[str, Any]) -> List[ModuleConfig]:
        """Select and configure modules based on requirements."""
        selected_modules = {}
        
        # Map capabilities to modules
        for capability in capabilities:
            if capability in self.CAPABILITY_TO_MODULE_MAP:
                modules = self.CAPABILITY_TO_MODULE_MAP[capability]
                for module_info in modules:
                    key = f"{module_info['type']}:{module_info['name']}"
                    if key not in selected_modules:
                        config = self._generate_module_config(module_info, constraints)
                        selected_modules[key] = ModuleConfig(
                            type=module_info['type'],
                            name=module_info['name'],
                            config=config
                        )
        
        # Add constraint-based modules
        if constraints.get("safety", {}).get("ethical_scaffolding"):
            key = "specialized:ethical_scaffolding"
            if key not in selected_modules:
                selected_modules[key] = ModuleConfig(
                    type="specialized",
                    name="ethical_scaffolding",
                    config={"enable_all_filters": True}
                )
        
        return list(selected_modules.values())
    
    def _generate_module_config(self, module_info: Dict[str, Any], 
                              constraints: Dict[str, Any]) -> Dict[str, Any]:
        """Generate module configuration based on constraints."""
        config = {}
        
        # Apply performance constraints
        if "performance" in constraints:
            if constraints["performance"].get("optimization_level") == "high":
                config["optimization"] = "enabled"
                config["caching"] = True
        
        # Apply safety constraints
        if "safety" in constraints:
            if module_info["name"] in ["ethical_scaffolding", "content_filter"]:
                config.update(constraints["safety"])
        
        # Apply reliability constraints
        if "reliability" in constraints:
            if constraints["reliability"].get("error_handling") == "comprehensive":
                config["error_handling"] = "comprehensive"
                config["retry_strategy"] = "exponential_backoff"
        
        return config


class DependencyResolver:
    """Resolves module dependencies automatically."""
    
    MODULE_DEPENDENCIES = {
        "emotional_intelligence": ["response_generation", "sentiment_analysis"],
        "continuous_learning": ["memory", "feedback_processor"],
        "multi_agent_orchestration": ["communication_bus", "task_scheduler"],
        "medical_triage": ["knowledge_base", "reasoning_engine"],
        "legal_analyzer": ["document_processing", "compliance_checker"],
        "financial_risk": ["data_processor", "analytics"],
        "creative_continuity": ["memory", "pattern_matching"],
        "meta_intelligence_layer": ["reasoning_engine", "goal_manager"]
    }
    
    async def resolve_dependencies(self, modules: List[ModuleConfig]) -> List[ModuleConfig]:
        """Adds required dependencies to module list."""
        module_dict = {f"{m.type}:{m.name}": m for m in modules}
        module_names = [m.name for m in modules]
        
        # Find all dependencies
        required_deps = set()
        for module in modules:
            if module.name in self.MODULE_DEPENDENCIES:
                deps = self.MODULE_DEPENDENCIES[module.name]
                for dep in deps:
                    if dep not in module_names:
                        required_deps.add(dep)
                        logger.debug(f"Adding dependency {dep} for {module.name}")
        
        # Add missing dependencies
        for dep_name in required_deps:
            key = f"core:{dep_name}"  # Dependencies are usually core modules
            if key not in module_dict:
                module_dict[key] = ModuleConfig(
                    type="core",
                    name=dep_name,
                    config={}
                )
        
        return list(module_dict.values())


class RequirementOptimizer:
    """Optimizes requirements for performance and compatibility."""
    
    # Modules that provide similar functionality
    REDUNDANT_MODULES = [
        {"modules": ["response_generation", "text_generation"], "keep": "response_generation"},
        {"modules": ["memory", "state_management"], "keep": "memory"},
        {"modules": ["task_scheduler", "workflow_engine"], "keep": "task_scheduler"}
    ]
    
    # Modules that conflict with each other
    CONFLICTING_MODULES = [
        {"modules": ["sync_processing", "async_processing"], "resolution": "keep_async"},
        {"modules": ["stateful", "stateless"], "resolution": "choose_based_on_requirements"}
    ]
    
    async def optimize_requirements(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Optimizes requirements for better performance and compatibility."""
        # Remove redundant capabilities
        if "capabilities" in requirements:
            requirements["capabilities"] = self._remove_redundant_capabilities(
                requirements["capabilities"]
            )
        
        # Optimize module selection
        if "modules" in requirements:
            requirements["modules"] = self._optimize_modules(requirements["modules"])
        
        # Balance trade-offs
        requirements = self._balance_tradeoffs(requirements)
        
        # Apply best practices
        requirements = self._apply_best_practices(requirements)
        
        return requirements
    
    def _remove_redundant_capabilities(self, capabilities: List[str]) -> List[str]:
        """Remove redundant capabilities."""
        # Define capability hierarchy
        capability_hierarchy = {
            "natural_language_processing": ["text_processing", "language_understanding"],
            "multi_agent_orchestration": ["task_management", "parallel_processing"],
            "continuous_learning": ["adaptation", "improvement"]
        }
        
        filtered_capabilities = []
        covered = set()
        
        for capability in capabilities:
            # Check if already covered by a parent capability
            is_covered = False
            for parent, children in capability_hierarchy.items():
                if capability in children and parent in capabilities:
                    is_covered = True
                    covered.add(capability)
                    break
            
            if not is_covered and capability not in covered:
                filtered_capabilities.append(capability)
        
        return filtered_capabilities
    
    def _optimize_modules(self, modules: List[ModuleConfig]) -> List[ModuleConfig]:
        """Optimize module selection and configuration."""
        module_dict = {m.name: m for m in modules}
        
        # Remove redundant modules
        for redundancy in self.REDUNDANT_MODULES:
            redundant_names = [name for name in redundancy["modules"] if name in module_dict]
            if len(redundant_names) > 1:
                # Keep only the preferred module
                keep = redundancy["keep"]
                for name in redundant_names:
                    if name != keep:
                        del module_dict[name]
                        logger.debug(f"Removed redundant module {name}, keeping {keep}")
        
        # Resolve conflicts
        for conflict in self.CONFLICTING_MODULES:
            conflicting_names = [name for name in conflict["modules"] if name in module_dict]
            if len(conflicting_names) > 1:
                # Apply resolution strategy
                if conflict["resolution"] == "keep_async":
                    if "async_processing" in module_dict:
                        del module_dict["sync_processing"]
        
        return list(module_dict.values())
    
    def _balance_tradeoffs(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Balance performance vs features tradeoffs."""
        constraints = requirements.get("constraints", {})
        
        # If high performance is required, adjust module configs
        if constraints.get("performance", {}).get("optimization_level") == "maximum":
            for module in requirements.get("modules", []):
                module.config["lightweight_mode"] = True
                module.config["feature_subset"] = "essential"
        
        # If high safety is required, enable all safety features
        if constraints.get("safety", {}).get("content_filtering"):
            safety_modules = ["ethical_scaffolding", "content_filter", "bias_detection"]
            current_modules = [m.name for m in requirements.get("modules", [])]
            
            for safety_module in safety_modules:
                if safety_module not in current_modules:
                    requirements.get("modules", []).append(
                        ModuleConfig(
                            type="specialized",
                            name=safety_module,
                            config={"strict_mode": True}
                        )
                    )
        
        return requirements
    
    def _apply_best_practices(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Apply best practices to requirements."""
        # Always include error handling
        has_error_handling = any(
            m.name == "error_handler" for m in requirements.get("modules", [])
        )
        if not has_error_handling:
            requirements.get("modules", []).append(
                ModuleConfig(
                    type="core",
                    name="error_handler",
                    config={"comprehensive": True}
                )
            )
        
        # Add monitoring if not present
        has_monitoring = any(
            m.name in ["monitoring", "telemetry"] for m in requirements.get("modules", [])
        )
        if not has_monitoring:
            requirements.get("modules", []).append(
                ModuleConfig(
                    type="core",
                    name="monitoring",
                    config={"basic_metrics": True}
                )
            )
        
        return requirements


class RequirementValidator:
    """Validates mapped requirements for completeness and consistency."""
    
    async def validate_requirements(self, requirements: Dict[str, Any]) -> ValidationResult:
        """Validates requirements for completeness and consistency."""
        issues = []
        suggestions = []
        
        # Check capability coverage
        capability_check = self._check_capability_coverage(requirements)
        issues.extend(capability_check["issues"])
        suggestions.extend(capability_check["suggestions"])
        
        # Check constraint conflicts
        constraint_check = self._check_constraint_conflicts(requirements)
        issues.extend(constraint_check["issues"])
        suggestions.extend(constraint_check["suggestions"])
        
        # Check dependency satisfaction
        dependency_check = self._check_dependency_satisfaction(requirements)
        issues.extend(dependency_check["issues"])
        suggestions.extend(dependency_check["suggestions"])
        
        # Check performance feasibility
        performance_check = self._check_performance_feasibility(requirements)
        issues.extend(performance_check["issues"])
        suggestions.extend(performance_check["suggestions"])
        
        return ValidationResult(
            is_valid=len(issues) == 0,
            issues=issues,
            suggestions=suggestions
        )
    
    def _check_capability_coverage(self, requirements: Dict[str, Any]) -> Dict[str, List[str]]:
        """Check if all capabilities have corresponding modules."""
        issues = []
        suggestions = []
        
        capabilities = set(requirements.get("capabilities", []))
        module_names = {m.name for m in requirements.get("modules", [])}
        
        # Map of capabilities that need specific modules
        required_modules = {
            "natural_language_processing": "response_generation",
            "memory_module": "memory",
            "web_search_tool": "web_search",
            "continuous_learning": "continuous_learning"
        }
        
        for capability, required_module in required_modules.items():
            if capability in capabilities and required_module not in module_names:
                issues.append(f"Capability '{capability}' requires module '{required_module}'")
                suggestions.append(f"Add module '{required_module}' to support '{capability}'")
        
        return {"issues": issues, "suggestions": suggestions}
    
    def _check_constraint_conflicts(self, requirements: Dict[str, Any]) -> Dict[str, List[str]]:
        """Check for conflicting constraints."""
        issues = []
        suggestions = []
        
        constraints = requirements.get("constraints", {})
        
        # Check for performance vs safety conflicts
        if (constraints.get("performance", {}).get("optimization_level") == "maximum" and
            constraints.get("safety", {}).get("comprehensive_checks")):
            issues.append("Maximum performance conflicts with comprehensive safety checks")
            suggestions.append("Consider 'high' performance with 'standard' safety checks")
        
        # Check for real-time vs accuracy conflicts
        if (constraints.get("performance", {}).get("real_time") and
            constraints.get("reliability", {}).get("accuracy_target", 0) > 0.95):
            issues.append("Real-time processing may not achieve >95% accuracy")
            suggestions.append("Reduce accuracy target or remove real-time constraint")
        
        return {"issues": issues, "suggestions": suggestions}
    
    def _check_dependency_satisfaction(self, requirements: Dict[str, Any]) -> Dict[str, List[str]]:
        """Check if all module dependencies are satisfied."""
        issues = []
        suggestions = []
        
        modules = requirements.get("modules", [])
        module_names = {m.name for m in modules}
        
        # Use DependencyResolver's dependency map
        for module in modules:
            if module.name in DependencyResolver.MODULE_DEPENDENCIES:
                deps = DependencyResolver.MODULE_DEPENDENCIES[module.name]
                missing_deps = [dep for dep in deps if dep not in module_names]
                
                if missing_deps:
                    issues.append(f"Module '{module.name}' has missing dependencies: {missing_deps}")
                    suggestions.append(f"Add dependencies {missing_deps} for '{module.name}'")
        
        return {"issues": issues, "suggestions": suggestions}
    
    def _check_performance_feasibility(self, requirements: Dict[str, Any]) -> Dict[str, List[str]]:
        """Check if performance requirements are achievable."""
        issues = []
        suggestions = []
        
        constraints = requirements.get("constraints", {})
        modules = requirements.get("modules", [])
        
        # Count heavy modules
        heavy_modules = ["meta_intelligence_layer", "continuous_learning", "multi_agent_orchestration"]
        heavy_count = sum(1 for m in modules if m.name in heavy_modules)
        
        # Check if response time is feasible with heavy modules
        response_time = constraints.get("performance", {}).get("response_time_ms", 500)
        if heavy_count > 2 and response_time < 100:
            issues.append(f"Response time <100ms may not be achievable with {heavy_count} heavy modules")
            suggestions.append("Increase response time target or reduce heavy module usage")
        
        return {"issues": issues, "suggestions": suggestions}


class AmbiguityResolver:
    """Resolves ambiguous requirements through clarification."""
    
    AMBIGUOUS_TERMS = {
        "smart": ["intelligent", "adaptive", "learning", "automated"],
        "fast": ["low_latency", "high_performance", "real_time", "quick_response"],
        "secure": ["encrypted", "authenticated", "private", "protected"],
        "easy": ["user_friendly", "intuitive", "simple", "accessible"],
        "powerful": ["feature_rich", "capable", "advanced", "comprehensive"]
    }
    
    async def resolve_ambiguity(self, request: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Identifies and resolves ambiguous requirements."""
        ambiguities = self.detect_ambiguities(request)
        
        if ambiguities:
            # Try to resolve using context
            resolved = self._resolve_with_context(ambiguities, context)
            
            # Generate clarifications for unresolved ambiguities
            unresolved = [a for a in ambiguities if a not in resolved]
            if unresolved:
                clarifications = self.generate_clarifications(unresolved)
                return {
                    "needs_clarification": True,
                    "questions": clarifications,
                    "partial_resolution": resolved
                }
        
        return {
            "resolved": True,
            "requirements": self._extract_clear_requirements(request, context)
        }
    
    def detect_ambiguities(self, request: str) -> List[str]:
        """Detect ambiguous terms in request."""
        ambiguities = []
        request_lower = request.lower()
        
        for term, meanings in self.AMBIGUOUS_TERMS.items():
            if term in request_lower:
                ambiguities.append(term)
        
        return ambiguities
    
    def _resolve_with_context(self, ambiguities: List[str], 
                            context: Dict[str, Any]) -> Dict[str, str]:
        """Try to resolve ambiguities using context."""
        resolved = {}
        
        for ambiguity in ambiguities:
            # Check if context provides hints
            if ambiguity == "fast" and context.get("domain") == "real_time_systems":
                resolved[ambiguity] = "real_time"
            elif ambiguity == "secure" and context.get("domain") == "financial":
                resolved[ambiguity] = "encrypted"
            elif ambiguity == "smart" and context.get("use_case") == "automation":
                resolved[ambiguity] = "automated"
        
        return resolved
    
    def generate_clarifications(self, ambiguities: List[str]) -> List[Dict[str, Any]]:
        """Generate clarifying questions for ambiguous terms."""
        clarifications = []
        
        for ambiguity in ambiguities:
            if ambiguity in self.AMBIGUOUS_TERMS:
                clarifications.append({
                    "term": ambiguity,
                    "question": f"When you say '{ambiguity}', which of these best matches your intent?",
                    "options": self.AMBIGUOUS_TERMS[ambiguity],
                    "allow_multiple": True
                })
        
        return clarifications
    
    def _extract_clear_requirements(self, request: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Extract clear requirements from request and context."""
        return {
            "original_request": request,
            "context": context,
            "interpreted_as": "standard_requirements"
        }


class RequirementsMapper:
    """Main class for mapping natural language to technical requirements."""
    
    def __init__(self):
        self.intent_recognizer = IntentRecognizer()
        self.capability_extractor = CapabilityExtractor()
        self.constraint_interpreter = ConstraintInterpreter()
        self.module_selector = ModuleSelector()
        self.dependency_resolver = DependencyResolver()
        self.requirement_optimizer = RequirementOptimizer()
        self.requirement_validator = RequirementValidator()
        self.ambiguity_resolver = AmbiguityResolver()
    
    async def map_requirements(self, request: str, constraints_text: Optional[str] = None,
                             context: Optional[Dict[str, Any]] = None) -> MappedRequirements:
        """Complete pipeline for mapping natural language to technical requirements."""
        context = context or {}
        
        # Check for ambiguities first
        ambiguity_check = await self.ambiguity_resolver.resolve_ambiguity(request, context)
        if ambiguity_check.get("needs_clarification"):
            raise ValueError(f"Clarification needed: {ambiguity_check['questions']}")
        
        # Extract intents
        intents = await self.intent_recognizer.recognize_intents(request)
        logger.info(f"Recognized intents: {intents}")
        
        # Extract capabilities
        capabilities = await self.capability_extractor.extract_capabilities(request)
        logger.info(f"Extracted capabilities: {capabilities}")
        
        # Interpret constraints
        constraints = await self.constraint_interpreter.interpret_constraints(
            constraints_text or ""
        )
        logger.info(f"Interpreted constraints: {constraints}")
        
        # Select modules
        modules = await self.module_selector.select_modules(capabilities, constraints)
        logger.info(f"Selected modules: {[m.name for m in modules]}")
        
        # Resolve dependencies
        modules = await self.dependency_resolver.resolve_dependencies(modules)
        logger.info(f"After dependency resolution: {[m.name for m in modules]}")
        
        # Optimize requirements
        requirements = await self.requirement_optimizer.optimize_requirements({
            "intents": intents,
            "capabilities": capabilities,
            "modules": modules,
            "constraints": constraints
        })
        
        # Validate requirements
        validation = await self.requirement_validator.validate_requirements(requirements)
        if not validation.is_valid:
            logger.warning(f"Validation issues: {validation.issues}")
            logger.info(f"Suggestions: {validation.suggestions}")
        
        return MappedRequirements(
            intents=requirements["intents"],
            capabilities=requirements["capabilities"],
            modules=requirements["modules"],
            constraints=requirements["constraints"],
            metadata={
                "validation": validation,
                "original_request": request,
                "context": context
            }
        )
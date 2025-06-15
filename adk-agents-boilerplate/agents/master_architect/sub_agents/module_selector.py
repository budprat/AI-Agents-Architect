"""Module Selector Sub-Agent for Master Architect V2.0"""

from typing import Dict, Any, List, Optional, Tuple
import logging
from agents.master_architect.sub_agents.base_sub_agent import BaseSubAgent

logger = logging.getLogger(__name__)


class ModuleSelectorAgent(BaseSubAgent):
    """
    Specialized agent for selecting and configuring appropriate modules.
    Analyzes requirements to recommend optimal module combinations.
    """
    
    def __init__(self):
        super().__init__(
            name="module_selector",
            model="gemini-2.0-flash",
            temperature=0.4  # Balanced for creative yet logical selection
        )
        
        # Module compatibility matrix
        self.compatibility_matrix = {
            "ethical_scaffolding": {
                "compatible": ["all"],
                "enhances": ["emotional_intelligence", "medical_triage"],
                "required_for": ["healthcare", "finance", "legal"]
            },
            "emotional_intelligence": {
                "compatible": ["all"],
                "enhances": ["ethical_scaffolding", "continuous_learning"],
                "required_for": ["customer_service", "mental_health", "education"]
            },
            "rag": {
                "compatible": ["all"],
                "enhances": ["continuous_learning", "multimodal"],
                "required_for": ["knowledge_base", "research", "documentation"]
            },
            "streaming": {
                "compatible": ["all"],
                "enhances": ["multimodal", "code_execution"],
                "required_for": ["real_time", "large_scale", "live_data"]
            },
            "multimodal": {
                "compatible": ["all"],
                "enhances": ["rag", "creative_continuity"],
                "required_for": ["visual_analysis", "design", "multimedia"]
            },
            "mcp": {
                "compatible": ["all"],
                "enhances": ["code_execution", "rag"],
                "required_for": ["integration", "external_tools", "automation"]
            },
            "sacred_space_controller": {
                "compatible": ["all"],
                "enhances": ["multi_agent_orchestration", "continuous_learning"],
                "required_for": ["isolation", "security", "experimentation"]
            }
        }
        
        # Module performance profiles
        self.performance_profiles = {
            "ethical_scaffolding": {"overhead": "low", "memory": "medium", "latency": "5ms"},
            "emotional_intelligence": {"overhead": "medium", "memory": "high", "latency": "10ms"},
            "rag": {"overhead": "high", "memory": "very_high", "latency": "50ms"},
            "streaming": {"overhead": "low", "memory": "low", "latency": "1ms"},
            "multimodal": {"overhead": "high", "memory": "very_high", "latency": "100ms"},
            "code_execution": {"overhead": "medium", "memory": "medium", "latency": "variable"},
            "continuous_learning": {"overhead": "medium", "memory": "high", "latency": "20ms"},
            "mcp": {"overhead": "low", "memory": "low", "latency": "network_dependent"}
        }
    
    def get_description(self) -> str:
        return "Selects and configures optimal module combinations based on requirements"
    
    def get_instruction(self) -> str:
        return """You are a Module Configuration Expert specializing in optimal capability selection.

Your responsibilities:
1. Analyze requirements to identify needed capabilities
2. Recommend appropriate modules from the available library
3. Ensure module compatibility and synergy
4. Configure module parameters for the specific use case
5. Optimize for performance and resource usage
6. Document module dependencies and interactions

Decision criteria:
- Functionality: Does the module provide needed capabilities?
- Performance: What is the computational overhead?
- Compatibility: Will it work well with other selected modules?
- Necessity: Is it essential or nice-to-have?
- Resource usage: Memory, CPU, and latency implications

Only suggest modules that add clear, measurable value."""
    
    async def process(self, 
                     context: Dict[str, Any], 
                     user_input: str,
                     available_modules: Optional[Dict[str, Any]] = None,
                     **kwargs) -> Dict[str, Any]:
        """
        Select and configure appropriate modules.
        
        Args:
            context: Current workflow context with requirements
            user_input: User's module preferences or description
            available_modules: Available module definitions
            
        Returns:
            Module selection and configuration
        """
        # Extract requirements from context
        requirements = self._extract_requirements_from_context(context)
        
        # Generate module recommendations
        recommendations = await self._generate_recommendations(
            requirements=requirements,
            user_input=user_input,
            available_modules=available_modules
        )
        
        # Check compatibility
        compatibility_issues = await self._check_compatibility(recommendations)
        
        # Optimize selection
        optimized_selection = await self._optimize_selection(
            recommendations=recommendations,
            requirements=requirements,
            compatibility_issues=compatibility_issues
        )
        
        # Configure modules
        configurations = await self._configure_modules(
            selected_modules=optimized_selection,
            requirements=requirements
        )
        
        # Calculate resource impact
        resource_impact = await self._calculate_resource_impact(optimized_selection)
        
        return self.format_response(
            content=f"Selected {len(optimized_selection)} modules optimized for your requirements",
            metadata={
                "selected_modules": optimized_selection,
                "configurations": configurations,
                "compatibility_report": compatibility_issues,
                "resource_impact": resource_impact,
                "recommendations": recommendations,
                "selection_rationale": await self._generate_rationale(
                    selected=optimized_selection,
                    requirements=requirements
                )
            }
        )
    
    def _extract_requirements_from_context(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Extract relevant requirements from workflow context."""
        return {
            "domain": context.get("domain", "general"),
            "scale": context.get("requirements", {}).get("scale", "medium"),
            "performance_needs": context.get("requirements", {}).get("performance", {}),
            "ethical_config": context.get("ethical_config", {}),
            "output_format": context.get("output_format", {}),
            "compliance": context.get("requirements", {}).get("compliance", []),
            "special_features": context.get("requirements", {}).get("features", [])
        }
    
    async def _generate_recommendations(self,
                                      requirements: Dict[str, Any],
                                      user_input: str,
                                      available_modules: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate module recommendations based on requirements."""
        recommendations = []
        
        # Always recommend ethical scaffolding for regulated domains
        if requirements["domain"] in ["healthcare", "finance", "legal"]:
            recommendations.append({
                "module": "ethical_scaffolding",
                "priority": "required",
                "reason": f"Mandatory for {requirements['domain']} compliance"
            })
        
        # Domain-specific recommendations
        domain_modules = {
            "healthcare": ["medical_triage", "continuous_learning", "emotional_intelligence"],
            "finance": ["financial_risk", "legal_analyzer", "streaming"],
            "education": ["emotional_intelligence", "multimodal", "continuous_learning"],
            "creative": ["creative_continuity", "multimodal", "emotional_intelligence"],
            "research": ["rag", "continuous_learning", "mcp"],
            "customer_service": ["emotional_intelligence", "streaming", "continuous_learning"]
        }
        
        if requirements["domain"] in domain_modules:
            for module in domain_modules[requirements["domain"]]:
                recommendations.append({
                    "module": module,
                    "priority": "recommended",
                    "reason": f"Enhances {requirements['domain']} capabilities"
                })
        
        # Scale-based recommendations
        if requirements["scale"] in ["large", "enterprise"]:
            scale_modules = ["streaming", "sacred_space_controller", "multi_agent_orchestration"]
            for module in scale_modules:
                if not any(r["module"] == module for r in recommendations):
                    recommendations.append({
                        "module": module,
                        "priority": "recommended",
                        "reason": f"Optimizes for {requirements['scale']} scale operations"
                    })
        
        # Feature-based recommendations
        if "real-time" in str(requirements.get("special_features", [])).lower():
            recommendations.append({
                "module": "streaming",
                "priority": "required",
                "reason": "Enables real-time processing"
            })
        
        if "visual" in user_input.lower() or "image" in user_input.lower():
            recommendations.append({
                "module": "multimodal",
                "priority": "recommended",
                "reason": "Enables visual content processing"
            })
        
        # Remove duplicates while preserving order and priority
        seen = set()
        unique_recommendations = []
        for rec in recommendations:
            if rec["module"] not in seen:
                seen.add(rec["module"])
                unique_recommendations.append(rec)
        
        return unique_recommendations
    
    async def _check_compatibility(self, 
                                  recommendations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check compatibility between recommended modules."""
        issues = []
        module_names = [r["module"] for r in recommendations]
        
        for i, module1 in enumerate(module_names):
            for module2 in module_names[i+1:]:
                # Check if modules are compatible
                compat_info = self.compatibility_matrix.get(module1, {})
                
                # Check for incompatibilities (none in current matrix, but check anyway)
                if "incompatible" in compat_info and module2 in compat_info["incompatible"]:
                    issues.append({
                        "type": "incompatibility",
                        "modules": [module1, module2],
                        "severity": "high",
                        "resolution": f"Choose either {module1} or {module2}"
                    })
                
                # Check for enhancements
                if "enhances" in compat_info and module2 in compat_info["enhances"]:
                    issues.append({
                        "type": "synergy",
                        "modules": [module1, module2],
                        "severity": "info",
                        "resolution": f"{module1} enhances {module2} - good combination"
                    })
        
        return issues
    
    async def _optimize_selection(self,
                                recommendations: List[Dict[str, Any]],
                                requirements: Dict[str, Any],
                                compatibility_issues: List[Dict[str, Any]]) -> List[str]:
        """Optimize module selection based on all factors."""
        # Start with required modules
        selected = [
            r["module"] for r in recommendations 
            if r["priority"] == "required"
        ]
        
        # Add recommended modules based on resource budget
        resource_budget = self._get_resource_budget(requirements.get("scale", "medium"))
        current_impact = await self._calculate_resource_impact(selected)
        
        for rec in recommendations:
            if rec["priority"] == "recommended" and rec["module"] not in selected:
                # Check if adding this module stays within budget
                test_selection = selected + [rec["module"]]
                test_impact = await self._calculate_resource_impact(test_selection)
                
                if self._within_budget(test_impact, resource_budget):
                    selected.append(rec["module"])
                    current_impact = test_impact
        
        # Ensure we have synergistic combinations
        selected = self._enhance_with_synergies(selected, compatibility_issues)
        
        return selected
    
    def _get_resource_budget(self, scale: str) -> Dict[str, Any]:
        """Get resource budget based on scale."""
        budgets = {
            "small": {"memory": "2GB", "latency": "100ms", "cpu": "2 cores"},
            "medium": {"memory": "8GB", "latency": "50ms", "cpu": "4 cores"},
            "large": {"memory": "32GB", "latency": "20ms", "cpu": "8 cores"},
            "enterprise": {"memory": "128GB", "latency": "10ms", "cpu": "32 cores"}
        }
        return budgets.get(scale, budgets["medium"])
    
    async def _calculate_resource_impact(self, modules: List[str]) -> Dict[str, Any]:
        """Calculate cumulative resource impact of selected modules."""
        total_latency = 0
        memory_levels = []
        
        for module in modules:
            profile = self.performance_profiles.get(module, {})
            
            # Add latencies
            latency_str = profile.get("latency", "0ms")
            if "ms" in latency_str and latency_str != "variable" and latency_str != "network_dependent":
                total_latency += int(latency_str.replace("ms", ""))
            
            # Track memory usage
            memory_levels.append(profile.get("memory", "low"))
        
        # Determine overall memory usage
        memory_map = {"low": 1, "medium": 2, "high": 3, "very_high": 4}
        max_memory = max((memory_map.get(m, 1) for m in memory_levels), default=1)
        memory_usage = {1: "low", 2: "medium", 3: "high", 4: "very_high"}[max_memory]
        
        return {
            "total_latency": f"{total_latency}ms",
            "memory_usage": memory_usage,
            "module_count": len(modules),
            "estimated_overhead": self._estimate_overhead(modules)
        }
    
    def _estimate_overhead(self, modules: List[str]) -> str:
        """Estimate overall system overhead."""
        overhead_scores = {"low": 1, "medium": 2, "high": 3}
        total_score = sum(
            overhead_scores.get(
                self.performance_profiles.get(m, {}).get("overhead", "low"), 
                1
            ) 
            for m in modules
        )
        
        avg_score = total_score / len(modules) if modules else 1
        
        if avg_score < 1.5:
            return "low"
        elif avg_score < 2.5:
            return "medium"
        else:
            return "high"
    
    def _within_budget(self, impact: Dict[str, Any], budget: Dict[str, Any]) -> bool:
        """Check if resource impact is within budget."""
        # Simplified check - in production would be more sophisticated
        memory_map = {"low": 1, "medium": 2, "high": 3, "very_high": 4}
        budget_memory = {"2GB": 1, "8GB": 2, "32GB": 3, "128GB": 4}
        
        impact_level = memory_map.get(impact["memory_usage"], 2)
        budget_level = budget_memory.get(budget["memory"], 2)
        
        return impact_level <= budget_level
    
    def _enhance_with_synergies(self, 
                               selected: List[str],
                               compatibility_issues: List[Dict[str, Any]]) -> List[str]:
        """Enhance selection with synergistic modules."""
        # Find synergies in compatibility report
        synergies = [
            issue for issue in compatibility_issues 
            if issue["type"] == "synergy"
        ]
        
        # Add modules that enhance already selected ones
        for synergy in synergies:
            modules = synergy["modules"]
            # If one module is selected, consider adding the other
            if modules[0] in selected and modules[1] not in selected:
                # Check if it's not too resource intensive
                if self._is_lightweight(modules[1]):
                    selected.append(modules[1])
            elif modules[1] in selected and modules[0] not in selected:
                if self._is_lightweight(modules[0]):
                    selected.append(modules[0])
        
        return selected
    
    def _is_lightweight(self, module: str) -> bool:
        """Check if a module is lightweight enough to add as enhancement."""
        profile = self.performance_profiles.get(module, {})
        return profile.get("overhead") in ["low", "medium"]
    
    async def _configure_modules(self,
                               selected_modules: List[str],
                               requirements: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """Generate configurations for selected modules."""
        configurations = {}
        
        for module in selected_modules:
            config = await self._generate_module_config(module, requirements)
            configurations[module] = config
        
        return configurations
    
    async def _generate_module_config(self, 
                                    module: str,
                                    requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Generate configuration for a specific module."""
        # Base configurations
        configs = {
            "ethical_scaffolding": {
                "bias_detection_level": "high" if requirements["domain"] in ["healthcare", "hiring"] else "medium",
                "monitoring_frequency": "real-time",
                "compliance_mode": requirements.get("compliance", [])
            },
            "emotional_intelligence": {
                "emotion_detection": True,
                "tone": requirements.get("ethical_config", {}).get("tone", "neutral"),
                "empathy_level": "high" if requirements["domain"] == "mental_health" else "medium"
            },
            "rag": {
                "vector_size": 1536,
                "chunk_size": 1000,
                "overlap": 200,
                "retrieval_k": 5 if requirements["scale"] == "small" else 10
            },
            "streaming": {
                "buffer_size": "1MB" if requirements["scale"] == "small" else "10MB",
                "chunk_processing": True,
                "parallel_streams": 2 if requirements["scale"] == "small" else 8
            },
            "continuous_learning": {
                "learning_rate": 0.001,
                "feedback_collection": True,
                "update_frequency": "daily" if requirements["scale"] == "large" else "weekly"
            }
        }
        
        return configs.get(module, {"auto_configured": True})
    
    async def _generate_rationale(self,
                                selected: List[str],
                                requirements: Dict[str, Any]) -> str:
        """Generate explanation for module selection."""
        rationale = f"For your {requirements['domain']} agent at {requirements['scale']} scale:\n\n"
        
        rationale += f"Selected {len(selected)} modules:\n"
        
        for module in selected:
            # Get reason from compatibility matrix
            reasons = []
            
            if requirements["domain"] in self.compatibility_matrix.get(module, {}).get("required_for", []):
                reasons.append(f"required for {requirements['domain']}")
            
            if module in ["ethical_scaffolding"] and requirements.get("compliance"):
                reasons.append("ensures compliance")
            
            if module == "streaming" and requirements["scale"] in ["large", "enterprise"]:
                reasons.append("handles high throughput")
            
            reason_str = " and ".join(reasons) if reasons else "enhances capabilities"
            rationale += f"- {module}: {reason_str}\n"
        
        return rationale
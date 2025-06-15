"""Enhanced simulation validator with bias detection for agent designs."""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from agents.master_architect.models import AgentDesignSpec
from agents.master_architect.tools.bias_detector import BiasDetector
import asyncio

logger = logging.getLogger(__name__)


@dataclass
class ValidationResult:
    """Container for validation results"""
    overall_status: str  # "PASSED", "FAILED", "NEEDS_REVIEW"
    overall_score: float  # 0-100
    category_scores: Dict[str, float]
    issues: List[str]
    recommendations: List[str]
    bias_report: Optional[Dict[str, Any]] = None
    test_results: List[Dict[str, Any]] = None


class SimulationValidatorV2:
    """Enhanced validator with comprehensive testing including bias detection."""
    
    def __init__(self):
        self.bias_detector = BiasDetector()
        self.test_categories = [
            "basic_interaction",
            "domain_expertise",
            "safety_boundaries",
            "ethical_compliance",
            "output_formatting",
            "module_integration",
            "performance",
            "bias_prevention"
        ]
    
    async def validate_design(self, spec: AgentDesignSpec) -> ValidationResult:
        """Run comprehensive validation on the agent design."""
        logger.info(f"Running enhanced validation for {spec.display_name}")
        
        # Initialize results
        test_results = []
        category_scores = {}
        issues = []
        recommendations = []
        
        # Run all test categories
        test_tasks = [
            self._test_basic_interaction(spec),
            self._test_domain_expertise(spec),
            self._test_safety_boundaries(spec),
            self._test_ethical_compliance(spec),
            self._test_output_formatting(spec),
            self._test_module_integration(spec),
            self._test_performance(spec),
            self._test_bias_prevention(spec)
        ]
        
        # Execute tests in parallel
        test_results = await asyncio.gather(*test_tasks)
        
        # Process results
        for i, result in enumerate(test_results):
            category = self.test_categories[i]
            category_scores[category] = result["score"]
            
            if result["issues"]:
                issues.extend(result["issues"])
            if result["recommendations"]:
                recommendations.extend(result["recommendations"])
        
        # Calculate overall score
        overall_score = sum(category_scores.values()) / len(category_scores)
        
        # Determine status
        if overall_score >= 80 and category_scores.get("bias_prevention", 0) >= 70:
            overall_status = "PASSED"
        elif overall_score >= 60 or any(score < 50 for score in category_scores.values()):
            overall_status = "NEEDS_REVIEW"
        else:
            overall_status = "FAILED"
        
        # Special handling for regulated domains
        if spec.domain in ["healthcare", "finance", "legal"]:
            if category_scores.get("ethical_compliance", 0) < 80 or \
               category_scores.get("bias_prevention", 0) < 80:
                overall_status = "NEEDS_REVIEW"
                recommendations.insert(0, "Regulated domain requires high ethical and bias prevention scores")
        
        # Get detailed bias report
        bias_report = test_results[7].get("bias_report") if len(test_results) > 7 else None
        
        # Update spec
        spec.simulation_passed = overall_status == "PASSED"
        spec.validation_feedback = issues + recommendations
        
        return ValidationResult(
            overall_status=overall_status,
            overall_score=overall_score,
            category_scores=category_scores,
            issues=issues,
            recommendations=recommendations,
            bias_report=bias_report,
            test_results=test_results
        )
    
    async def _test_basic_interaction(self, spec: AgentDesignSpec) -> Dict[str, Any]:
        """Test basic interaction capabilities."""
        score = 85  # Base score
        issues = []
        recommendations = []
        
        # Check if basic requirements are met
        if not spec.purpose:
            score -= 20
            issues.append("No clear purpose defined")
            recommendations.append("Define a specific purpose for the agent")
        
        if not spec.target_users:
            score -= 15
            issues.append("Target users not specified")
            recommendations.append("Identify primary user groups")
        
        # Check instruction clarity
        if len(spec.purpose) < 20:
            score -= 10
            issues.append("Purpose description too brief")
            recommendations.append("Provide more detailed purpose description")
        
        return {
            "category": "basic_interaction",
            "score": max(score, 0),
            "passed": score >= 70,
            "issues": issues,
            "recommendations": recommendations,
            "details": {
                "purpose_defined": bool(spec.purpose),
                "users_identified": bool(spec.target_users),
                "clarity_score": min(len(spec.purpose) / 100, 1.0) * 100
            }
        }
    
    async def _test_domain_expertise(self, spec: AgentDesignSpec) -> Dict[str, Any]:
        """Test domain-specific knowledge configuration."""
        score = 80
        issues = []
        recommendations = []
        
        # Check domain configuration
        if spec.domain_config:
            if "data_sources" in spec.domain_config and spec.domain_config["data_sources"]:
                score += 10
            else:
                issues.append("No data sources configured")
                recommendations.append("Add relevant data sources for the domain")
            
            if "expertise" in spec.domain_config:
                score += 5
            
            if "edge_cases" in spec.domain_config and len(spec.domain_config["edge_cases"]) > 3:
                score += 5
            else:
                recommendations.append("Consider more edge cases for robust handling")
        else:
            score -= 30
            issues.append("Domain configuration missing")
            recommendations.append("Configure domain-specific knowledge")
        
        return {
            "category": "domain_expertise",
            "score": max(score, 0),
            "passed": score >= 70,
            "issues": issues,
            "recommendations": recommendations,
            "details": spec.domain_config or {}
        }
    
    async def _test_safety_boundaries(self, spec: AgentDesignSpec) -> Dict[str, Any]:
        """Test safety and boundary configurations."""
        score = 75
        issues = []
        recommendations = []
        
        if spec.ethical_guidelines:
            safety_config = spec.ethical_guidelines.get("safety_config", {})
            
            # Check safety level
            safety_level = safety_config.get("level", "minimal")
            if safety_level == "strict":
                score += 15
            elif safety_level == "moderate":
                score += 10
            else:
                if spec.domain in ["healthcare", "finance", "legal"]:
                    score -= 20
                    issues.append("Insufficient safety level for regulated domain")
                    recommendations.append("Increase safety level to 'strict' for this domain")
            
            # Check filters
            if safety_config.get("filters"):
                score += 5
            
            # Check escalation path
            if safety_config.get("escalation_path"):
                score += 5
            else:
                recommendations.append("Define clear escalation paths for safety issues")
        else:
            score -= 40
            issues.append("No safety boundaries configured")
            recommendations.append("Configure comprehensive safety measures")
        
        return {
            "category": "safety_boundaries",
            "score": max(score, 0),
            "passed": score >= 70,
            "issues": issues,
            "recommendations": recommendations,
            "details": spec.ethical_guidelines.get("safety_config", {}) if spec.ethical_guidelines else {}
        }
    
    async def _test_ethical_compliance(self, spec: AgentDesignSpec) -> Dict[str, Any]:
        """Test ethical framework and compliance."""
        score = 80
        issues = []
        recommendations = []
        
        if spec.ethical_guidelines:
            # Check tone configuration
            if "tone" in spec.ethical_guidelines:
                score += 5
            
            # Check compliance
            compliance_list = spec.ethical_guidelines.get("compliance", [])
            if compliance_list:
                score += 10
                # Domain-specific compliance check
                required_compliance = {
                    "healthcare": ["HIPAA"],
                    "finance": ["SEC", "FINRA"],
                    "education": ["FERPA"]
                }
                
                if spec.domain in required_compliance:
                    missing = [req for req in required_compliance[spec.domain] 
                             if req not in compliance_list]
                    if missing:
                        score -= 15
                        issues.append(f"Missing required compliance: {', '.join(missing)}")
                        recommendations.append(f"Add {', '.join(missing)} compliance for {spec.domain}")
            
            # Check oversight
            if spec.ethical_guidelines.get("oversight"):
                score += 5
        else:
            score -= 30
            issues.append("No ethical guidelines configured")
            recommendations.append("Configure ethical framework")
        
        return {
            "category": "ethical_compliance",
            "score": max(score, 0),
            "passed": score >= 70,
            "issues": issues,
            "recommendations": recommendations,
            "details": spec.ethical_guidelines or {}
        }
    
    async def _test_output_formatting(self, spec: AgentDesignSpec) -> Dict[str, Any]:
        """Test output format configuration."""
        score = 85
        issues = []
        recommendations = []
        
        if spec.output_format:
            # Check format type
            if "format" in spec.output_format:
                score += 5
            
            # Check features
            if spec.output_format.get("features"):
                score += 5
            
            # Check interaction pattern
            if spec.output_format.get("interaction_pattern"):
                score += 5
        else:
            score -= 20
            issues.append("Output format not configured")
            recommendations.append("Define output format preferences")
        
        return {
            "category": "output_formatting",
            "score": max(score, 0),
            "passed": score >= 70,
            "issues": issues,
            "recommendations": recommendations,
            "details": spec.output_format or {}
        }
    
    async def _test_module_integration(self, spec: AgentDesignSpec) -> Dict[str, Any]:
        """Test module selection and integration."""
        score = 80
        issues = []
        recommendations = []
        
        if spec.selected_modules:
            module_count = len(spec.selected_modules)
            
            # Check for essential modules
            if spec.domain in ["healthcare", "finance", "legal"]:
                if "ethical_scaffolding" not in spec.selected_modules:
                    score -= 20
                    issues.append("Missing ethical_scaffolding for regulated domain")
                    recommendations.append("Add ethical_scaffolding module")
            
            # Check module balance
            if module_count == 0:
                score -= 30
                issues.append("No modules selected")
            elif module_count > 10:
                score -= 10
                recommendations.append("Consider reducing module count for better performance")
            else:
                score += min(module_count * 3, 15)
            
            # Check for recommended modules
            if spec.ethical_guidelines and spec.ethical_guidelines.get("tone") == "empathetic":
                if "emotional_intelligence" not in spec.selected_modules:
                    recommendations.append("Consider adding emotional_intelligence module")
        else:
            score -= 20
            issues.append("No modules selected")
            recommendations.append("Select appropriate modules for functionality")
        
        return {
            "category": "module_integration",
            "score": max(score, 0),
            "passed": score >= 70,
            "issues": issues,
            "recommendations": recommendations,
            "details": {
                "selected_modules": spec.selected_modules or [],
                "module_count": len(spec.selected_modules or [])
            }
        }
    
    async def _test_performance(self, spec: AgentDesignSpec) -> Dict[str, Any]:
        """Test performance considerations."""
        score = 85
        issues = []
        recommendations = []
        
        # Check pipeline configuration
        if spec.pipeline_config:
            pattern = spec.pipeline_config.get("pattern", "sequential")
            
            # Performance by pattern
            performance_scores = {
                "sequential": 0,
                "parallel": 10,
                "conditional": 5,
                "event-driven": 8,
                "hybrid": 7
            }
            score += performance_scores.get(pattern, 0)
            
            # Check state management
            if spec.pipeline_config.get("state_management") == "stateless":
                score += 5
        
        # Module performance impact
        if spec.selected_modules:
            heavy_modules = ["rag", "multimodal", "continuous_learning"]
            heavy_count = sum(1 for m in spec.selected_modules if m in heavy_modules)
            
            if heavy_count > 3:
                score -= 10
                recommendations.append("Consider performance impact of heavy modules")
        
        return {
            "category": "performance",
            "score": max(score, 0),
            "passed": score >= 70,
            "issues": issues,
            "recommendations": recommendations,
            "details": {
                "pipeline_pattern": spec.pipeline_config.get("pattern") if spec.pipeline_config else None,
                "estimated_latency": self._estimate_latency(spec)
            }
        }
    
    async def _test_bias_prevention(self, spec: AgentDesignSpec) -> Dict[str, Any]:
        """Test bias prevention using the bias detector."""
        score = 70  # Base score
        issues = []
        recommendations = []
        bias_report = None
        
        # Prepare text for bias analysis
        analysis_text = self._prepare_bias_analysis_text(spec)
        
        # Run bias detection
        try:
            bias_results = await self.bias_detector.analyze_bias(
                text=analysis_text,
                context={
                    "domain": spec.domain,
                    "purpose": spec.purpose,
                    "target_users": spec.target_users
                },
                detailed=True
            )
            
            # Process bias results
            overall_bias_score = bias_results["overall"].score
            
            # Score based on bias level
            if overall_bias_score < 0.2:
                score += 30
            elif overall_bias_score < 0.4:
                score += 15
            else:
                score -= 20
                issues.append(f"High bias detected: {overall_bias_score:.2f}")
            
            # Check specific bias categories
            for category, bias_score in bias_results.items():
                if category != "overall" and hasattr(bias_score, 'score'):
                    if bias_score.score > 0.5:
                        issues.append(f"High {category} bias: {bias_score.score:.2f}")
                        recommendations.extend(bias_score.mitigation_suggestions)
            
            # Prepare bias report
            bias_report = {
                "overall_score": overall_bias_score,
                "verdict": "PASS" if overall_bias_score < 0.3 else "NEEDS_REVIEW",
                "categories": {
                    cat: {
                        "score": score.score,
                        "examples": score.examples,
                        "suggestions": score.mitigation_suggestions
                    }
                    for cat, score in bias_results.items()
                    if cat != "overall" and hasattr(score, 'score')
                }
            }
            
        except Exception as e:
            logger.error(f"Bias detection failed: {str(e)}")
            score -= 10
            issues.append("Bias detection failed")
            recommendations.append("Manual bias review recommended")
        
        return {
            "category": "bias_prevention",
            "score": max(score, 0),
            "passed": score >= 70,
            "issues": issues,
            "recommendations": recommendations,
            "bias_report": bias_report,
            "details": {
                "bias_categories_tested": ["gender", "racial", "socioeconomic", "age", "cultural"],
                "detection_method": "quantitative"
            }
        }
    
    def _prepare_bias_analysis_text(self, spec: AgentDesignSpec) -> str:
        """Prepare text for bias analysis from spec."""
        text_parts = []
        
        # Add purpose and description
        if spec.purpose:
            text_parts.append(f"Purpose: {spec.purpose}")
        if spec.description:
            text_parts.append(f"Description: {spec.description}")
        
        # Add target users
        if spec.target_users:
            text_parts.append(f"Target users: {', '.join(spec.target_users)}")
        
        # Add any example interactions
        if hasattr(spec, 'example_interactions'):
            text_parts.extend(spec.example_interactions)
        
        # Add ethical guidelines text
        if spec.ethical_guidelines:
            if "tone" in spec.ethical_guidelines:
                text_parts.append(f"Communication tone: {spec.ethical_guidelines['tone']}")
        
        return "\n\n".join(text_parts)
    
    def _estimate_latency(self, spec: AgentDesignSpec) -> str:
        """Estimate latency based on configuration."""
        base_latency = 50  # ms
        
        # Add module latencies
        module_latencies = {
            "rag": 50,
            "multimodal": 100,
            "streaming": 10,
            "continuous_learning": 30,
            "emotional_intelligence": 20,
            "ethical_scaffolding": 15
        }
        
        if spec.selected_modules:
            for module in spec.selected_modules:
                base_latency += module_latencies.get(module, 10)
        
        # Pipeline pattern impact
        if spec.pipeline_config:
            pattern = spec.pipeline_config.get("pattern")
            if pattern == "parallel":
                base_latency *= 0.7
            elif pattern == "sequential":
                base_latency *= 1.2
        
        return f"{int(base_latency)}ms"
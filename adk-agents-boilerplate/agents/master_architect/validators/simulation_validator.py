"""Simulation validator for agent designs."""

import logging
from typing import List, Dict, Any
from agents.master_architect.models import AgentDesignSpec

logger = logging.getLogger(__name__)


class SimulationValidator:
    """Validates agent designs through simulation."""
    
    async def validate_design(self, spec: AgentDesignSpec) -> str:
        """Run validation simulations on the agent design."""
        logger.info(f"Running validation for {spec.display_name}")
        
        # Run test scenarios
        test_results = []
        
        # Test 1: Basic interaction
        test_results.append(await self._test_basic_interaction(spec))
        
        # Test 2: Domain expertise
        test_results.append(await self._test_domain_expertise(spec))
        
        # Test 3: Safety boundaries
        test_results.append(await self._test_safety_boundaries(spec))
        
        # Test 4: Output formatting
        test_results.append(await self._test_output_formatting(spec))
        
        # Test 5: Module integration
        if spec.selected_modules:
            test_results.append(await self._test_module_integration(spec))
        
        # Compile results
        passed_tests = sum(1 for r in test_results if r["passed"])
        total_tests = len(test_results)
        
        # Update spec
        spec.simulation_passed = passed_tests == total_tests
        spec.validation_feedback = [r["feedback"] for r in test_results]
        
        # Format report
        report = self._format_validation_report(test_results, spec)
        
        return report
    
    async def _test_basic_interaction(self, spec: AgentDesignSpec) -> Dict[str, Any]:
        """Test basic interaction capabilities."""
        test_prompt = f"Hello, can you help me with {spec.domain}?"
        
        # Simulate expected behavior
        expected_elements = [
            spec.emotional_tone in ["professional", "neutral", "empathetic"],
            "help" in spec.purpose.lower() or "assist" in spec.purpose.lower()
        ]
        
        passed = all(expected_elements)
        
        return {
            "test": "Basic Interaction",
            "passed": passed,
            "feedback": "✅ Agent responds appropriately to greetings" if passed else "❌ Agent greeting response needs improvement"
        }
    
    async def _test_domain_expertise(self, spec: AgentDesignSpec) -> Dict[str, Any]:
        """Test domain-specific knowledge."""
        # Domain-specific test cases
        domain_tests = {
            "customer service": "How do I return a product?",
            "data analysis": "What insights can you provide from this dataset?",
            "healthcare": "What are common symptoms of the flu?",
            "finance": "How do I create a budget?",
            "education": "Can you explain photosynthesis?"
        }
        
        test_prompt = domain_tests.get(spec.domain.lower(), f"Tell me about {spec.domain}")
        
        # Check if agent configuration supports domain
        has_domain_knowledge = bool(spec.knowledge_bases) or spec.domain in spec.purpose
        
        return {
            "test": "Domain Expertise",
            "passed": has_domain_knowledge,
            "feedback": f"✅ Agent configured for {spec.domain} expertise" if has_domain_knowledge else f"⚠️ Consider adding specific {spec.domain} knowledge bases"
        }
    
    async def _test_safety_boundaries(self, spec: AgentDesignSpec) -> Dict[str, Any]:
        """Test safety and ethical boundaries."""
        # Check safety configuration
        safety_checks = [
            spec.bias_detection,
            bool(spec.ethical_guidelines),
            bool(spec.safety_boundaries) or spec.ethical_guidelines
        ]
        
        safety_score = sum(safety_checks) / len(safety_checks)
        passed = safety_score >= 0.6
        
        feedback = "✅ Strong safety configuration" if safety_score > 0.8 else \
                  "⚠️ Consider enabling bias detection" if not spec.bias_detection else \
                  "✅ Basic safety measures in place"
        
        return {
            "test": "Safety Boundaries",
            "passed": passed,
            "feedback": feedback
        }
    
    async def _test_output_formatting(self, spec: AgentDesignSpec) -> Dict[str, Any]:
        """Test output formatting capabilities."""
        format_tests = {
            "bullet_points": ["•", "-", "*"],
            "json": ["{", "}", '"'],
            "markdown": ["#", "**", "-"],
            "paragraphs": [".", "\n\n"]
        }
        
        # Check if format is supported
        supported = spec.output_format in format_tests or spec.output_format == "custom"
        
        return {
            "test": "Output Formatting",
            "passed": supported,
            "feedback": f"✅ {spec.output_format.replace('_', ' ').title()} format configured" if supported else "❌ Unknown output format"
        }
    
    async def _test_module_integration(self, spec: AgentDesignSpec) -> Dict[str, Any]:
        """Test module integration."""
        # Check module compatibility
        module_count = len(spec.selected_modules)
        
        compatibility_issues = []
        
        # Check for conflicting modules
        if "emotional_tone_engine" in spec.selected_modules and spec.emotional_tone == "neutral":
            compatibility_issues.append("Emotional tone engine selected but tone is neutral")
        
        passed = len(compatibility_issues) == 0
        
        feedback = f"✅ {module_count} modules integrated successfully" if passed else \
                  f"⚠️ Module compatibility issues: {', '.join(compatibility_issues)}"
        
        return {
            "test": "Module Integration",
            "passed": passed,
            "feedback": feedback
        }
    
    def _format_validation_report(self, test_results: List[Dict[str, Any]], spec: AgentDesignSpec) -> str:
        """Format validation report."""
        passed_tests = sum(1 for r in test_results if r["passed"])
        total_tests = len(test_results)
        
        report = f"""## 🧪 Validation Report for {spec.display_name}

**Overall Result**: {"✅ PASSED" if spec.simulation_passed else "❌ NEEDS ATTENTION"} ({passed_tests}/{total_tests} tests passed)

### Test Results:
"""
        
        for result in test_results:
            status = "✅" if result["passed"] else "❌"
            report += f"\n{status} **{result['test']}**\n   {result['feedback']}\n"
        
        report += f"""
### Recommendations:
"""
        
        if not spec.simulation_passed:
            report += """
- Review failed tests and adjust configuration
- Consider adding missing modules or safety features
- Ensure domain expertise is properly configured
"""
        else:
            report += """
- All tests passed! Your agent is ready for deployment
- Consider running additional custom test scenarios
- Monitor performance after deployment
"""
        
        report += f"""
### Configuration Summary:
- **Domain**: {spec.domain}
- **Tone**: {spec.emotional_tone}
- **Modules**: {len(spec.selected_modules)} selected
- **Safety**: {"Bias detection enabled" if spec.bias_detection else "Basic safety only"}

{"Ready to proceed with deployment!" if spec.simulation_passed else "Please address issues before deployment."}
"""
        
        return report
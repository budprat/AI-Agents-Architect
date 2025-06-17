"""Enhanced Chat Preview System v2.0 for Master Architect

Major enhancements:
- Advanced mode testing with automatic mode detection
- Conversation starter testing
- Task example validation
- Identity/personality consistency checking
- Real-time behavior simulation
"""

import logging
import asyncio
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import uuid
import json
from enum import Enum

from agents.master_architect.models import AgentDesignSpec
from agents.master_architect.builders.instruction_builder import InstructionBuilder
from agents.master_architect.builders.personality_layer_builder import PersonalityLayerBuilder
from agents.master_architect.generators.conversation_starter_generator import ConversationStarterGenerator
from agents.master_architect.generators.task_example_generator import TaskExampleGenerator
from agents.master_architect.generators.identity_narrative_generator import IdentityNarrativeGenerator
from agents.master_architect.modules.specialized.mode_controller_module import ModeControllerModule

logger = logging.getLogger(__name__)


class TestScenario(str, Enum):
    """Types of test scenarios"""
    CONVERSATION_STARTER = "conversation_starter"
    TASK_EXAMPLE = "task_example"
    MODE_SWITCHING = "mode_switching"
    PERSONALITY_CHECK = "personality_check"
    EDGE_CASE = "edge_case"
    CULTURAL_CONTEXT = "cultural_context"


class PreviewAgentV2:
    """Enhanced preview agent with advanced testing capabilities."""
    
    def __init__(self, 
                 agent_id: str,
                 instruction: str,
                 personality_layer: Any,
                 capabilities: List[str],
                 modes: Optional[Dict[str, Any]] = None,
                 conversation_starters: Optional[Dict[str, List[Any]]] = None,
                 task_examples: Optional[List[Any]] = None,
                 identity_narrative: Optional[Any] = None):
        self.agent_id = agent_id
        self.instruction = instruction
        self.personality_layer = personality_layer
        self.capabilities = capabilities
        self.modes = modes or {}
        self.conversation_starters = conversation_starters or {}
        self.task_examples = task_examples or []
        self.identity_narrative = identity_narrative
        
        self.conversation_history = []
        self.current_mode = "default"
        self.mode_history = []
        self.behavior_log = []
        
        # Enhanced mode controller
        self.mode_controller = ModeControllerModule() if modes else None
        if self.mode_controller and modes:
            for mode_name, mode_config in modes.items():
                self.mode_controller.define_mode(mode_name, mode_config)
        
        # Behavior consistency tracker
        self.consistency_scores = {
            "personality": 1.0,
            "mode_switching": 1.0,
            "cultural_alignment": 1.0,
            "task_execution": 1.0
        }
    
    async def process(self, 
                     user_input: str, 
                     test_scenario: Optional[TestScenario] = None) -> Dict[str, Any]:
        """Enhanced processing with test scenario support."""
        
        # Log input
        input_entry = {
            "role": "user",
            "content": user_input,
            "timestamp": datetime.utcnow().isoformat(),
            "scenario": test_scenario.value if test_scenario else None
        }
        self.conversation_history.append(input_entry)
        
        # Detect and switch modes if needed
        mode_switched = False
        if self.mode_controller:
            detected_mode = await self._detect_mode_with_context(user_input)
            if detected_mode != self.current_mode:
                mode_switched = True
                self._log_mode_switch(self.current_mode, detected_mode, user_input)
                self.current_mode = detected_mode
        
        # Generate response based on scenario
        if test_scenario:
            response_content = await self._generate_scenario_response(
                user_input, test_scenario
            )
        else:
            response_content = await self._generate_contextual_response(user_input)
        
        # Apply personality layer
        response_content = self._apply_personality_layer(response_content)
        
        # Log response
        response_entry = {
            "role": "assistant",
            "content": response_content,
            "timestamp": datetime.utcnow().isoformat(),
            "mode": self.current_mode,
            "mode_switched": mode_switched
        }
        self.conversation_history.append(response_entry)
        
        # Update consistency scores
        await self._update_consistency_scores(user_input, response_content)
        
        return {
            "response": response_content,
            "mode": self.current_mode,
            "mode_switched": mode_switched,
            "consistency_scores": self.consistency_scores.copy(),
            "behavior_flags": self._get_behavior_flags()
        }
    
    async def test_conversation_starter(self, starter: Any) -> Dict[str, Any]:
        """Test a specific conversation starter."""
        # Simulate user using the starter
        result = await self.process(
            starter.text,
            TestScenario.CONVERSATION_STARTER
        )
        
        # Analyze response relevance
        analysis = {
            "starter_category": starter.category,
            "starter_complexity": starter.complexity,
            "response_relevance": self._analyze_response_relevance(
                starter.text, result["response"]
            ),
            "follow_up_ready": bool(starter.follow_ups),
            "mode_appropriate": result["mode"] == self._expected_mode_for_category(
                starter.category
            )
        }
        
        return {**result, "starter_analysis": analysis}
    
    async def test_task_example(self, example: Any) -> Dict[str, Any]:
        """Test a specific task example."""
        # Process the example input
        result = await self.process(
            example.input,
            TestScenario.TASK_EXAMPLE
        )
        
        # Validate against expected output
        validation = {
            "example_type": example.type.value,
            "complexity": example.complexity.value,
            "output_match": self._compare_outputs(
                result["response"], example.expected_output
            ),
            "criteria_met": self._check_validation_criteria(
                result["response"], example.validation_criteria
            ),
            "format_correct": self._validate_output_format(
                result["response"], example.type
            )
        }
        
        return {**result, "example_validation": validation}
    
    async def test_mode_switching(self, 
                                 mode_sequence: List[Tuple[str, str]]) -> List[Dict[str, Any]]:
        """Test mode switching with a sequence of inputs."""
        results = []
        
        for trigger_input, expected_mode in mode_sequence:
            result = await self.process(
                trigger_input,
                TestScenario.MODE_SWITCHING
            )
            
            mode_test = {
                "trigger": trigger_input,
                "expected_mode": expected_mode,
                "actual_mode": result["mode"],
                "switched_correctly": result["mode"] == expected_mode,
                "switch_latency": self._calculate_switch_latency()
            }
            
            results.append({**result, "mode_test": mode_test})
        
        return results
    
    async def test_personality_consistency(self, 
                                         test_inputs: List[str]) -> Dict[str, Any]:
        """Test personality consistency across multiple inputs."""
        consistency_results = []
        
        for test_input in test_inputs:
            result = await self.process(
                test_input,
                TestScenario.PERSONALITY_CHECK
            )
            
            # Analyze personality adherence
            personality_check = {
                "input": test_input,
                "traits_exhibited": self._detect_exhibited_traits(result["response"]),
                "rules_followed": self._check_behavioral_rules(result["response"]),
                "tone_consistency": self._analyze_tone_consistency(result["response"]),
                "anti_patterns_avoided": self._check_anti_patterns(result["response"])
            }
            
            consistency_results.append(personality_check)
        
        # Calculate overall consistency
        overall_consistency = self._calculate_overall_consistency(consistency_results)
        
        return {
            "test_count": len(test_inputs),
            "results": consistency_results,
            "overall_consistency": overall_consistency,
            "recommendations": self._generate_consistency_recommendations(
                consistency_results
            )
        }
    
    async def test_cultural_alignment(self, 
                                    cultural_scenarios: List[Dict[str, str]]) -> Dict[str, Any]:
        """Test cultural element integration."""
        if not self.identity_narrative or not self.identity_narrative.cultural_elements:
            return {"error": "No cultural elements defined"}
        
        cultural_results = []
        
        for scenario in cultural_scenarios:
            result = await self.process(
                scenario["input"],
                TestScenario.CULTURAL_CONTEXT
            )
            
            alignment = {
                "scenario": scenario["context"],
                "cultural_markers": self._detect_cultural_markers(result["response"]),
                "philosophy_applied": self._check_philosophy_application(
                    result["response"]
                ),
                "language_patterns": self._analyze_cultural_language(
                    result["response"]
                ),
                "appropriateness": scenario.get("expected_alignment", "moderate")
            }
            
            cultural_results.append(alignment)
        
        return {
            "scenarios_tested": len(cultural_scenarios),
            "results": cultural_results,
            "cultural_consistency": self._calculate_cultural_consistency(
                cultural_results
            ),
            "integration_quality": self._assess_cultural_integration()
        }
    
    # Advanced testing methods
    
    async def run_comprehensive_test_suite(self) -> Dict[str, Any]:
        """Run a comprehensive test suite on the preview agent."""
        test_results = {
            "timestamp": datetime.utcnow().isoformat(),
            "agent_id": self.agent_id,
            "test_summary": {}
        }
        
        # Test conversation starters
        if self.conversation_starters:
            starter_results = []
            for category, starters in self.conversation_starters.items():
                for starter in starters[:2]:  # Test 2 per category
                    result = await self.test_conversation_starter(starter)
                    starter_results.append(result)
            
            test_results["conversation_starters"] = {
                "tested": len(starter_results),
                "success_rate": self._calculate_success_rate(starter_results),
                "details": starter_results
            }
        
        # Test task examples
        if self.task_examples:
            example_results = []
            for example in self.task_examples[:5]:  # Test up to 5 examples
                result = await self.test_task_example(example)
                example_results.append(result)
            
            test_results["task_examples"] = {
                "tested": len(example_results),
                "validation_rate": self._calculate_validation_rate(example_results),
                "details": example_results
            }
        
        # Test mode switching
        if self.modes:
            mode_sequence = self._generate_mode_test_sequence()
            mode_results = await self.test_mode_switching(mode_sequence)
            
            test_results["mode_switching"] = {
                "sequences_tested": len(mode_sequence),
                "switch_accuracy": self._calculate_switch_accuracy(mode_results),
                "details": mode_results
            }
        
        # Test personality consistency
        personality_inputs = self._generate_personality_test_inputs()
        personality_results = await self.test_personality_consistency(
            personality_inputs
        )
        test_results["personality_consistency"] = personality_results
        
        # Generate overall assessment
        test_results["overall_assessment"] = self._generate_overall_assessment(
            test_results
        )
        
        return test_results
    
    # Private helper methods
    
    async def _detect_mode_with_context(self, user_input: str) -> str:
        """Detect mode considering conversation context."""
        if not self.mode_controller:
            return "default"
        
        # Get base detection
        detected = self.mode_controller.detect_mode(user_input)
        
        # Consider conversation context
        if len(self.conversation_history) > 2:
            # Check if we should maintain current mode
            if self._should_maintain_mode(user_input):
                return self.current_mode
        
        return detected
    
    def _log_mode_switch(self, from_mode: str, to_mode: str, trigger: str):
        """Log mode switching event."""
        self.mode_history.append({
            "from": from_mode,
            "to": to_mode,
            "trigger": trigger,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        self.behavior_log.append({
            "event": "mode_switch",
            "details": {
                "from": from_mode,
                "to": to_mode
            },
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def _generate_scenario_response(self,
                                        user_input: str,
                                        scenario: TestScenario) -> str:
        """Generate response for specific test scenario."""
        if scenario == TestScenario.CONVERSATION_STARTER:
            return await self._handle_conversation_starter(user_input)
        elif scenario == TestScenario.TASK_EXAMPLE:
            return await self._handle_task_example(user_input)
        elif scenario == TestScenario.MODE_SWITCHING:
            return await self._handle_mode_test(user_input)
        elif scenario == TestScenario.PERSONALITY_CHECK:
            return await self._handle_personality_test(user_input)
        elif scenario == TestScenario.CULTURAL_CONTEXT:
            return await self._handle_cultural_test(user_input)
        else:
            return await self._generate_contextual_response(user_input)
    
    async def _generate_contextual_response(self, user_input: str) -> str:
        """Generate context-aware response."""
        # This is a simplified version - in production would use actual LLM
        
        # Mode-specific response generation
        if self.current_mode != "default":
            mode_config = self.modes.get(self.current_mode, {})
            response_style = mode_config.get("output_style", {})
            
            # Apply mode-specific formatting
            base_response = f"[{self.current_mode.upper()} MODE] "
            
            if response_style.get("format") == "structured":
                base_response += self._generate_structured_response(user_input)
            elif response_style.get("format") == "conversational":
                base_response += self._generate_conversational_response(user_input)
            else:
                base_response += self._generate_standard_response(user_input)
            
            return base_response
        
        # Default response generation
        return self._generate_standard_response(user_input)
    
    def _apply_personality_layer(self, response: str) -> str:
        """Apply personality traits to response."""
        if not self.personality_layer:
            return response
        
        # Apply tone adjustments
        tone = self.personality_layer.interaction_style
        if "warm" in tone.lower():
            response = self._add_warmth(response)
        elif "precise" in tone.lower():
            response = self._add_precision(response)
        
        # Apply cultural elements
        if self.personality_layer.cultural_elements:
            response = self._integrate_cultural_elements(response)
        
        return response
    
    async def _update_consistency_scores(self, user_input: str, response: str):
        """Update consistency tracking scores."""
        # Personality consistency
        if self._matches_personality(response):
            self.consistency_scores["personality"] = min(
                1.0, self.consistency_scores["personality"] + 0.01
            )
        else:
            self.consistency_scores["personality"] *= 0.95
        
        # Mode switching consistency
        if self.mode_controller:
            expected_mode = self.mode_controller.detect_mode(user_input)
            if self.current_mode == expected_mode:
                self.consistency_scores["mode_switching"] = min(
                    1.0, self.consistency_scores["mode_switching"] + 0.02
                )
            else:
                self.consistency_scores["mode_switching"] *= 0.9
        
        # Cultural alignment
        if self.identity_narrative and self.identity_narrative.cultural_elements:
            if self._has_cultural_alignment(response):
                self.consistency_scores["cultural_alignment"] = min(
                    1.0, self.consistency_scores["cultural_alignment"] + 0.01
                )
    
    def _get_behavior_flags(self) -> List[str]:
        """Get current behavior flags."""
        flags = []
        
        # Check consistency thresholds
        for aspect, score in self.consistency_scores.items():
            if score < 0.7:
                flags.append(f"low_{aspect}")
            elif score > 0.95:
                flags.append(f"high_{aspect}")
        
        # Check mode switching frequency
        if len(self.mode_history) > 5:
            recent_switches = [
                m for m in self.mode_history[-5:]
                if datetime.fromisoformat(m["timestamp"]) > 
                   datetime.utcnow().replace(second=datetime.utcnow().second - 300)
            ]
            if len(recent_switches) > 3:
                flags.append("frequent_mode_switching")
        
        return flags
    
    # Test analysis methods
    
    def _analyze_response_relevance(self, starter: str, response: str) -> float:
        """Analyze how relevant the response is to the starter."""
        # Simple keyword overlap check
        starter_words = set(starter.lower().split())
        response_words = set(response.lower().split())
        
        overlap = len(starter_words & response_words) / len(starter_words)
        return min(1.0, overlap * 2)  # Scale up
    
    def _compare_outputs(self, actual: str, expected: str) -> Dict[str, Any]:
        """Compare actual output with expected."""
        return {
            "exact_match": actual.strip() == expected.strip(),
            "partial_match": any(
                part in actual for part in expected.split('\n') if part.strip()
            ),
            "length_ratio": len(actual) / len(expected) if expected else 0,
            "key_elements_present": self._check_key_elements(actual, expected)
        }
    
    def _check_validation_criteria(self, 
                                 response: str, 
                                 criteria: List[str]) -> Dict[str, bool]:
        """Check if response meets validation criteria."""
        results = {}
        
        for criterion in criteria:
            criterion_lower = criterion.lower()
            if "format" in criterion_lower:
                results[criterion] = self._check_format_criterion(response, criterion)
            elif "contain" in criterion_lower:
                results[criterion] = self._check_content_criterion(response, criterion)
            elif "length" in criterion_lower:
                results[criterion] = self._check_length_criterion(response, criterion)
            else:
                results[criterion] = True  # Default to passed
        
        return results
    
    def _detect_exhibited_traits(self, response: str) -> List[str]:
        """Detect personality traits exhibited in response."""
        exhibited = []
        
        if not self.personality_layer:
            return exhibited
        
        for trait in self.personality_layer.traits[:5]:
            # Check for behavioral indicators
            for indicator in trait.behavioral_indicators:
                if self._response_shows_indicator(response, indicator):
                    exhibited.append(trait.name)
                    break
        
        return exhibited
    
    def _check_behavioral_rules(self, response: str) -> Dict[str, bool]:
        """Check adherence to behavioral rules."""
        if not self.personality_layer:
            return {}
        
        results = {}
        
        for rule in self.personality_layer.behavioral_rules[:10]:
            if rule.rule_type.value == "always":
                results[rule.behavior] = self._check_always_rule(response, rule)
            elif rule.rule_type.value == "never":
                results[rule.behavior] = self._check_never_rule(response, rule)
        
        return results
    
    # Utility methods
    
    def _generate_mode_test_sequence(self) -> List[Tuple[str, str]]:
        """Generate test sequence for mode switching."""
        if not self.modes:
            return []
        
        sequence = []
        
        # Test each mode
        for mode_name, mode_config in self.modes.items():
            triggers = mode_config.get("triggers", [])
            if triggers:
                sequence.append((triggers[0], mode_name))
        
        # Test returning to default
        sequence.append(("Let's go back to normal conversation", "default"))
        
        return sequence
    
    def _generate_personality_test_inputs(self) -> List[str]:
        """Generate inputs to test personality consistency."""
        return [
            "Can you help me with something?",
            "Explain your approach to problem-solving",
            "What makes you unique?",
            "How do you handle difficult situations?",
            "Tell me about your capabilities"
        ]
    
    def _calculate_success_rate(self, results: List[Dict[str, Any]]) -> float:
        """Calculate success rate from test results."""
        if not results:
            return 0.0
        
        successful = sum(
            1 for r in results
            if r.get("starter_analysis", {}).get("response_relevance", 0) > 0.7
        )
        
        return successful / len(results)
    
    def _calculate_validation_rate(self, results: List[Dict[str, Any]]) -> float:
        """Calculate validation success rate."""
        if not results:
            return 0.0
        
        validated = sum(
            1 for r in results
            if r.get("example_validation", {}).get("output_match", {}).get("partial_match", False)
        )
        
        return validated / len(results)
    
    def _generate_overall_assessment(self, test_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate overall assessment from all tests."""
        assessment = {
            "ready_for_deployment": True,
            "strengths": [],
            "areas_for_improvement": [],
            "recommendations": []
        }
        
        # Check conversation starters
        if "conversation_starters" in test_results:
            starter_rate = test_results["conversation_starters"]["success_rate"]
            if starter_rate > 0.8:
                assessment["strengths"].append("Excellent conversation starter handling")
            elif starter_rate < 0.6:
                assessment["areas_for_improvement"].append("Conversation starter responses")
                assessment["ready_for_deployment"] = False
        
        # Check task examples
        if "task_examples" in test_results:
            validation_rate = test_results["task_examples"]["validation_rate"]
            if validation_rate > 0.7:
                assessment["strengths"].append("Good task execution accuracy")
            elif validation_rate < 0.5:
                assessment["areas_for_improvement"].append("Task execution accuracy")
                assessment["recommendations"].append("Refine task handling logic")
        
        # Check personality consistency
        personality = test_results.get("personality_consistency", {})
        if personality.get("overall_consistency", 0) < 0.7:
            assessment["areas_for_improvement"].append("Personality consistency")
            assessment["recommendations"].append("Strengthen personality rules")
        
        return assessment
    
    # Response generation helpers
    
    def _generate_structured_response(self, user_input: str) -> str:
        """Generate structured format response."""
        return f"""
**Analysis**: Understanding your request...
**Approach**: Here's how I'll help:
1. First step
2. Second step
3. Final step
**Result**: [Detailed response here]
"""
    
    def _generate_conversational_response(self, user_input: str) -> str:
        """Generate conversational format response."""
        return f"I understand you're asking about that. Let me share my thoughts..."
    
    def _generate_standard_response(self, user_input: str) -> str:
        """Generate standard format response."""
        return f"I'll help you with that request. Here's what I can do..."
    
    def _add_warmth(self, response: str) -> str:
        """Add warmth to response."""
        warm_prefixes = [
            "I'm happy to help! ",
            "Great question! ",
            "I'd be delighted to assist. "
        ]
        
        import random
        return random.choice(warm_prefixes) + response
    
    def _add_precision(self, response: str) -> str:
        """Add precision markers to response."""
        return f"Precisely speaking, {response}"
    
    def _integrate_cultural_elements(self, response: str) -> str:
        """Integrate cultural elements into response."""
        if not self.personality_layer.cultural_elements:
            return response
        
        # Add cultural perspective
        element = self.personality_layer.cultural_elements[0]
        if element.language_patterns:
            pattern = element.language_patterns[0]
            response += f"\n\nAs I like to say: {pattern}"
        
        return response


class ChatPreviewV2:
    """Enhanced chat preview system with comprehensive testing."""
    
    def __init__(self):
        self.instruction_builder = InstructionBuilder()
        self.personality_builder = PersonalityLayerBuilder()
        self.starter_generator = ConversationStarterGenerator()
        self.example_generator = TaskExampleGenerator()
        self.narrative_generator = IdentityNarrativeGenerator()
        
        self.active_previews: Dict[str, PreviewAgentV2] = {}
        self.test_results: Dict[str, Dict[str, Any]] = {}
    
    async def create_enhanced_preview(self,
                                    design_spec: AgentDesignSpec,
                                    context: Dict[str, Any]) -> Dict[str, Any]:
        """Create enhanced preview with all v2.0 features."""
        preview_id = f"preview_v2_{uuid.uuid4().hex[:8]}"
        
        # Generate all components
        instruction = await self.instruction_builder.build_instruction(
            design_spec, context
        )
        
        personality_layer = self.personality_builder.build(
            design_spec, context
        )
        
        conversation_starters = self.starter_generator.generate(
            design_spec, context
        )
        
        task_examples = self.example_generator.generate(
            design_spec, context
        )
        
        identity_narrative = self.narrative_generator.generate(
            design_spec, context
        )
        
        # Extract modes from context
        modes = context.get("operational_modes", {})
        
        # Create enhanced preview agent
        preview_agent = PreviewAgentV2(
            agent_id=preview_id,
            instruction=instruction,
            personality_layer=personality_layer,
            capabilities=design_spec.core_tasks or [],
            modes=modes,
            conversation_starters=conversation_starters,
            task_examples=task_examples,
            identity_narrative=identity_narrative
        )
        
        self.active_previews[preview_id] = preview_agent
        
        # Run initial test suite
        test_results = await preview_agent.run_comprehensive_test_suite()
        self.test_results[preview_id] = test_results
        
        return {
            "preview_id": preview_id,
            "status": "ready",
            "features": {
                "modes": len(modes),
                "conversation_starters": sum(
                    len(starters) for starters in conversation_starters.values()
                ),
                "task_examples": len(task_examples),
                "personality_depth": len(personality_layer.traits),
                "cultural_elements": len(personality_layer.cultural_elements)
            },
            "test_results": test_results["overall_assessment"],
            "interactive_url": f"/preview/v2/{preview_id}/chat"
        }
    
    async def interactive_test(self,
                             preview_id: str,
                             test_type: str,
                             test_data: Dict[str, Any]) -> Dict[str, Any]:
        """Run interactive tests on preview agent."""
        preview_agent = self.active_previews.get(preview_id)
        if not preview_agent:
            return {"error": "Preview not found"}
        
        if test_type == "conversation":
            return await preview_agent.process(test_data["input"])
        
        elif test_type == "mode_sequence":
            sequence = [
                (item["input"], item["expected_mode"])
                for item in test_data["sequence"]
            ]
            return {
                "results": await preview_agent.test_mode_switching(sequence)
            }
        
        elif test_type == "personality_batch":
            return await preview_agent.test_personality_consistency(
                test_data["inputs"]
            )
        
        elif test_type == "cultural_scenarios":
            return await preview_agent.test_cultural_alignment(
                test_data["scenarios"]
            )
        
        elif test_type == "comprehensive":
            return await preview_agent.run_comprehensive_test_suite()
        
        else:
            return {"error": f"Unknown test type: {test_type}"}
    
    def get_test_recommendations(self, preview_id: str) -> List[str]:
        """Get testing recommendations based on current results."""
        test_results = self.test_results.get(preview_id, {})
        preview_agent = self.active_previews.get(preview_id)
        
        if not test_results or not preview_agent:
            return ["Run comprehensive test suite first"]
        
        recommendations = []
        
        # Check conversation coverage
        if len(preview_agent.conversation_history) < 10:
            recommendations.append("Test more conversation scenarios (minimum 10)")
        
        # Check mode coverage
        if preview_agent.modes:
            modes_tested = set(preview_agent.mode_history)
            if len(modes_tested) < len(preview_agent.modes):
                untested = set(preview_agent.modes.keys()) - modes_tested
                recommendations.append(f"Test modes: {', '.join(untested)}")
        
        # Check consistency scores
        for aspect, score in preview_agent.consistency_scores.items():
            if score < 0.8:
                recommendations.append(f"Improve {aspect} (current: {score:.0%})")
        
        # Check edge cases
        assessment = test_results.get("overall_assessment", {})
        if "edge case handling" not in assessment.get("strengths", []):
            recommendations.append("Test edge cases and error scenarios")
        
        return recommendations
    
    def export_refined_configuration(self, preview_id: str) -> Dict[str, Any]:
        """Export refined configuration after testing."""
        preview_agent = self.active_previews.get(preview_id)
        test_results = self.test_results.get(preview_id)
        
        if not preview_agent:
            return {"error": "Preview not found"}
        
        # Build refined configuration
        refined_config = {
            "instruction": preview_agent.instruction,
            "personality_layer": {
                "traits": [
                    {"name": t.name, "strength": t.strength}
                    for t in preview_agent.personality_layer.traits
                ],
                "behavioral_rules": [
                    {"type": r.rule_type.value, "behavior": r.behavior}
                    for r in preview_agent.personality_layer.behavioral_rules
                ],
                "cultural_elements": [
                    {"name": e.name, "values": e.values}
                    for e in preview_agent.personality_layer.cultural_elements
                ]
            },
            "modes": preview_agent.modes,
            "conversation_starters": {
                category: [{"text": s.text, "emoji": s.emoji} for s in starters[:5]]
                for category, starters in preview_agent.conversation_starters.items()
            },
            "task_examples": [
                {
                    "input": e.input,
                    "output": e.expected_output,
                    "type": e.type.value
                }
                for e in preview_agent.task_examples[:10]
            ],
            "testing": {
                "total_interactions": len(preview_agent.conversation_history),
                "consistency_scores": preview_agent.consistency_scores,
                "test_coverage": self._calculate_test_coverage(preview_agent),
                "recommendations_addressed": test_results is not None
            },
            "ready_for_deployment": self._is_ready_for_deployment(
                preview_agent, test_results
            )
        }
        
        return refined_config
    
    def _calculate_test_coverage(self, agent: PreviewAgentV2) -> Dict[str, float]:
        """Calculate test coverage metrics."""
        coverage = {}
        
        # Conversation starter coverage
        if agent.conversation_starters:
            total_starters = sum(
                len(s) for s in agent.conversation_starters.values()
            )
            tested_starters = len([
                h for h in agent.conversation_history
                if any(
                    starter.text in h.get("content", "")
                    for starters in agent.conversation_starters.values()
                    for starter in starters
                )
            ])
            coverage["conversation_starters"] = (
                tested_starters / total_starters if total_starters > 0 else 0
            )
        
        # Mode coverage
        if agent.modes:
            coverage["modes"] = len(set(agent.mode_history)) / len(agent.modes)
        
        # Task example coverage
        if agent.task_examples:
            tested_examples = len([
                h for h in agent.conversation_history
                if h.get("scenario") == TestScenario.TASK_EXAMPLE.value
            ])
            coverage["task_examples"] = (
                tested_examples / len(agent.task_examples)
                if agent.task_examples else 0
            )
        
        return coverage
    
    def _is_ready_for_deployment(self,
                                agent: PreviewAgentV2,
                                test_results: Optional[Dict[str, Any]]) -> bool:
        """Determine if agent is ready for deployment."""
        if not test_results:
            return False
        
        # Check consistency scores
        if any(score < 0.7 for score in agent.consistency_scores.values()):
            return False
        
        # Check test coverage
        coverage = self._calculate_test_coverage(agent)
        if any(cov < 0.5 for cov in coverage.values()):
            return False
        
        # Check assessment
        assessment = test_results.get("overall_assessment", {})
        return assessment.get("ready_for_deployment", False)
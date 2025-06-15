"""Output Format Designer - First Principles Output Design"""

from typing import Dict, List, Any, Optional, Tuple
import logging
from dataclasses import dataclass
from enum import Enum
from agents.master_architect.analyzers.first_principles_analyzer import UseCaseAnalysis

logger = logging.getLogger(__name__)


class OutputChannel(Enum):
    """How users will receive information"""
    TEXT = "text"
    VOICE = "voice"
    API = "api"
    UI_COMPONENT = "ui_component"
    FILE = "file"
    STREAM = "stream"
    WEBHOOK = "webhook"


class ConsumptionContext(Enum):
    """When/how users consume output"""
    REAL_TIME = "real_time"
    BATCH = "batch"
    ON_DEMAND = "on_demand"
    SCHEDULED = "scheduled"
    EVENT_DRIVEN = "event_driven"


@dataclass
class OutputRequirement:
    """Discovered output requirement"""
    element: str  # What needs to be output
    format: str   # How it should be formatted
    timing: str   # When it should be delivered
    priority: str # How important it is
    rationale: str # Why this format was chosen


@dataclass
class OutputDesign:
    """First-principles output design"""
    primary_format: str
    information_architecture: Dict[str, Any]
    delivery_patterns: List[Dict[str, Any]]
    accessibility_features: List[str]
    error_communication: Dict[str, Any]
    progressive_disclosure: Dict[str, Any]
    personalization_rules: List[Dict[str, Any]]
    example_outputs: Dict[str, str]
    design_rationale: Dict[str, str]


class OutputFormatDesigner:
    """
    Designs output formats from first principles based on:
    - Who will consume the information
    - How they will use it
    - When they need it
    - What decisions they'll make
    """
    
    def __init__(self):
        self.output_patterns = []
        
    async def design_from_first_principles(self,
                                         use_case_analysis: UseCaseAnalysis,
                                         domain_requirements: Dict[str, Any],
                                         user_feedback: Optional[str] = None) -> OutputDesign:
        """
        Design output format from use case requirements.
        
        Args:
            use_case_analysis: First-principles problem analysis
            domain_requirements: Discovered domain requirements
            user_feedback: Optional user preferences
            
        Returns:
            Optimally designed output format
        """
        logger.info("Designing output format from first principles")
        
        # Step 1: Analyze information consumers
        consumers = await self._analyze_consumers(use_case_analysis)
        
        # Step 2: Determine information needs
        info_needs = await self._determine_information_needs(
            use_case_analysis,
            consumers
        )
        
        # Step 3: Map consumption contexts
        contexts = await self._map_consumption_contexts(
            use_case_analysis,
            consumers
        )
        
        # Step 4: Derive output requirements
        requirements = await self._derive_output_requirements(
            info_needs,
            contexts,
            use_case_analysis.hard_constraints
        )
        
        # Step 5: Design information architecture
        info_architecture = await self._design_information_architecture(
            requirements,
            use_case_analysis.outputs
        )
        
        # Step 6: Determine delivery patterns
        delivery_patterns = await self._determine_delivery_patterns(
            contexts,
            requirements,
            use_case_analysis.non_functional_requirements
        )
        
        # Step 7: Design accessibility features
        accessibility = await self._design_accessibility_features(
            consumers,
            domain_requirements
        )
        
        # Step 8: Design error communication
        error_handling = await self._design_error_communication(
            use_case_analysis.failure_scenarios,
            consumers
        )
        
        # Step 9: Create progressive disclosure strategy
        progressive = await self._design_progressive_disclosure(
            info_architecture,
            consumers
        )
        
        # Step 10: Generate contextual examples
        examples = await self._generate_contextual_examples(
            requirements,
            info_architecture,
            use_case_analysis
        )
        
        # Synthesize design
        return OutputDesign(
            primary_format=self._determine_primary_format(requirements),
            information_architecture=info_architecture,
            delivery_patterns=delivery_patterns,
            accessibility_features=accessibility,
            error_communication=error_handling,
            progressive_disclosure=progressive,
            personalization_rules=await self._derive_personalization_rules(consumers),
            example_outputs=examples,
            design_rationale=await self._explain_design_decisions(requirements)
        )
    
    async def _analyze_consumers(self, analysis: UseCaseAnalysis) -> Dict[str, Any]:
        """Analyze who will consume the output"""
        consumers = {
            "primary_users": {},
            "secondary_users": {},
            "systems": {},
            "characteristics": {}
        }
        
        # Analyze primary users
        for user_type in analysis.primary_users:
            user_analysis = await self._analyze_user_type(user_type, analysis)
            consumers["primary_users"][user_type] = user_analysis
            
        # Identify secondary consumers (supervisors, auditors, etc.)
        secondary = await self._identify_secondary_consumers(analysis)
        for user_type, details in secondary.items():
            consumers["secondary_users"][user_type] = details
            
        # Identify system consumers (APIs, webhooks, etc.)
        if any("api" in str(output).lower() or "system" in str(output).lower() 
               for output in analysis.outputs.values()):
            consumers["systems"] = await self._analyze_system_consumers(analysis)
            
        # Extract key characteristics
        consumers["characteristics"] = {
            "technical_level": await self._assess_technical_level(consumers),
            "time_availability": await self._assess_time_constraints(analysis),
            "decision_urgency": await self._assess_decision_urgency(analysis),
            "accessibility_needs": await self._identify_accessibility_needs(consumers)
        }
        
        return consumers
    
    async def _determine_information_needs(self,
                                         analysis: UseCaseAnalysis,
                                         consumers: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Determine what information each consumer needs"""
        info_needs = []
        
        # For each output in the use case
        for output_name, output_spec in analysis.outputs.items():
            # Determine who needs this output
            consumers_of_output = await self._match_output_to_consumers(
                output_name,
                output_spec,
                consumers
            )
            
            # For each consumer, determine their specific needs
            for consumer_type, consumer_details in consumers_of_output.items():
                need = {
                    "output": output_name,
                    "consumer": consumer_type,
                    "purpose": await self._determine_usage_purpose(
                        output_name,
                        consumer_details,
                        analysis
                    ),
                    "detail_level": await self._determine_detail_level(
                        consumer_details,
                        output_spec
                    ),
                    "format_preference": await self._determine_format_preference(
                        consumer_details,
                        output_spec
                    ),
                    "timing": await self._determine_timing_needs(
                        output_name,
                        consumer_details,
                        analysis
                    )
                }
                info_needs.append(need)
        
        return info_needs
    
    async def _map_consumption_contexts(self,
                                      analysis: UseCaseAnalysis,
                                      consumers: Dict[str, Any]) -> Dict[str, Any]:
        """Map when and how information will be consumed"""
        contexts = {
            "primary_contexts": [],
            "channels": [],
            "devices": [],
            "environments": []
        }
        
        # Analyze timing patterns
        for decision in analysis.decisions:
            context = {
                "decision": decision["decision"],
                "timing": await self._analyze_decision_timing(decision, analysis),
                "urgency": await self._analyze_decision_urgency(decision, analysis),
                "frequency": await self._analyze_decision_frequency(decision, analysis)
            }
            contexts["primary_contexts"].append(context)
        
        # Determine channels based on consumers
        contexts["channels"] = await self._determine_channels(consumers, analysis)
        
        # Identify device constraints
        contexts["devices"] = await self._identify_devices(consumers, analysis)
        
        # Map usage environments
        contexts["environments"] = await self._map_environments(consumers, analysis)
        
        return contexts
    
    async def _derive_output_requirements(self,
                                        info_needs: List[Dict[str, Any]],
                                        contexts: Dict[str, Any],
                                        constraints: List[str]) -> List[OutputRequirement]:
        """Derive specific output requirements"""
        requirements = []
        
        # Group needs by output element
        output_groups = {}
        for need in info_needs:
            output_name = need["output"]
            if output_name not in output_groups:
                output_groups[output_name] = []
            output_groups[output_name].append(need)
        
        # For each output, derive requirements
        for output_name, needs in output_groups.items():
            # Determine format based on all consumers
            format_decision = await self._decide_format(needs, contexts)
            
            # Determine timing based on usage patterns
            timing_decision = await self._decide_timing(needs, contexts)
            
            # Determine priority
            priority = await self._determine_priority(needs, constraints)
            
            requirement = OutputRequirement(
                element=output_name,
                format=format_decision["format"],
                timing=timing_decision["pattern"],
                priority=priority,
                rationale=f"{format_decision['reason']}. {timing_decision['reason']}"
            )
            requirements.append(requirement)
        
        return requirements
    
    async def _design_information_architecture(self,
                                             requirements: List[OutputRequirement],
                                             outputs: Dict[str, Any]) -> Dict[str, Any]:
        """Design how information is structured"""
        architecture = {
            "hierarchy": {},
            "groupings": [],
            "relationships": {},
            "navigation": {}
        }
        
        # Build hierarchy based on priority and relationships
        high_priority = [r for r in requirements if r.priority == "critical"]
        medium_priority = [r for r in requirements if r.priority == "important"]
        low_priority = [r for r in requirements if r.priority == "nice-to-have"]
        
        architecture["hierarchy"] = {
            "primary": [r.element for r in high_priority],
            "secondary": [r.element for r in medium_priority],
            "supplementary": [r.element for r in low_priority]
        }
        
        # Group related information
        architecture["groupings"] = await self._group_related_outputs(
            requirements,
            outputs
        )
        
        # Map relationships
        architecture["relationships"] = await self._map_output_relationships(
            outputs,
            requirements
        )
        
        # Design navigation strategy
        architecture["navigation"] = await self._design_navigation(
            architecture["hierarchy"],
            architecture["groupings"]
        )
        
        return architecture
    
    async def _determine_delivery_patterns(self,
                                         contexts: Dict[str, Any],
                                         requirements: List[OutputRequirement],
                                         performance_reqs: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Determine how information should be delivered"""
        patterns = []
        
        # Real-time outputs
        real_time_reqs = [r for r in requirements if "real" in r.timing.lower()]
        if real_time_reqs:
            pattern = {
                "type": "streaming",
                "outputs": [r.element for r in real_time_reqs],
                "mechanism": "websocket" if "low_latency" in str(performance_reqs) else "sse",
                "buffering": "minimal",
                "fallback": "polling"
            }
            patterns.append(pattern)
        
        # Batch outputs
        batch_reqs = [r for r in requirements if "batch" in r.timing.lower()]
        if batch_reqs:
            pattern = {
                "type": "batch",
                "outputs": [r.element for r in batch_reqs],
                "mechanism": "scheduled_delivery",
                "format": "report" if len(batch_reqs) > 3 else "summary",
                "compression": True if len(batch_reqs) > 5 else False
            }
            patterns.append(pattern)
        
        # On-demand outputs
        on_demand_reqs = [r for r in requirements 
                         if "demand" in r.timing.lower() or "request" in r.timing.lower()]
        if on_demand_reqs:
            pattern = {
                "type": "pull",
                "outputs": [r.element for r in on_demand_reqs],
                "mechanism": "api_endpoint",
                "caching": "aggressive" if performance_reqs else "standard",
                "pagination": True if any("list" in r.element.lower() for r in on_demand_reqs) else False
            }
            patterns.append(pattern)
        
        return patterns
    
    async def _design_accessibility_features(self,
                                           consumers: Dict[str, Any],
                                           domain_requirements: Dict[str, Any]) -> List[str]:
        """Design accessibility features based on user needs"""
        features = []
        
        # Check for accessibility requirements
        if consumers["characteristics"].get("accessibility_needs"):
            needs = consumers["characteristics"]["accessibility_needs"]
            
            if "visual" in needs:
                features.extend([
                    "High contrast mode",
                    "Screen reader compatible markup",
                    "Alternative text for all visual elements",
                    "Keyboard navigation support"
                ])
                
            if "cognitive" in needs:
                features.extend([
                    "Clear, simple language",
                    "Consistent terminology",
                    "Step-by-step guidance",
                    "Summary sections"
                ])
                
            if "motor" in needs:
                features.extend([
                    "Large click targets",
                    "Voice command support",
                    "Reduced precision requirements"
                ])
        
        # Domain-specific accessibility
        if domain_requirements.get("regulations"):
            for reg in domain_requirements["regulations"]:
                if "ADA" in reg.get("regulation", "") or "WCAG" in reg.get("regulation", ""):
                    features.append("WCAG 2.1 AA compliance")
                    features.append("Accessible PDF generation")
        
        # Always include basic accessibility
        if not features:
            features = [
                "Clear headings structure",
                "Descriptive link text",
                "Error message clarity",
                "Consistent navigation"
            ]
        
        return list(set(features))  # Remove duplicates
    
    async def _design_error_communication(self,
                                        failure_scenarios: List[str],
                                        consumers: Dict[str, Any]) -> Dict[str, Any]:
        """Design how errors are communicated"""
        error_design = {
            "strategy": "progressive",
            "levels": {},
            "formats": {},
            "recovery_guidance": {}
        }
        
        # Determine error communication strategy based on users
        tech_level = consumers["characteristics"]["technical_level"]
        
        if tech_level == "high":
            error_design["strategy"] = "detailed"
            base_format = {
                "include_stack_trace": True,
                "include_error_code": True,
                "include_timestamp": True,
                "format": "structured"
            }
        elif tech_level == "medium":
            error_design["strategy"] = "balanced"
            base_format = {
                "include_stack_trace": False,
                "include_error_code": True,
                "include_timestamp": True,
                "format": "semi-structured"
            }
        else:
            error_design["strategy"] = "user-friendly"
            base_format = {
                "include_stack_trace": False,
                "include_error_code": False,
                "include_timestamp": False,
                "format": "conversational"
            }
        
        # Design error levels
        error_design["levels"] = {
            "critical": {
                **base_format,
                "prominence": "high",
                "notification": "immediate",
                "escalation": True
            },
            "warning": {
                **base_format,
                "prominence": "medium",
                "notification": "contextual",
                "escalation": False
            },
            "info": {
                **base_format,
                "prominence": "low",
                "notification": "passive",
                "escalation": False
            }
        }
        
        # Map failure scenarios to error formats
        for scenario in failure_scenarios:
            error_type = await self._categorize_error(scenario)
            error_design["formats"][scenario] = {
                "level": error_type,
                "message_template": await self._generate_error_template(
                    scenario,
                    tech_level
                ),
                "recovery_steps": await self._generate_recovery_steps(
                    scenario,
                    consumers
                )
            }
        
        return error_design
    
    async def _design_progressive_disclosure(self,
                                           info_architecture: Dict[str, Any],
                                           consumers: Dict[str, Any]) -> Dict[str, Any]:
        """Design progressive disclosure strategy"""
        strategy = {
            "levels": [],
            "triggers": {},
            "defaults": {}
        }
        
        # Define disclosure levels based on user types
        if len(consumers["primary_users"]) > 1:
            # Multiple user types need different views
            strategy["levels"] = [
                {
                    "level": "summary",
                    "includes": info_architecture["hierarchy"]["primary"],
                    "format": "overview",
                    "target_users": "all"
                },
                {
                    "level": "detailed",
                    "includes": info_architecture["hierarchy"]["primary"] + 
                               info_architecture["hierarchy"]["secondary"],
                    "format": "expanded",
                    "target_users": "power_users"
                },
                {
                    "level": "complete",
                    "includes": "all",
                    "format": "full",
                    "target_users": "administrators"
                }
            ]
        else:
            # Single user type - simpler progression
            strategy["levels"] = [
                {
                    "level": "initial",
                    "includes": info_architecture["hierarchy"]["primary"],
                    "format": "focused"
                },
                {
                    "level": "expanded",
                    "includes": "all",
                    "format": "complete"
                }
            ]
        
        # Define triggers for disclosure
        strategy["triggers"] = {
            "user_request": ["show more", "details", "expand"],
            "interaction_count": 3,  # After 3 interactions, offer more detail
            "time_spent": 30,  # After 30 seconds, offer more detail
            "error_occurrence": True  # Show more detail on errors
        }
        
        # Set defaults based on user characteristics
        if consumers["characteristics"]["time_availability"] == "limited":
            strategy["defaults"]["initial_level"] = "summary"
        else:
            strategy["defaults"]["initial_level"] = "detailed"
        
        return strategy
    
    async def _generate_contextual_examples(self,
                                          requirements: List[OutputRequirement],
                                          info_architecture: Dict[str, Any],
                                          analysis: UseCaseAnalysis) -> Dict[str, str]:
        """Generate examples based on actual use case"""
        examples = {}
        
        # Group requirements by format
        format_groups = {}
        for req in requirements:
            if req.format not in format_groups:
                format_groups[req.format] = []
            format_groups[req.format].append(req)
        
        # Generate example for each format type
        for format_type, reqs in format_groups.items():
            # Use actual data from use case
            example_data = await self._extract_example_data(analysis, reqs)
            
            if format_type == "conversational":
                examples[format_type] = await self._generate_conversational_example(
                    example_data,
                    info_architecture
                )
            elif format_type == "structured":
                examples[format_type] = await self._generate_structured_example(
                    example_data,
                    info_architecture
                )
            elif format_type == "report":
                examples[format_type] = await self._generate_report_example(
                    example_data,
                    info_architecture
                )
            elif format_type == "dashboard":
                examples[format_type] = await self._generate_dashboard_example(
                    example_data,
                    info_architecture
                )
            else:
                # Custom format
                examples[format_type] = await self._generate_custom_example(
                    format_type,
                    example_data,
                    info_architecture
                )
        
        return examples
    
    async def _explain_design_decisions(self, 
                                      requirements: List[OutputRequirement]) -> Dict[str, str]:
        """Explain why each design decision was made"""
        rationale = {}
        
        # Explain format choices
        format_reasons = {}
        for req in requirements:
            if req.format not in format_reasons:
                format_reasons[req.format] = []
            format_reasons[req.format].append(f"{req.element}: {req.rationale}")
        
        rationale["format_decisions"] = (
            "Output formats were chosen based on how each piece of information "
            "will be used: " + 
            "; ".join(f"{fmt} for {', '.join(reasons[:2])}" 
                     for fmt, reasons in format_reasons.items())
        )
        
        # Explain timing decisions
        timing_patterns = set(req.timing for req in requirements)
        rationale["timing_decisions"] = (
            f"Delivery timing ({', '.join(timing_patterns)}) was determined by "
            "when users need information to make decisions"
        )
        
        # Explain priority decisions
        priority_counts = {
            "critical": len([r for r in requirements if r.priority == "critical"]),
            "important": len([r for r in requirements if r.priority == "important"]),
            "nice-to-have": len([r for r in requirements if r.priority == "nice-to-have"])
        }
        rationale["priority_decisions"] = (
            f"Information prioritization ({priority_counts['critical']} critical, "
            f"{priority_counts['important']} important) reflects decision-making needs"
        )
        
        return rationale
    
    # Helper methods
    
    async def _analyze_user_type(self, user_type: str, analysis: UseCaseAnalysis) -> Dict[str, Any]:
        """Analyze characteristics of a user type"""
        return {
            "technical_level": await self._infer_technical_level(user_type, analysis),
            "interaction_frequency": await self._infer_interaction_frequency(user_type, analysis),
            "decision_authority": await self._infer_decision_authority(user_type, analysis),
            "time_constraints": await self._infer_time_constraints(user_type, analysis)
        }
    
    async def _infer_technical_level(self, user_type: str, analysis: UseCaseAnalysis) -> str:
        """Infer technical level from user type and context"""
        user_lower = user_type.lower()
        
        # High technical level indicators
        if any(term in user_lower for term in ["developer", "engineer", "admin", "technical"]):
            return "high"
        
        # Low technical level indicators
        if any(term in user_lower for term in ["customer", "patient", "student", "elderly"]):
            return "low"
        
        # Check problem context
        if "api" in str(analysis.outputs).lower() or "code" in str(analysis.outputs).lower():
            return "high"
        
        return "medium"
    
    def _determine_primary_format(self, requirements: List[OutputRequirement]) -> str:
        """Determine the primary output format"""
        # Count format preferences
        format_counts = {}
        for req in requirements:
            format_counts[req.format] = format_counts.get(req.format, 0) + 1
        
        # Weight by priority
        weighted_counts = {}
        priority_weights = {"critical": 3, "important": 2, "nice-to-have": 1}
        
        for req in requirements:
            weight = priority_weights.get(req.priority, 1)
            weighted_counts[req.format] = weighted_counts.get(req.format, 0) + weight
        
        # Return most weighted format
        return max(weighted_counts.items(), key=lambda x: x[1])[0] if weighted_counts else "conversational"
    
    async def _generate_conversational_example(self, 
                                             example_data: Dict[str, Any],
                                             architecture: Dict[str, Any]) -> str:
        """Generate conversational format example using real data"""
        primary_info = architecture["hierarchy"]["primary"]
        
        example = f"Based on your request, here's what I found:\n\n"
        
        # Add primary information
        for info in primary_info[:3]:  # Top 3 primary items
            if info in example_data:
                example += f"**{info.replace('_', ' ').title()}**: {example_data[info]}\n"
        
        example += "\nWould you like more details on any of these points?"
        
        return example
    
    async def _extract_example_data(self, 
                                  analysis: UseCaseAnalysis,
                                  requirements: List[OutputRequirement]) -> Dict[str, Any]:
        """Extract example data from use case"""
        example_data = {}
        
        # Use actual output names and descriptions
        for req in requirements:
            if req.element in analysis.outputs:
                output_spec = analysis.outputs[req.element]
                # Create realistic example based on output type
                example_data[req.element] = f"[{output_spec.get('type', 'data')} for {req.element}]"
        
        return example_data
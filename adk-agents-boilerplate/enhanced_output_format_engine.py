#!/usr/bin/env python3
"""
Enhanced Output Format Engine for Master Architect V2.0
Multiple output format options with adaptive formatting and user-centric design
"""

import json
import asyncio
import time
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any, Set, Union
from dataclasses import dataclass, asdict
from enum import Enum
import logging
from pathlib import Path
import re

logger = logging.getLogger(__name__)


class OutputFormat(Enum):
    """Available output format types"""
    CONVERSATIONAL = "conversational"
    STRUCTURED_REPORT = "structured_report"
    EXECUTIVE_SUMMARY = "executive_summary"
    TECHNICAL_SPECIFICATION = "technical_specification"
    INTERACTIVE_DASHBOARD = "interactive_dashboard"
    API_RESPONSE = "api_response"
    MARKDOWN_DOCUMENT = "markdown_document"
    PRESENTATION_SLIDES = "presentation_slides"
    FLOWCHART_DIAGRAM = "flowchart_diagram"
    STEP_BY_STEP_GUIDE = "step_by_step_guide"
    COMPARATIVE_ANALYSIS = "comparative_analysis"
    DECISION_MATRIX = "decision_matrix"


class UserPersona(Enum):
    """User persona types for format optimization"""
    EXECUTIVE = "executive"
    TECHNICAL_LEAD = "technical_lead"
    PRODUCT_MANAGER = "product_manager"
    DEVELOPER = "developer"
    ANALYST = "analyst"
    DESIGNER = "designer"
    STUDENT = "student"
    GENERAL_USER = "general_user"
    DOMAIN_EXPERT = "domain_expert"


class OutputContext(Enum):
    """Context in which output will be consumed"""
    DECISION_MAKING = "decision_making"
    IMPLEMENTATION = "implementation"
    LEARNING = "learning"
    PRESENTATION = "presentation"
    DOCUMENTATION = "documentation"
    COLLABORATION = "collaboration"
    MONITORING = "monitoring"
    TROUBLESHOOTING = "troubleshooting"


@dataclass
class FormatPreference:
    """User's format preferences and constraints"""
    preferred_formats: List[OutputFormat]
    technical_level: str  # "low", "medium", "high"
    detail_preference: str  # "minimal", "balanced", "comprehensive"
    interaction_style: str  # "passive", "interactive", "exploratory"
    time_constraints: str  # "urgent", "normal", "flexible"
    accessibility_needs: List[str]
    device_constraints: List[str]  # "mobile", "desktop", "print"
    cultural_preferences: Dict[str, Any]


@dataclass
class ContentStructure:
    """Structure of content to be formatted"""
    primary_information: List[Dict[str, Any]]
    supporting_details: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    relationships: List[Dict[str, Any]]
    action_items: List[Dict[str, Any]]
    references: List[Dict[str, Any]]
    confidence_indicators: Dict[str, float]


@dataclass
class FormattingRules:
    """Rules for how content should be formatted"""
    hierarchy_depth: int
    section_ordering: List[str]
    emphasis_patterns: Dict[str, str]
    visual_elements: List[str]
    interaction_points: List[str]
    progressive_disclosure: bool
    personalization_level: str


@dataclass
class OutputQuality:
    """Quality metrics for generated output"""
    readability_score: float
    completeness_score: float
    relevance_score: float
    accessibility_score: float
    engagement_score: float
    actionability_score: float
    overall_quality: float


class EnhancedOutputFormatEngine:
    """
    Advanced output format engine that creates multiple format options
    tailored to user needs, context, and preferences
    """
    
    def __init__(self):
        self.format_templates = self._initialize_format_templates()
        self.persona_preferences = self._initialize_persona_preferences()
        self.context_mappings = self._initialize_context_mappings()
        self.adaptive_rules = self._initialize_adaptive_rules()
        
        # Performance tracking
        self.formatting_metrics = {
            "total_formats_generated": 0,
            "format_preferences_learned": {},
            "quality_scores": [],
            "user_satisfaction": []
        }
    
    def _initialize_format_templates(self) -> Dict[OutputFormat, Dict[str, Any]]:
        """Initialize comprehensive format templates"""
        return {
            OutputFormat.CONVERSATIONAL: {
                "structure": "narrative_flow",
                "tone": "friendly_professional",
                "elements": ["greeting", "context_setting", "main_content", "next_steps", "closing"],
                "interaction_points": ["questions", "clarifications", "feedback_requests"],
                "personalization": "high",
                "length": "adaptive"
            },
            
            OutputFormat.STRUCTURED_REPORT: {
                "structure": "hierarchical_sections",
                "tone": "professional_formal",
                "elements": ["executive_summary", "methodology", "findings", "recommendations", "appendices"],
                "interaction_points": ["table_of_contents", "cross_references", "action_items"],
                "personalization": "medium",
                "length": "comprehensive"
            },
            
            OutputFormat.EXECUTIVE_SUMMARY: {
                "structure": "bullet_point_hierarchy",
                "tone": "concise_authoritative",
                "elements": ["key_insights", "strategic_implications", "recommendations", "next_steps"],
                "interaction_points": ["drill_down_links", "decision_points"],
                "personalization": "medium",
                "length": "concise"
            },
            
            OutputFormat.TECHNICAL_SPECIFICATION: {
                "structure": "specification_format",
                "tone": "precise_technical",
                "elements": ["overview", "requirements", "architecture", "implementation", "testing"],
                "interaction_points": ["code_examples", "diagrams", "validation_points"],
                "personalization": "low",
                "length": "detailed"
            },
            
            OutputFormat.INTERACTIVE_DASHBOARD: {
                "structure": "widget_layout",
                "tone": "data_driven",
                "elements": ["key_metrics", "visualizations", "filters", "drill_downs", "alerts"],
                "interaction_points": ["click_actions", "hover_details", "customization"],
                "personalization": "high",
                "length": "visual_summary"
            },
            
            OutputFormat.API_RESPONSE: {
                "structure": "json_schema",
                "tone": "machine_readable",
                "elements": ["status", "data", "metadata", "links", "errors"],
                "interaction_points": ["pagination", "filtering", "expansion"],
                "personalization": "none",
                "length": "structured"
            },
            
            OutputFormat.MARKDOWN_DOCUMENT: {
                "structure": "markdown_hierarchy",
                "tone": "technical_friendly",
                "elements": ["title", "toc", "sections", "code_blocks", "links"],
                "interaction_points": ["internal_links", "expandable_sections"],
                "personalization": "medium",
                "length": "comprehensive"
            },
            
            OutputFormat.STEP_BY_STEP_GUIDE: {
                "structure": "sequential_steps",
                "tone": "instructional_clear",
                "elements": ["prerequisites", "step_list", "checkpoints", "troubleshooting"],
                "interaction_points": ["progress_tracking", "alternative_paths"],
                "personalization": "high",
                "length": "detailed"
            },
            
            OutputFormat.COMPARATIVE_ANALYSIS: {
                "structure": "comparison_matrix",
                "tone": "analytical_objective",
                "elements": ["criteria", "options", "evaluations", "recommendations"],
                "interaction_points": ["sorting", "filtering", "weighting"],
                "personalization": "medium",
                "length": "structured"
            },
            
            OutputFormat.DECISION_MATRIX: {
                "structure": "matrix_layout",
                "tone": "decision_focused",
                "elements": ["options", "criteria", "scores", "weighted_results"],
                "interaction_points": ["weight_adjustment", "scenario_analysis"],
                "personalization": "high",
                "length": "visual_analytical"
            }
        }
    
    def _initialize_persona_preferences(self) -> Dict[UserPersona, Dict[str, Any]]:
        """Initialize user persona preferences"""
        return {
            UserPersona.EXECUTIVE: {
                "preferred_formats": [
                    OutputFormat.EXECUTIVE_SUMMARY,
                    OutputFormat.INTERACTIVE_DASHBOARD,
                    OutputFormat.DECISION_MATRIX
                ],
                "content_preferences": {
                    "detail_level": "high_level",
                    "focus": "strategic_implications",
                    "time_investment": "minimal",
                    "decision_support": "critical"
                },
                "communication_style": "authoritative_concise",
                "visualization_preference": "charts_and_metrics"
            },
            
            UserPersona.TECHNICAL_LEAD: {
                "preferred_formats": [
                    OutputFormat.TECHNICAL_SPECIFICATION,
                    OutputFormat.STRUCTURED_REPORT,
                    OutputFormat.COMPARATIVE_ANALYSIS
                ],
                "content_preferences": {
                    "detail_level": "comprehensive",
                    "focus": "implementation_details",
                    "time_investment": "moderate",
                    "decision_support": "analytical"
                },
                "communication_style": "technical_precise",
                "visualization_preference": "diagrams_and_specs"
            },
            
            UserPersona.PRODUCT_MANAGER: {
                "preferred_formats": [
                    OutputFormat.STRUCTURED_REPORT,
                    OutputFormat.STEP_BY_STEP_GUIDE,
                    OutputFormat.INTERACTIVE_DASHBOARD
                ],
                "content_preferences": {
                    "detail_level": "balanced",
                    "focus": "user_impact_and_feasibility",
                    "time_investment": "moderate",
                    "decision_support": "prioritization"
                },
                "communication_style": "practical_organized",
                "visualization_preference": "user_flows_and_metrics"
            },
            
            UserPersona.DEVELOPER: {
                "preferred_formats": [
                    OutputFormat.TECHNICAL_SPECIFICATION,
                    OutputFormat.MARKDOWN_DOCUMENT,
                    OutputFormat.API_RESPONSE
                ],
                "content_preferences": {
                    "detail_level": "implementation_focused",
                    "focus": "code_and_architecture",
                    "time_investment": "detailed",
                    "decision_support": "technical_guidance"
                },
                "communication_style": "code_centric",
                "visualization_preference": "code_examples_and_architecture"
            },
            
            UserPersona.GENERAL_USER: {
                "preferred_formats": [
                    OutputFormat.CONVERSATIONAL,
                    OutputFormat.STEP_BY_STEP_GUIDE,
                    OutputFormat.MARKDOWN_DOCUMENT
                ],
                "content_preferences": {
                    "detail_level": "accessible",
                    "focus": "practical_guidance",
                    "time_investment": "minimal_to_moderate",
                    "decision_support": "clear_recommendations"
                },
                "communication_style": "friendly_explanatory",
                "visualization_preference": "simple_diagrams_and_examples"
            }
        }
    
    def _initialize_context_mappings(self) -> Dict[OutputContext, Dict[str, Any]]:
        """Initialize context-specific formatting rules"""
        return {
            OutputContext.DECISION_MAKING: {
                "preferred_formats": [
                    OutputFormat.EXECUTIVE_SUMMARY,
                    OutputFormat.DECISION_MATRIX,
                    OutputFormat.COMPARATIVE_ANALYSIS
                ],
                "content_focus": ["options", "trade_offs", "recommendations"],
                "urgency_factor": "high",
                "interaction_level": "moderate"
            },
            
            OutputContext.IMPLEMENTATION: {
                "preferred_formats": [
                    OutputFormat.TECHNICAL_SPECIFICATION,
                    OutputFormat.STEP_BY_STEP_GUIDE,
                    OutputFormat.STRUCTURED_REPORT
                ],
                "content_focus": ["detailed_steps", "requirements", "validation"],
                "urgency_factor": "medium",
                "interaction_level": "high"
            },
            
            OutputContext.LEARNING: {
                "preferred_formats": [
                    OutputFormat.CONVERSATIONAL,
                    OutputFormat.MARKDOWN_DOCUMENT,
                    OutputFormat.STEP_BY_STEP_GUIDE
                ],
                "content_focus": ["explanations", "examples", "practice"],
                "urgency_factor": "low",
                "interaction_level": "high"
            },
            
            OutputContext.PRESENTATION: {
                "preferred_formats": [
                    OutputFormat.PRESENTATION_SLIDES,
                    OutputFormat.EXECUTIVE_SUMMARY,
                    OutputFormat.INTERACTIVE_DASHBOARD
                ],
                "content_focus": ["key_points", "visuals", "narrative"],
                "urgency_factor": "medium", 
                "interaction_level": "moderate"
            },
            
            OutputContext.TROUBLESHOOTING: {
                "preferred_formats": [
                    OutputFormat.STEP_BY_STEP_GUIDE,
                    OutputFormat.FLOWCHART_DIAGRAM,
                    OutputFormat.TECHNICAL_SPECIFICATION
                ],
                "content_focus": ["diagnostic_steps", "solutions", "prevention"],
                "urgency_factor": "high",
                "interaction_level": "high"
            }
        }
    
    def _initialize_adaptive_rules(self) -> Dict[str, Any]:
        """Initialize adaptive formatting rules"""
        return {
            "complexity_adaptation": {
                "simple_content": {
                    "preferred_formats": ["conversational", "step_by_step_guide"],
                    "structure_simplification": True,
                    "visual_enhancement": True
                },
                "complex_content": {
                    "preferred_formats": ["structured_report", "technical_specification"],
                    "progressive_disclosure": True,
                    "detailed_breakdown": True
                }
            },
            
            "urgency_adaptation": {
                "urgent": {
                    "format_priority": ["executive_summary", "decision_matrix"],
                    "content_focus": "actionable_items",
                    "length_limit": "concise"
                },
                "normal": {
                    "format_priority": ["structured_report", "conversational"],
                    "content_focus": "comprehensive_analysis",
                    "length_limit": "balanced"
                }
            },
            
            "device_adaptation": {
                "mobile": {
                    "format_priority": ["conversational", "step_by_step_guide"],
                    "content_chunking": True,
                    "interaction_simplification": True
                },
                "desktop": {
                    "format_priority": ["interactive_dashboard", "structured_report"],
                    "content_richness": True,
                    "multi_column_layout": True
                }
            }
        }
    
    async def generate_multiple_formats(self, 
                                      content: ContentStructure,
                                      user_preferences: Optional[FormatPreference] = None,
                                      context: Optional[OutputContext] = None,
                                      persona: Optional[UserPersona] = None) -> Dict[OutputFormat, Dict[str, Any]]:
        """
        Generate multiple output formats for the same content
        
        Args:
            content: Structured content to format
            user_preferences: User's format preferences
            context: Usage context for the output
            persona: User persona for optimization
            
        Returns:
            Dictionary mapping format types to formatted outputs
        """
        logger.info("Generating multiple output formats")
        
        # Step 1: Determine optimal formats
        optimal_formats = await self._determine_optimal_formats(
            content, user_preferences, context, persona
        )
        
        # Step 2: Generate each format
        formatted_outputs = {}
        
        for output_format in optimal_formats:
            try:
                formatted_output = await self._generate_single_format(
                    content, output_format, user_preferences, context, persona
                )
                
                # Step 3: Enhance with adaptive features
                enhanced_output = await self._enhance_with_adaptive_features(
                    formatted_output, output_format, user_preferences
                )
                
                # Step 4: Calculate quality metrics
                quality_metrics = await self._calculate_quality_metrics(
                    enhanced_output, output_format, content
                )
                
                formatted_outputs[output_format] = {
                    "content": enhanced_output,
                    "quality_metrics": quality_metrics,
                    "metadata": {
                        "generation_timestamp": datetime.now().isoformat(),
                        "format_rationale": await self._explain_format_choice(
                            output_format, user_preferences, context, persona
                        ),
                        "customization_applied": await self._list_customizations(
                            output_format, user_preferences
                        )
                    }
                }
                
            except Exception as e:
                logger.error(f"Error generating {output_format.value}: {e}")
                # Continue with other formats
                continue
        
        # Step 5: Add format comparison and recommendations
        format_comparison = await self._create_format_comparison(formatted_outputs)
        
        # Step 6: Update performance metrics
        await self._update_formatting_metrics(formatted_outputs)
        
        return {
            "formats": formatted_outputs,
            "format_comparison": format_comparison,
            "recommendations": await self._generate_format_recommendations(
                formatted_outputs, user_preferences, context
            ),
            "adaptive_suggestions": await self._generate_adaptive_suggestions(
                content, user_preferences, context
            )
        }
    
    async def _determine_optimal_formats(self, 
                                       content: ContentStructure,
                                       user_preferences: Optional[FormatPreference],
                                       context: Optional[OutputContext],
                                       persona: Optional[UserPersona]) -> List[OutputFormat]:
        """Determine the most suitable formats for the given parameters"""
        
        candidate_formats = set()
        
        # Start with all formats
        all_formats = list(OutputFormat)
        
        # Filter by user preferences
        if user_preferences and user_preferences.preferred_formats:
            candidate_formats.update(user_preferences.preferred_formats)
        
        # Add context-appropriate formats
        if context and context in self.context_mappings:
            context_formats = self.context_mappings[context]["preferred_formats"]
            candidate_formats.update([OutputFormat(f) for f in context_formats])
        
        # Add persona-appropriate formats
        if persona and persona in self.persona_preferences:
            persona_formats = self.persona_preferences[persona]["preferred_formats"]
            candidate_formats.update(persona_formats)
        
        # If no specific preferences, use intelligent defaults
        if not candidate_formats:
            candidate_formats = await self._intelligent_format_selection(content)
        
        # Always include conversational as a fallback
        candidate_formats.add(OutputFormat.CONVERSATIONAL)
        
        # Limit to top 5-7 formats to avoid overwhelming users
        scored_formats = await self._score_formats(
            list(candidate_formats), content, user_preferences, context, persona
        )
        
        return [fmt for fmt, score in scored_formats[:7]]  # Top 7 formats
    
    async def _intelligent_format_selection(self, content: ContentStructure) -> Set[OutputFormat]:
        """Intelligently select formats based on content characteristics"""
        
        formats = set()
        
        # Analyze content complexity
        complexity_score = await self._analyze_content_complexity(content)
        
        if complexity_score > 0.7:
            formats.update([
                OutputFormat.STRUCTURED_REPORT,
                OutputFormat.TECHNICAL_SPECIFICATION,
                OutputFormat.COMPARATIVE_ANALYSIS
            ])
        elif complexity_score > 0.4:
            formats.update([
                OutputFormat.CONVERSATIONAL,
                OutputFormat.MARKDOWN_DOCUMENT,
                OutputFormat.STEP_BY_STEP_GUIDE
            ])
        else:
            formats.update([
                OutputFormat.CONVERSATIONAL,
                OutputFormat.EXECUTIVE_SUMMARY
            ])
        
        # Check for specific content types
        if content.action_items:
            formats.add(OutputFormat.STEP_BY_STEP_GUIDE)
        
        if len(content.primary_information) > 3:
            formats.add(OutputFormat.COMPARATIVE_ANALYSIS)
        
        if any("decision" in str(item).lower() for item in content.primary_information):
            formats.add(OutputFormat.DECISION_MATRIX)
        
        return formats
    
    async def _score_formats(self, 
                           formats: List[OutputFormat],
                           content: ContentStructure,
                           user_preferences: Optional[FormatPreference],
                           context: Optional[OutputContext],
                           persona: Optional[UserPersona]) -> List[Tuple[OutputFormat, float]]:
        """Score formats based on suitability for the given parameters"""
        
        scored_formats = []
        
        for fmt in formats:
            score = 0.0
            
            # Base format quality score
            score += 0.5
            
            # User preference bonus
            if user_preferences and fmt in user_preferences.preferred_formats:
                score += 0.3
            
            # Context appropriateness
            if context and context in self.context_mappings:
                context_formats = [OutputFormat(f) for f in self.context_mappings[context]["preferred_formats"]]
                if fmt in context_formats:
                    score += 0.2
            
            # Persona alignment
            if persona and persona in self.persona_preferences:
                persona_formats = self.persona_preferences[persona]["preferred_formats"]
                if fmt in persona_formats:
                    score += 0.2
            
            # Content complexity alignment
            complexity = await self._analyze_content_complexity(content)
            template = self.format_templates[fmt]
            
            if complexity > 0.7 and template["length"] in ["comprehensive", "detailed"]:
                score += 0.1
            elif complexity < 0.4 and template["length"] in ["concise", "visual_summary"]:
                score += 0.1
            
            # Technical level alignment
            if user_preferences:
                tech_level = user_preferences.technical_level
                if tech_level == "high" and fmt == OutputFormat.TECHNICAL_SPECIFICATION:
                    score += 0.2
                elif tech_level == "low" and fmt == OutputFormat.CONVERSATIONAL:
                    score += 0.2
            
            scored_formats.append((fmt, score))
        
        # Sort by score descending
        return sorted(scored_formats, key=lambda x: x[1], reverse=True)
    
    async def _analyze_content_complexity(self, content: ContentStructure) -> float:
        """Analyze the complexity of content structure"""
        
        complexity_score = 0.0
        
        # Number of primary information items
        complexity_score += min(len(content.primary_information) * 0.1, 0.3)
        
        # Depth of supporting details
        complexity_score += min(len(content.supporting_details) * 0.05, 0.2)
        
        # Number of relationships
        complexity_score += min(len(content.relationships) * 0.1, 0.2)
        
        # Action items complexity
        complexity_score += min(len(content.action_items) * 0.08, 0.15)
        
        # Metadata richness
        complexity_score += min(len(content.metadata) * 0.02, 0.1)
        
        # Confidence indicator variance (uncertainty increases complexity)
        if content.confidence_indicators:
            conf_variance = self._calculate_variance(list(content.confidence_indicators.values()))
            complexity_score += min(conf_variance, 0.05)
        
        return min(complexity_score, 1.0)
    
    def _calculate_variance(self, values: List[float]) -> float:
        """Calculate variance of a list of values"""
        if not values:
            return 0.0
        
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        return variance
    
    async def _generate_single_format(self, 
                                    content: ContentStructure,
                                    output_format: OutputFormat,
                                    user_preferences: Optional[FormatPreference],
                                    context: Optional[OutputContext],
                                    persona: Optional[UserPersona]) -> str:
        """Generate output in a specific format"""
        
        template = self.format_templates[output_format]
        
        # Get formatting rules
        formatting_rules = await self._determine_formatting_rules(
            output_format, user_preferences, context, persona
        )
        
        # Generate content based on format type
        if output_format == OutputFormat.CONVERSATIONAL:
            return await self._generate_conversational_format(content, formatting_rules)
        elif output_format == OutputFormat.STRUCTURED_REPORT:
            return await self._generate_structured_report(content, formatting_rules)
        elif output_format == OutputFormat.EXECUTIVE_SUMMARY:
            return await self._generate_executive_summary(content, formatting_rules)
        elif output_format == OutputFormat.TECHNICAL_SPECIFICATION:
            return await self._generate_technical_specification(content, formatting_rules)
        elif output_format == OutputFormat.INTERACTIVE_DASHBOARD:
            return await self._generate_interactive_dashboard(content, formatting_rules)
        elif output_format == OutputFormat.API_RESPONSE:
            return await self._generate_api_response(content, formatting_rules)
        elif output_format == OutputFormat.MARKDOWN_DOCUMENT:
            return await self._generate_markdown_document(content, formatting_rules)
        elif output_format == OutputFormat.STEP_BY_STEP_GUIDE:
            return await self._generate_step_by_step_guide(content, formatting_rules)
        elif output_format == OutputFormat.COMPARATIVE_ANALYSIS:
            return await self._generate_comparative_analysis(content, formatting_rules)
        elif output_format == OutputFormat.DECISION_MATRIX:
            return await self._generate_decision_matrix(content, formatting_rules)
        else:
            # Fallback to conversational
            return await self._generate_conversational_format(content, formatting_rules)
    
    async def _determine_formatting_rules(self, 
                                        output_format: OutputFormat,
                                        user_preferences: Optional[FormatPreference],
                                        context: Optional[OutputContext],
                                        persona: Optional[UserPersona]) -> FormattingRules:
        """Determine specific formatting rules for the output"""
        
        template = self.format_templates[output_format]
        
        # Base rules from template
        hierarchy_depth = 3 if template["structure"] == "hierarchical_sections" else 2
        section_ordering = template["elements"]
        
        # Adjust based on user preferences
        if user_preferences:
            if user_preferences.detail_preference == "minimal":
                hierarchy_depth = min(hierarchy_depth, 2)
                section_ordering = section_ordering[:3]  # Limit sections
            elif user_preferences.detail_preference == "comprehensive":
                hierarchy_depth = max(hierarchy_depth, 4)
        
        # Adjust based on persona
        if persona == UserPersona.EXECUTIVE:
            hierarchy_depth = min(hierarchy_depth, 2)
            section_ordering = ["key_insights", "recommendations", "next_steps"]
        elif persona == UserPersona.DEVELOPER:
            hierarchy_depth = max(hierarchy_depth, 4)
        
        return FormattingRules(
            hierarchy_depth=hierarchy_depth,
            section_ordering=section_ordering,
            emphasis_patterns={
                "important": "**{content}**",
                "critical": "🚨 **{content}**",
                "action": "➡️ {content}"
            },
            visual_elements=await self._determine_visual_elements(output_format, user_preferences),
            interaction_points=template.get("interaction_points", []),
            progressive_disclosure=(template.get("personalization") == "high"),
            personalization_level=template.get("personalization", "medium")
        )
    
    async def _determine_visual_elements(self, 
                                       output_format: OutputFormat,
                                       user_preferences: Optional[FormatPreference]) -> List[str]:
        """Determine appropriate visual elements for the format"""
        
        visual_elements = []
        
        # Base visual elements by format
        format_visuals = {
            OutputFormat.CONVERSATIONAL: ["emojis", "bullet_points"],
            OutputFormat.STRUCTURED_REPORT: ["headers", "tables", "charts"],
            OutputFormat.EXECUTIVE_SUMMARY: ["bullet_points", "metrics", "highlights"],
            OutputFormat.TECHNICAL_SPECIFICATION: ["code_blocks", "diagrams", "tables"],
            OutputFormat.INTERACTIVE_DASHBOARD: ["charts", "widgets", "filters"],
            OutputFormat.MARKDOWN_DOCUMENT: ["headers", "code_blocks", "links"],
            OutputFormat.STEP_BY_STEP_GUIDE: ["numbered_lists", "checkboxes", "progress_indicators"],
            OutputFormat.COMPARATIVE_ANALYSIS: ["tables", "comparison_charts", "scoring"],
            OutputFormat.DECISION_MATRIX: ["matrices", "weighted_scores", "rankings"]
        }
        
        visual_elements.extend(format_visuals.get(output_format, ["basic_formatting"]))
        
        # Add accessibility enhancements if needed
        if user_preferences and user_preferences.accessibility_needs:
            if "visual_impairment" in user_preferences.accessibility_needs:
                visual_elements.extend(["alt_text", "high_contrast", "screen_reader_friendly"])
            if "cognitive_support" in user_preferences.accessibility_needs:
                visual_elements.extend(["clear_headings", "simple_language", "progress_indicators"])
        
        return visual_elements
    
    async def _generate_conversational_format(self, 
                                            content: ContentStructure,
                                            rules: FormattingRules) -> str:
        """Generate conversational format output"""
        
        output = []
        
        # Greeting and context setting
        if content.metadata.get("user_name"):
            output.append(f"Hi {content.metadata['user_name']}! Let me share what I've found for you.")
        else:
            output.append("Here's what I discovered based on your request:")
        
        output.append("")  # Empty line
        
        # Main content in conversational style
        for i, item in enumerate(content.primary_information):
            item_content = item.get("content", str(item))
            confidence = content.confidence_indicators.get(item.get("id", str(i)), 1.0)
            
            # Add confidence indicators naturally
            confidence_phrase = ""
            if confidence > 0.8:
                confidence_phrase = "I'm quite confident that "
            elif confidence > 0.6:
                confidence_phrase = "It looks like "
            elif confidence > 0.4:
                confidence_phrase = "It seems "
            else:
                confidence_phrase = "I think "
            
            output.append(f"**{i+1}. {confidence_phrase}{item_content}**")
            
            # Add supporting details if available
            supporting = [detail for detail in content.supporting_details 
                         if detail.get("related_to") == item.get("id")]
            if supporting:
                for detail in supporting[:2]:  # Limit to 2 supporting details
                    output.append(f"   • {detail.get('content', str(detail))}")
            
            output.append("")  # Empty line between items
        
        # Action items in conversational style
        if content.action_items:
            output.append("**What you can do next:**")
            for action in content.action_items[:3]:  # Limit to top 3 actions
                action_content = action.get("content", str(action))
                priority = action.get("priority", "medium")
                
                if priority == "high":
                    output.append(f"🚨 **{action_content}** (high priority)")
                else:
                    output.append(f"➡️ {action_content}")
            
            output.append("")
        
        # Closing with engagement
        output.append("Would you like me to dive deeper into any of these points, or do you have questions about anything I've shared?")
        
        return "\n".join(output)
    
    async def _generate_structured_report(self, 
                                        content: ContentStructure,
                                        rules: FormattingRules) -> str:
        """Generate structured report format"""
        
        output = []
        
        # Title and metadata
        title = content.metadata.get("title", "Analysis Report")
        output.append(f"# {title}")
        output.append("")
        
        # Executive Summary
        output.append("## Executive Summary")
        summary_items = content.primary_information[:3]  # Top 3 items for summary
        for item in summary_items:
            output.append(f"• {item.get('content', str(item))}")
        output.append("")
        
        # Main Findings
        output.append("## Key Findings")
        for i, item in enumerate(content.primary_information, 1):
            output.append(f"### {i}. {item.get('title', f'Finding {i}')}")
            output.append(f"{item.get('content', str(item))}")
            
            # Add confidence level
            confidence = content.confidence_indicators.get(item.get("id"), 1.0)
            confidence_level = "High" if confidence > 0.8 else "Medium" if confidence > 0.6 else "Low"
            output.append(f"**Confidence Level:** {confidence_level}")
            
            # Supporting evidence
            supporting = [detail for detail in content.supporting_details 
                         if detail.get("related_to") == item.get("id")]
            if supporting:
                output.append("**Supporting Evidence:**")
                for detail in supporting:
                    output.append(f"- {detail.get('content', str(detail))}")
            
            output.append("")
        
        # Recommendations
        if content.action_items:
            output.append("## Recommendations")
            for i, action in enumerate(content.action_items, 1):
                priority = action.get("priority", "medium")
                impact = action.get("impact", "medium")
                
                output.append(f"### {i}. {action.get('title', f'Recommendation {i}')}")
                output.append(f"{action.get('content', str(action))}")
                output.append(f"**Priority:** {priority.title()} | **Impact:** {impact.title()}")
                output.append("")
        
        # References
        if content.references:
            output.append("## References")
            for ref in content.references:
                output.append(f"- {ref.get('content', str(ref))}")
        
        return "\n".join(output)
    
    async def _generate_executive_summary(self, 
                                        content: ContentStructure,
                                        rules: FormattingRules) -> str:
        """Generate executive summary format"""
        
        output = []
        
        # Header
        output.append("# Executive Summary")
        output.append("")
        
        # Key Insights (limited to top 3)
        output.append("## 🎯 Key Insights")
        key_insights = content.primary_information[:3]
        for insight in key_insights:
            confidence = content.confidence_indicators.get(insight.get("id"), 1.0)
            confidence_indicator = "✅" if confidence > 0.8 else "⚠️" if confidence > 0.5 else "❓"
            output.append(f"• {confidence_indicator} {insight.get('content', str(insight))}")
        output.append("")
        
        # Strategic Implications
        implications = [item for item in content.supporting_details 
                       if "strategic" in str(item).lower() or "impact" in str(item).lower()]
        if implications:
            output.append("## 📈 Strategic Implications")
            for impl in implications[:2]:  # Top 2 implications
                output.append(f"• {impl.get('content', str(impl))}")
            output.append("")
        
        # Critical Actions (high priority only)
        critical_actions = [action for action in content.action_items 
                          if action.get("priority") == "high"]
        if critical_actions:
            output.append("## 🚨 Critical Actions Required")
            for action in critical_actions[:3]:
                timeline = action.get("timeline", "Immediate")
                output.append(f"• **{action.get('content', str(action))}** ({timeline})")
            output.append("")
        
        # Next Steps
        regular_actions = [action for action in content.action_items 
                          if action.get("priority") != "high"]
        if regular_actions:
            output.append("## ➡️ Next Steps")
            for action in regular_actions[:2]:
                output.append(f"• {action.get('content', str(action))}")
        
        return "\n".join(output)
    
    async def _generate_technical_specification(self, 
                                              content: ContentStructure,
                                              rules: FormattingRules) -> str:
        """Generate technical specification format"""
        
        output = []
        
        # Header
        output.append("# Technical Specification")
        output.append("")
        
        # Overview
        output.append("## Overview")
        overview_content = content.metadata.get("description", "Technical analysis and specifications")
        output.append(overview_content)
        output.append("")
        
        # Requirements
        output.append("## Requirements")
        requirements = [item for item in content.primary_information 
                       if "requirement" in str(item).lower()]
        if not requirements:
            requirements = content.primary_information[:3]  # Use first 3 as requirements
        
        for i, req in enumerate(requirements, 1):
            output.append(f"### REQ-{i:03d}: {req.get('title', f'Requirement {i}')}")
            output.append(f"**Description:** {req.get('content', str(req))}")
            
            # Add technical details
            priority = req.get("priority", "medium")
            complexity = req.get("complexity", "medium")
            output.append(f"**Priority:** {priority.title()}")
            output.append(f"**Complexity:** {complexity.title()}")
            
            # Confidence and validation
            confidence = content.confidence_indicators.get(req.get("id"), 1.0)
            output.append(f"**Confidence:** {confidence:.1%}")
            output.append("")
        
        # Implementation Details
        output.append("## Implementation")
        impl_details = [item for item in content.supporting_details 
                       if "implementation" in str(item).lower() or "technical" in str(item).lower()]
        
        if impl_details:
            for detail in impl_details:
                output.append(f"### {detail.get('title', 'Implementation Detail')}")
                output.append(f"{detail.get('content', str(detail))}")
                output.append("")
        
        # Code Examples (if any)
        code_examples = [item for item in content.supporting_details 
                        if "code" in str(item).lower() or "example" in str(item).lower()]
        if code_examples:
            output.append("## Code Examples")
            for example in code_examples:
                output.append(f"```")
                output.append(f"{example.get('content', str(example))}")
                output.append(f"```")
                output.append("")
        
        # Validation and Testing
        if content.action_items:
            output.append("## Validation Criteria")
            for action in content.action_items:
                if "test" in str(action).lower() or "validate" in str(action).lower():
                    output.append(f"- {action.get('content', str(action))}")
        
        return "\n".join(output)
    
    async def _generate_api_response(self, 
                                   content: ContentStructure,
                                   rules: FormattingRules) -> str:
        """Generate API response format (JSON)"""
        
        # Convert content to structured JSON
        api_response = {
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "data": {
                "primary_information": [
                    {
                        "id": item.get("id", f"item_{i}"),
                        "content": item.get("content", str(item)),
                        "confidence": content.confidence_indicators.get(item.get("id", f"item_{i}"), 1.0),
                        "metadata": item.get("metadata", {})
                    }
                    for i, item in enumerate(content.primary_information)
                ],
                "supporting_details": [
                    {
                        "id": detail.get("id", f"detail_{i}"),
                        "content": detail.get("content", str(detail)),
                        "related_to": detail.get("related_to", None)
                    }
                    for i, detail in enumerate(content.supporting_details)
                ],
                "action_items": [
                    {
                        "id": action.get("id", f"action_{i}"),
                        "content": action.get("content", str(action)),
                        "priority": action.get("priority", "medium"),
                        "timeline": action.get("timeline", "TBD")
                    }
                    for i, action in enumerate(content.action_items)
                ],
                "relationships": content.relationships,
                "metadata": content.metadata
            },
            "pagination": {
                "total_items": len(content.primary_information),
                "page": 1,
                "per_page": len(content.primary_information)
            },
            "links": {
                "self": "/api/analysis/current",
                "details": "/api/analysis/details"
            }
        }
        
        return json.dumps(api_response, indent=2)
    
    async def _generate_markdown_document(self, 
                                        content: ContentStructure,
                                        rules: FormattingRules) -> str:
        """Generate markdown document format"""
        
        output = []
        
        # Front matter (metadata)
        title = content.metadata.get("title", "Analysis Document")
        output.append(f"# {title}")
        output.append("")
        
        if content.metadata.get("description"):
            output.append(content.metadata["description"])
            output.append("")
        
        # Table of Contents
        output.append("## Table of Contents")
        output.append("1. [Overview](#overview)")
        output.append("2. [Key Findings](#key-findings)")
        if content.action_items:
            output.append("3. [Action Items](#action-items)")
        if content.references:
            output.append("4. [References](#references)")
        output.append("")
        
        # Overview
        output.append("## Overview")
        if content.primary_information:
            overview = content.primary_information[0].get("content", "")
            output.append(overview)
        output.append("")
        
        # Key Findings
        output.append("## Key Findings")
        for i, item in enumerate(content.primary_information, 1):
            item_title = item.get("title", f"Finding {i}")
            item_content = item.get("content", str(item))
            confidence = content.confidence_indicators.get(item.get("id"), 1.0)
            
            output.append(f"### {i}. {item_title}")
            output.append(item_content)
            output.append("")
            output.append(f"**Confidence Level:** {confidence:.1%}")
            
            # Add related supporting details
            supporting = [detail for detail in content.supporting_details 
                         if detail.get("related_to") == item.get("id")]
            if supporting:
                output.append("")
                output.append("**Supporting Information:**")
                for detail in supporting:
                    output.append(f"- {detail.get('content', str(detail))}")
            
            output.append("")
        
        # Action Items
        if content.action_items:
            output.append("## Action Items")
            for i, action in enumerate(content.action_items, 1):
                priority = action.get("priority", "medium")
                priority_emoji = "🚨" if priority == "high" else "⚠️" if priority == "medium" else "ℹ️"
                
                output.append(f"### {i}. {priority_emoji} {action.get('title', f'Action {i}')}")
                output.append(f"{action.get('content', str(action))}")
                
                if action.get("timeline"):
                    output.append(f"**Timeline:** {action['timeline']}")
                
                output.append("")
        
        # References
        if content.references:
            output.append("## References")
            for ref in content.references:
                output.append(f"- {ref.get('content', str(ref))}")
        
        return "\n".join(output)
    
    async def _generate_step_by_step_guide(self, 
                                         content: ContentStructure,
                                         rules: FormattingRules) -> str:
        """Generate step-by-step guide format"""
        
        output = []
        
        # Title
        title = content.metadata.get("title", "Step-by-Step Guide")
        output.append(f"# {title}")
        output.append("")
        
        # Prerequisites
        prereqs = [item for item in content.supporting_details 
                  if "prerequisite" in str(item).lower() or "requirement" in str(item).lower()]
        if prereqs:
            output.append("## Prerequisites")
            for prereq in prereqs:
                output.append(f"☑️ {prereq.get('content', str(prereq))}")
            output.append("")
        
        # Main Steps
        output.append("## Steps")
        
        # Use action items as steps, or primary information if no action items
        steps = content.action_items if content.action_items else content.primary_information
        
        for i, step in enumerate(steps, 1):
            step_content = step.get("content", str(step))
            complexity = step.get("complexity", "medium")
            
            # Step header with complexity indicator
            complexity_emoji = "🔴" if complexity == "high" else "🟡" if complexity == "medium" else "🟢"
            output.append(f"### Step {i}: {step.get('title', step_content[:50]+'...' if len(step_content) > 50 else step_content)} {complexity_emoji}")
            
            # Step content
            output.append(step_content)
            
            # Add estimated time if available
            if step.get("estimated_time"):
                output.append(f"⏱️ **Estimated time:** {step['estimated_time']}")
            
            # Add supporting details for this step
            step_details = [detail for detail in content.supporting_details 
                          if detail.get("related_to") == step.get("id")]
            if step_details:
                output.append("")
                output.append("**Additional details:**")
                for detail in step_details:
                    output.append(f"- {detail.get('content', str(detail))}")
            
            # Checkpoint
            output.append("")
            output.append("✅ **Checkpoint:** Verify completion before proceeding to next step")
            output.append("")
        
        # Troubleshooting
        troubleshooting = [item for item in content.supporting_details 
                         if "troubleshoot" in str(item).lower() or "problem" in str(item).lower()]
        if troubleshooting:
            output.append("## Troubleshooting")
            for issue in troubleshooting:
                output.append(f"❗ {issue.get('content', str(issue))}")
            output.append("")
        
        # Next Steps
        output.append("## What's Next?")
        next_steps = [item for item in content.primary_information 
                     if "next" in str(item).lower() or "follow" in str(item).lower()]
        if next_steps:
            for step in next_steps:
                output.append(f"➡️ {step.get('content', str(step))}")
        else:
            output.append("🎉 Congratulations! You've completed all the steps.")
        
        return "\n".join(output)
    
    async def _generate_comparative_analysis(self, 
                                           content: ContentStructure,
                                           rules: FormattingRules) -> str:
        """Generate comparative analysis format"""
        
        output = []
        
        # Title
        output.append("# Comparative Analysis")
        output.append("")
        
        # Overview
        output.append("## Analysis Overview")
        if content.metadata.get("description"):
            output.append(content.metadata["description"])
        output.append("")
        
        # Comparison Criteria
        criteria = list(set(item.get("category") for item in content.primary_information 
                          if item.get("category")))
        if not criteria:
            criteria = ["Performance", "Cost", "Features", "Usability"]  # Default criteria
        
        output.append("## Comparison Criteria")
        for criterion in criteria:
            output.append(f"- **{criterion}**")
        output.append("")
        
        # Options Analysis
        options = list(set(item.get("option") for item in content.primary_information 
                         if item.get("option")))
        if not options:
            # Group primary information as options
            options = [f"Option {i+1}" for i in range(min(len(content.primary_information), 4))]
        
        output.append("## Detailed Comparison")
        
        # Create comparison table
        output.append("| Criteria | " + " | ".join(options) + " |")
        output.append("|" + "---|" * (len(options) + 1))
        
        for criterion in criteria:
            row = [criterion]
            for option in options:
                # Find relevant information for this option and criterion
                relevant_info = [item for item in content.primary_information 
                               if (item.get("option") == option or option in str(item)) and
                                  (item.get("category") == criterion or criterion.lower() in str(item).lower())]
                
                if relevant_info:
                    score = relevant_info[0].get("score", "N/A")
                    confidence = content.confidence_indicators.get(relevant_info[0].get("id"), 1.0)
                    confidence_indicator = "✅" if confidence > 0.8 else "⚠️" if confidence > 0.5 else "❓"
                    row.append(f"{score} {confidence_indicator}")
                else:
                    row.append("N/A")
            
            output.append("| " + " | ".join(row) + " |")
        
        output.append("")
        
        # Detailed Analysis for each option
        for option in options:
            output.append(f"### {option}")
            
            option_items = [item for item in content.primary_information 
                          if item.get("option") == option or option in str(item)]
            
            if option_items:
                for item in option_items:
                    content_text = item.get("content", str(item))
                    confidence = content.confidence_indicators.get(item.get("id"), 1.0)
                    
                    output.append(f"**{item.get('category', 'General')}:** {content_text}")
                    if confidence < 0.7:
                        output.append(f"  *Note: {confidence:.1%} confidence level*")
            
            output.append("")
        
        # Recommendations
        if content.action_items:
            output.append("## Recommendations")
            
            # Find the highest scoring or most recommended option
            recommendations = [action for action in content.action_items 
                             if "recommend" in str(action).lower()]
            
            if recommendations:
                for rec in recommendations:
                    priority = rec.get("priority", "medium")
                    priority_emoji = "🏆" if priority == "high" else "👍" if priority == "medium" else "💡"
                    output.append(f"{priority_emoji} {rec.get('content', str(rec))}")
            else:
                output.append("Based on the analysis above, consider the option that best aligns with your specific requirements and constraints.")
        
        return "\n".join(output)
    
    async def _generate_decision_matrix(self, 
                                      content: ContentStructure,
                                      rules: FormattingRules) -> str:
        """Generate decision matrix format"""
        
        output = []
        
        # Title
        output.append("# Decision Matrix")
        output.append("")
        
        # Instructions
        output.append("## How to Use This Matrix")
        output.append("This decision matrix helps you evaluate options systematically using weighted criteria.")
        output.append("")
        
        # Extract options and criteria
        options = []
        criteria = []
        
        # Try to extract from content structure
        for item in content.primary_information:
            if item.get("type") == "option":
                options.append(item)
            elif item.get("type") == "criterion":
                criteria.append(item)
        
        # Fallback: use primary information as options
        if not options:
            options = content.primary_information[:4]  # Limit to 4 options
        
        # Fallback: use common criteria
        if not criteria:
            criteria = [
                {"name": "Cost", "weight": 0.3},
                {"name": "Quality", "weight": 0.3},
                {"name": "Timeline", "weight": 0.2},
                {"name": "Risk", "weight": 0.2}
            ]
        
        # Criteria Weights
        output.append("## Criteria and Weights")
        output.append("| Criterion | Weight | Importance |")
        output.append("|-----------|---------|------------|")
        
        for criterion in criteria:
            name = criterion.get("name", str(criterion))
            weight = criterion.get("weight", 0.25)
            importance = "High" if weight > 0.3 else "Medium" if weight > 0.2 else "Low"
            output.append(f"| {name} | {weight:.1%} | {importance} |")
        
        output.append("")
        
        # Decision Matrix
        output.append("## Decision Matrix")
        
        # Headers
        header = ["Option"] + [c.get("name", str(c)) for c in criteria] + ["Weighted Score"]
        output.append("| " + " | ".join(header) + " |")
        output.append("|" + "---|" * len(header))
        
        # Option rows
        for option in options:
            option_name = option.get("name", option.get("content", str(option))[:20])
            row = [option_name]
            
            weighted_score = 0.0
            for criterion in criteria:
                # Try to find a score for this option/criterion combination
                score = self._extract_score(option, criterion, content)
                row.append(f"{score:.1f}")
                
                # Calculate weighted contribution
                weight = criterion.get("weight", 0.25)
                weighted_score += score * weight
            
            row.append(f"**{weighted_score:.2f}**")
            output.append("| " + " | ".join(row) + " |")
        
        output.append("")
        
        # Analysis and Recommendation
        output.append("## Analysis")
        
        # Calculate which option has highest score
        best_option = None
        best_score = 0.0
        
        for option in options:
            option_score = 0.0
            for criterion in criteria:
                score = self._extract_score(option, criterion, content)
                weight = criterion.get("weight", 0.25)
                option_score += score * weight
            
            if option_score > best_score:
                best_score = option_score
                best_option = option
        
        if best_option:
            option_name = best_option.get("name", best_option.get("content", "the highest-scoring option")[:30])
            output.append(f"🏆 **Recommended Option:** {option_name}")
            output.append(f"**Final Score:** {best_score:.2f}")
            
            # Add reasoning if available
            reasoning = best_option.get("reasoning", "")
            if reasoning:
                output.append(f"**Reasoning:** {reasoning}")
        
        # Sensitivity Analysis
        output.append("")
        output.append("## Sensitivity Analysis")
        output.append("Consider how changes in criteria weights might affect the decision:")
        
        for criterion in criteria:
            name = criterion.get("name", str(criterion))
            weight = criterion.get("weight", 0.25)
            if weight > 0.25:
                output.append(f"- **{name}** has high influence on the decision (weight: {weight:.1%})")
        
        # Action Items
        if content.action_items:
            output.append("")
            output.append("## Next Steps")
            for action in content.action_items[:3]:
                output.append(f"1. {action.get('content', str(action))}")
        
        return "\n".join(output)
    
    def _extract_score(self, option: Dict[str, Any], criterion: Dict[str, Any], 
                      content: ContentStructure) -> float:
        """Extract or estimate a score for option/criterion combination"""
        
        # Try to find explicit score
        option_id = option.get("id")
        criterion_name = criterion.get("name", str(criterion))
        
        # Look for scores in relationships
        for rel in content.relationships:
            if (rel.get("from") == option_id and 
                criterion_name.lower() in str(rel.get("type", "")).lower()):
                return float(rel.get("score", 5.0))
        
        # Look for confidence as a proxy score
        confidence = content.confidence_indicators.get(option_id, 0.5)
        
        # Convert confidence to 1-10 scale
        return confidence * 10.0
    
    async def _enhance_with_adaptive_features(self, 
                                            formatted_output: str,
                                            output_format: OutputFormat,
                                            user_preferences: Optional[FormatPreference]) -> str:
        """Enhance output with adaptive features based on user preferences"""
        
        enhanced_output = formatted_output
        
        if not user_preferences:
            return enhanced_output
        
        # Add accessibility enhancements
        if "visual_impairment" in user_preferences.accessibility_needs:
            enhanced_output = await self._add_accessibility_features(enhanced_output)
        
        # Adjust for device constraints
        if "mobile" in user_preferences.device_constraints:
            enhanced_output = await self._optimize_for_mobile(enhanced_output)
        
        # Add cultural adaptations
        if user_preferences.cultural_preferences:
            enhanced_output = await self._apply_cultural_adaptations(
                enhanced_output, user_preferences.cultural_preferences
            )
        
        # Add interaction enhancements
        if user_preferences.interaction_style == "interactive":
            enhanced_output = await self._add_interactive_elements(enhanced_output, output_format)
        
        return enhanced_output
    
    async def _add_accessibility_features(self, output: str) -> str:
        """Add accessibility features to the output"""
        
        # Add alt text indicators
        output = re.sub(r'(📊|📈|📉|🎯|🔍)', r'\1 [Chart/Graph]', output)
        
        # Add structure indicators
        output = re.sub(r'^(#+\s)', r'\1[Heading] ', output, flags=re.MULTILINE)
        
        # Add list indicators
        output = re.sub(r'^(\s*[•-]\s)', r'\1[List Item] ', output, flags=re.MULTILINE)
        
        return output
    
    async def _optimize_for_mobile(self, output: str) -> str:
        """Optimize output for mobile devices"""
        
        # Break long lines
        lines = output.split('\n')
        optimized_lines = []
        
        for line in lines:
            if len(line) > 80:
                # Break long lines at sentence boundaries
                sentences = line.split('. ')
                if len(sentences) > 1:
                    optimized_lines.extend([s + '.' for s in sentences[:-1]])
                    optimized_lines.append(sentences[-1])
                else:
                    optimized_lines.append(line)
            else:
                optimized_lines.append(line)
        
        # Add mobile-friendly spacing
        mobile_output = []
        for line in optimized_lines:
            mobile_output.append(line)
            if line.strip() and not line.startswith('#') and not line.startswith('|'):
                mobile_output.append('')  # Add extra spacing
        
        return '\n'.join(mobile_output)
    
    async def _apply_cultural_adaptations(self, output: str, 
                                        cultural_preferences: Dict[str, Any]) -> str:
        """Apply cultural adaptations to the output"""
        
        # Example adaptations (would be expanded in real implementation)
        if cultural_preferences.get("locale") == "ja-JP":
            # More formal tone for Japanese context
            output = output.replace("Hi!", "こんにちは。")
            output = output.replace("Great!", "素晴らしい")
        
        elif cultural_preferences.get("locale") == "de-DE":
            # More structured approach for German context
            output = re.sub(r'(?m)^##\s', '## § ', output)  # Add section symbols
        
        return output
    
    async def _add_interactive_elements(self, output: str, 
                                      output_format: OutputFormat) -> str:
        """Add interactive elements to the output"""
        
        if output_format == OutputFormat.CONVERSATIONAL:
            # Add engagement questions
            interactive_elements = [
                "\n💭 **Think about this:** How does this relate to your specific situation?",
                "\n🤔 **Consider:** What would be the biggest challenge in implementing this?",
                "\n💡 **Quick question:** Which of these options resonates most with you?"
            ]
            
            # Add one interactive element
            output += interactive_elements[0]
        
        elif output_format == OutputFormat.STEP_BY_STEP_GUIDE:
            # Add progress tracking
            output = re.sub(r'### Step (\d+):', r'### Step \1: [Progress: \1/10]', output)
        
        return output
    
    async def _calculate_quality_metrics(self, 
                                       output: str,
                                       output_format: OutputFormat,
                                       content: ContentStructure) -> OutputQuality:
        """Calculate quality metrics for the generated output"""
        
        # Readability (simplified calculation)
        sentences = len(re.findall(r'[.!?]+', output))
        words = len(output.split())
        avg_sentence_length = words / max(sentences, 1)
        readability_score = max(0.0, min(1.0, 1.0 - (avg_sentence_length - 15) / 20))
        
        # Completeness (based on content coverage)
        primary_items_covered = 0
        for item in content.primary_information:
            item_content = str(item.get("content", item))
            if any(word in output.lower() for word in item_content.lower().split()[:3]):
                primary_items_covered += 1
        
        completeness_score = primary_items_covered / max(len(content.primary_information), 1)
        
        # Relevance (based on format appropriateness)
        template = self.format_templates[output_format]
        required_elements = template["elements"]
        elements_present = sum(1 for element in required_elements 
                             if element.replace("_", " ") in output.lower())
        relevance_score = elements_present / len(required_elements)
        
        # Accessibility (basic calculation)
        accessibility_score = 0.8  # Base score
        if "alt text" in output.lower() or "[" in output:
            accessibility_score += 0.1
        if re.search(r'^#+\s', output, re.MULTILINE):  # Has headers
            accessibility_score += 0.1
        
        # Engagement (based on interactive elements)
        engagement_elements = len(re.findall(r'[?!]|💭|🤔|💡|➡️', output))
        engagement_score = min(1.0, engagement_elements / 5)
        
        # Actionability (based on action items and next steps)
        action_indicators = len(re.findall(r'next steps?|action|recommend|should|must', output, re.IGNORECASE))
        actionability_score = min(1.0, action_indicators / 3)
        
        # Overall quality (weighted average)
        overall_quality = (
            readability_score * 0.2 +
            completeness_score * 0.25 +
            relevance_score * 0.25 +
            accessibility_score * 0.1 +
            engagement_score * 0.1 +
            actionability_score * 0.1
        )
        
        return OutputQuality(
            readability_score=readability_score,
            completeness_score=completeness_score,
            relevance_score=relevance_score,
            accessibility_score=accessibility_score,
            engagement_score=engagement_score,
            actionability_score=actionability_score,
            overall_quality=overall_quality
        )
    
    async def _explain_format_choice(self, 
                                   output_format: OutputFormat,
                                   user_preferences: Optional[FormatPreference],
                                   context: Optional[OutputContext],
                                   persona: Optional[UserPersona]) -> str:
        """Explain why a specific format was chosen"""
        
        reasons = []
        
        # Format-specific reasons
        format_explanations = {
            OutputFormat.CONVERSATIONAL: "Chosen for its natural, engaging communication style",
            OutputFormat.STRUCTURED_REPORT: "Selected for comprehensive, organized information presentation",
            OutputFormat.EXECUTIVE_SUMMARY: "Optimized for quick decision-making and high-level insights",
            OutputFormat.TECHNICAL_SPECIFICATION: "Designed for detailed implementation guidance",
            OutputFormat.STEP_BY_STEP_GUIDE: "Perfect for actionable, sequential instructions"
        }
        
        reasons.append(format_explanations.get(output_format, "Standard format for general use"))
        
        # User preference reasons
        if user_preferences and output_format in user_preferences.preferred_formats:
            reasons.append("Matches your stated format preferences")
        
        # Context-based reasons
        if context:
            context_reason = {
                OutputContext.DECISION_MAKING: "Optimized for decision support",
                OutputContext.IMPLEMENTATION: "Focused on actionable implementation details",
                OutputContext.LEARNING: "Designed for educational and explanatory content"
            }.get(context, "Appropriate for the usage context")
            reasons.append(context_reason)
        
        # Persona-based reasons
        if persona:
            persona_reason = {
                UserPersona.EXECUTIVE: "Tailored for executive-level consumption",
                UserPersona.DEVELOPER: "Optimized for technical implementation",
                UserPersona.GENERAL_USER: "Designed for general accessibility"
            }.get(persona, "Suited to user type")
            reasons.append(persona_reason)
        
        return ". ".join(reasons) + "."
    
    async def _list_customizations(self, 
                                 output_format: OutputFormat,
                                 user_preferences: Optional[FormatPreference]) -> List[str]:
        """List customizations applied to the output"""
        
        customizations = []
        
        if not user_preferences:
            return ["Standard format applied"]
        
        # Detail level customizations
        if user_preferences.detail_preference == "minimal":
            customizations.append("Reduced detail level for conciseness")
        elif user_preferences.detail_preference == "comprehensive":
            customizations.append("Enhanced detail level for thoroughness")
        
        # Technical level adjustments
        if user_preferences.technical_level == "low":
            customizations.append("Simplified technical language")
        elif user_preferences.technical_level == "high":
            customizations.append("Enhanced technical depth")
        
        # Accessibility adaptations
        if user_preferences.accessibility_needs:
            customizations.append("Accessibility features added")
        
        # Device optimizations
        if "mobile" in user_preferences.device_constraints:
            customizations.append("Mobile-optimized formatting")
        
        # Interaction style adaptations
        if user_preferences.interaction_style == "interactive":
            customizations.append("Interactive elements included")
        
        return customizations if customizations else ["Standard format applied"]
    
    async def _create_format_comparison(self, 
                                      formatted_outputs: Dict[OutputFormat, Dict[str, Any]]) -> Dict[str, Any]:
        """Create comparison between different formats"""
        
        comparison = {
            "format_count": len(formatted_outputs),
            "quality_comparison": {},
            "suitability_analysis": {},
            "recommendations": {}
        }
        
        # Quality comparison
        for fmt, output_data in formatted_outputs.items():
            quality = output_data["quality_metrics"]
            comparison["quality_comparison"][fmt.value] = {
                "overall_quality": quality.overall_quality,
                "readability": quality.readability_score,
                "completeness": quality.completeness_score,
                "engagement": quality.engagement_score
            }
        
        # Find best format for each quality metric
        best_overall = max(formatted_outputs.items(), 
                          key=lambda x: x[1]["quality_metrics"].overall_quality)
        best_readable = max(formatted_outputs.items(),
                           key=lambda x: x[1]["quality_metrics"].readability_score)
        best_engaging = max(formatted_outputs.items(),
                           key=lambda x: x[1]["quality_metrics"].engagement_score)
        
        comparison["recommendations"] = {
            "best_overall": best_overall[0].value,
            "most_readable": best_readable[0].value,
            "most_engaging": best_engaging[0].value
        }
        
        return comparison
    
    async def _generate_format_recommendations(self, 
                                             formatted_outputs: Dict[OutputFormat, Dict[str, Any]],
                                             user_preferences: Optional[FormatPreference],
                                             context: Optional[OutputContext]) -> List[str]:
        """Generate recommendations for format selection"""
        
        recommendations = []
        
        # Quality-based recommendations
        quality_scores = {fmt: data["quality_metrics"].overall_quality 
                         for fmt, data in formatted_outputs.items()}
        
        best_format = max(quality_scores, key=quality_scores.get)
        recommendations.append(f"For best overall quality, use {best_format.value}")
        
        # Context-based recommendations
        if context == OutputContext.DECISION_MAKING:
            decision_formats = [OutputFormat.EXECUTIVE_SUMMARY, OutputFormat.DECISION_MATRIX]
            available_decision_formats = [fmt for fmt in decision_formats if fmt in formatted_outputs]
            if available_decision_formats:
                recommendations.append(f"For decision-making, consider {available_decision_formats[0].value}")
        
        # User preference alignment
        if user_preferences and user_preferences.time_constraints == "urgent":
            quick_formats = [OutputFormat.EXECUTIVE_SUMMARY, OutputFormat.CONVERSATIONAL]
            available_quick = [fmt for fmt in quick_formats if fmt in formatted_outputs]
            if available_quick:
                recommendations.append(f"For urgent needs, use {available_quick[0].value}")
        
        return recommendations
    
    async def _generate_adaptive_suggestions(self, 
                                           content: ContentStructure,
                                           user_preferences: Optional[FormatPreference],
                                           context: Optional[OutputContext]) -> List[str]:
        """Generate suggestions for adaptive improvements"""
        
        suggestions = []
        
        # Content-based suggestions
        complexity = await self._analyze_content_complexity(content)
        if complexity > 0.7:
            suggestions.append("Consider using progressive disclosure for complex content")
        
        if len(content.action_items) > 5:
            suggestions.append("Break down action items into phases for better manageability")
        
        # User preference suggestions
        if user_preferences:
            if user_preferences.interaction_style == "passive":
                suggestions.append("Add more interactive elements to increase engagement")
            
            if "mobile" in user_preferences.device_constraints:
                suggestions.append("Consider shorter sections for mobile consumption")
        
        # Context suggestions
        if context == OutputContext.LEARNING:
            suggestions.append("Add examples and practice exercises for better learning outcomes")
        
        return suggestions
    
    async def _update_formatting_metrics(self, 
                                       formatted_outputs: Dict[OutputFormat, Dict[str, Any]]):
        """Update performance metrics"""
        
        self.formatting_metrics["total_formats_generated"] += len(formatted_outputs)
        
        # Track quality scores
        for fmt, data in formatted_outputs.items():
            quality = data["quality_metrics"].overall_quality
            self.formatting_metrics["quality_scores"].append(quality)
        
        # Track format usage
        for fmt in formatted_outputs.keys():
            fmt_name = fmt.value
            if fmt_name not in self.formatting_metrics["format_preferences_learned"]:
                self.formatting_metrics["format_preferences_learned"][fmt_name] = 0
            self.formatting_metrics["format_preferences_learned"][fmt_name] += 1


# CLI Interface and Testing
async def main():
    """Main function for testing the enhanced output format engine"""
    
    print("🎨 Enhanced Output Format Engine - Testing Multiple Formats")
    print("=" * 70)
    
    # Initialize the engine
    engine = EnhancedOutputFormatEngine()
    
    # Create sample content
    sample_content = ContentStructure(
        primary_information=[
            {
                "id": "insight_1",
                "content": "Market analysis shows 35% growth opportunity in Q4",
                "category": "Performance",
                "option": "Option A"
            },
            {
                "id": "insight_2", 
                "content": "Customer satisfaction scores increased by 12% this quarter",
                "category": "Quality",
                "option": "Option B"
            },
            {
                "id": "insight_3",
                "content": "Implementation timeline estimated at 6-8 weeks with current resources",
                "category": "Timeline",
                "option": "Option A"
            }
        ],
        supporting_details=[
            {
                "id": "detail_1",
                "content": "Based on analysis of 500+ customer interviews",
                "related_to": "insight_1"
            },
            {
                "id": "detail_2",
                "content": "NPS score improved from 7.2 to 8.1",
                "related_to": "insight_2"
            }
        ],
        metadata={
            "title": "Q4 Strategic Analysis",
            "description": "Comprehensive analysis of market opportunities and performance metrics"
        },
        relationships=[
            {"from": "insight_1", "to": "insight_3", "type": "impacts", "score": 8.5}
        ],
        action_items=[
            {
                "id": "action_1",
                "content": "Initiate market expansion planning for Q4 opportunity",
                "priority": "high",
                "timeline": "Next 2 weeks"
            },
            {
                "id": "action_2",
                "content": "Develop customer satisfaction improvement roadmap",
                "priority": "medium",
                "timeline": "End of month"
            }
        ],
        references=[
            {"content": "Q3 Market Research Report - Internal Analysis Team"}
        ],
        confidence_indicators={
            "insight_1": 0.85,
            "insight_2": 0.92,
            "insight_3": 0.71
        }
    )
    
    # Create user preferences
    user_preferences = FormatPreference(
        preferred_formats=[OutputFormat.EXECUTIVE_SUMMARY, OutputFormat.CONVERSATIONAL],
        technical_level="medium",
        detail_preference="balanced",
        interaction_style="interactive",
        time_constraints="normal",
        accessibility_needs=[],
        device_constraints=["desktop"],
        cultural_preferences={"locale": "en-US"}
    )
    
    # Test multiple format generation
    print("🚀 Generating multiple output formats...")
    
    start_time = time.time()
    
    results = await engine.generate_multiple_formats(
        content=sample_content,
        user_preferences=user_preferences,
        context=OutputContext.DECISION_MAKING,
        persona=UserPersona.EXECUTIVE
    )
    
    generation_time = time.time() - start_time
    
    print(f"✅ Generated {len(results['formats'])} formats in {generation_time:.2f} seconds")
    print()
    
    # Display results for each format
    for output_format, data in results["formats"].items():
        print(f"📄 {output_format.value.replace('_', ' ').title()}")
        print("-" * 50)
        
        # Show quality metrics
        quality = data["quality_metrics"]
        print(f"Quality Score: {quality.overall_quality:.1%}")
        print(f"Readability: {quality.readability_score:.1%}")
        print(f"Completeness: {quality.completeness_score:.1%}")
        print(f"Engagement: {quality.engagement_score:.1%}")
        print()
        
        # Show format rationale
        print(f"Why this format: {data['metadata']['format_rationale']}")
        print()
        
        # Show first 300 characters of content
        content_preview = data["content"][:300] + "..." if len(data["content"]) > 300 else data["content"]
        print("Content Preview:")
        print(content_preview)
        print()
        print("=" * 70)
        print()
    
    # Show format comparison
    comparison = results["format_comparison"]
    print("📊 Format Comparison")
    print("-" * 30)
    print(f"Best Overall Quality: {comparison['recommendations']['best_overall']}")
    print(f"Most Readable: {comparison['recommendations']['most_readable']}")
    print(f"Most Engaging: {comparison['recommendations']['most_engaging']}")
    print()
    
    # Show recommendations
    print("💡 Format Recommendations:")
    for rec in results["recommendations"]:
        print(f"  • {rec}")
    print()
    
    # Show adaptive suggestions
    print("🔧 Adaptive Suggestions:")
    for suggestion in results["adaptive_suggestions"]:
        print(f"  • {suggestion}")
    print()
    
    print("🎉 Enhanced Output Format Engine testing complete!")


if __name__ == "__main__":
    asyncio.run(main())
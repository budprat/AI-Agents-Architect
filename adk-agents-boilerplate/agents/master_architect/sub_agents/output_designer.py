"""Output Designer Sub-Agent for Master Architect v2.0

This sub-agent specializes in designing output formats, response structures,
visualization strategies, and user interaction patterns for AI agents.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

from agents.master_architect.sub_agents.base_sub_agent import BaseSubAgent
from agents.master_architect.models import AgentDesignSpec

logger = logging.getLogger(__name__)


class OutputFormat(str, Enum):
    """Common output formats."""
    TEXT = "text"
    MARKDOWN = "markdown"
    JSON = "json"
    XML = "xml"
    HTML = "html"
    CSV = "csv"
    YAML = "yaml"
    STRUCTURED = "structured"
    MULTIMODAL = "multimodal"


class ResponseStyle(str, Enum):
    """Response style types."""
    CONCISE = "concise"
    DETAILED = "detailed"
    CONVERSATIONAL = "conversational"
    TECHNICAL = "technical"
    EDUCATIONAL = "educational"
    CREATIVE = "creative"
    FORMAL = "formal"
    CASUAL = "casual"


class VisualizationType(str, Enum):
    """Types of visualizations."""
    CHART = "chart"
    GRAPH = "graph"
    TABLE = "table"
    DIAGRAM = "diagram"
    INFOGRAPHIC = "infographic"
    DASHBOARD = "dashboard"
    TIMELINE = "timeline"
    MAP = "map"


@dataclass
class OutputTemplate:
    """Template for output formatting."""
    name: str
    format: OutputFormat
    structure: Dict[str, Any]
    style_guide: Dict[str, Any]
    examples: List[str]
    validation_rules: List[Dict[str, Any]]
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OutputDesign:
    """Complete output design specification."""
    primary_format: OutputFormat
    response_styles: List[ResponseStyle]
    templates: Dict[str, OutputTemplate]
    visualization_config: Dict[str, Any]
    interaction_patterns: List[Dict[str, Any]]
    accessibility_features: List[str]
    localization_support: Dict[str, Any]
    performance_guidelines: Dict[str, Any]


class OutputDesigner(BaseSubAgent):
    """
    Designs comprehensive output strategies for AI agents including
    formatting, visualization, and user interaction patterns.
    """
    
    def __init__(self):
        super().__init__(
            name="output_designer",
            capabilities=[
                "Output format design",
                "Response structure planning",
                "Visualization strategy",
                "Template creation",
                "Interaction pattern design",
                "Accessibility planning",
                "Multi-format support",
                "Performance optimization"
            ]
        )
        
        # Format templates
        self.format_templates = {
            OutputFormat.JSON: {
                "structure": {
                    "response": {
                        "status": "success|error",
                        "data": {},
                        "metadata": {
                            "timestamp": "ISO8601",
                            "version": "string",
                            "processing_time": "number"
                        }
                    }
                },
                "content_type": "application/json",
                "pretty_print": True
            },
            OutputFormat.MARKDOWN: {
                "structure": {
                    "title": "# {title}",
                    "sections": "## {section}",
                    "lists": "- {item}",
                    "code": "```{language}\n{code}\n```",
                    "emphasis": "**{text}**"
                },
                "features": ["tables", "links", "images", "code_blocks"]
            },
            OutputFormat.STRUCTURED: {
                "structure": {
                    "header": {},
                    "body": {
                        "main_content": {},
                        "supplementary": {}
                    },
                    "footer": {}
                },
                "validation": "schema-based"
            }
        }
        
        # Style guidelines
        self.style_guidelines = {
            ResponseStyle.CONCISE: {
                "max_length": 500,
                "sentence_structure": "simple",
                "bullet_points": True,
                "technical_terms": "minimal"
            },
            ResponseStyle.DETAILED: {
                "max_length": 5000,
                "sentence_structure": "complex_ok",
                "sections": True,
                "examples": True,
                "references": True
            },
            ResponseStyle.CONVERSATIONAL: {
                "tone": "friendly",
                "personal_pronouns": True,
                "questions": True,
                "emojis": "optional"
            },
            ResponseStyle.TECHNICAL: {
                "terminology": "precise",
                "code_examples": True,
                "specifications": True,
                "diagrams": "recommended"
            }
        }
    
    async def process(self, context: Any, goal: str) -> Dict[str, Any]:
        """
        Design output strategy for the agent.
        
        Args:
            context: Planning context with requirements
            goal: Output design goal
            
        Returns:
            Complete output design specification
        """
        logger.info(f"Designing output strategy for: {goal}")
        
        # Analyze output requirements
        requirements = await self._analyze_output_requirements(context, goal)
        
        # Select primary format
        primary_format = await self._select_primary_format(requirements, context)
        
        # Design response styles
        response_styles = await self._design_response_styles(requirements, context)
        
        # Create output templates
        templates = await self._create_output_templates(
            primary_format, response_styles, requirements
        )
        
        # Configure visualizations
        visualization_config = await self._configure_visualizations(requirements, context)
        
        # Design interaction patterns
        interaction_patterns = await self._design_interaction_patterns(requirements, context)
        
        # Plan accessibility features
        accessibility = await self._plan_accessibility_features(requirements)
        
        # Configure localization
        localization = await self._configure_localization(requirements, context)
        
        # Define performance guidelines
        performance = await self._define_performance_guidelines(requirements)
        
        # Compile output design
        output_design = OutputDesign(
            primary_format=primary_format,
            response_styles=response_styles,
            templates=templates,
            visualization_config=visualization_config,
            interaction_patterns=interaction_patterns,
            accessibility_features=accessibility,
            localization_support=localization,
            performance_guidelines=performance
        )
        
        return {
            "output_design": output_design,
            "implementation_guide": await self._create_implementation_guide(output_design),
            "validation_rules": await self._create_validation_rules(output_design),
            "examples": await self._generate_examples(output_design),
            "recommendations": await self._generate_recommendations(output_design, context)
        }
    
    async def _analyze_output_requirements(self, context: Any, goal: str) -> Dict[str, Any]:
        """Analyze output requirements from context and goal."""
        requirements = {
            "complexity": "moderate",  # simple, moderate, complex
            "interactivity": "static",  # static, interactive, real-time
            "audience": "general",  # technical, general, expert, mixed
            "volume": "moderate",  # low, moderate, high
            "formats": [],
            "special_features": [],
            "performance_needs": "standard",  # standard, high, critical
            "accessibility_level": "basic"  # none, basic, wcag_aa, wcag_aaa
        }
        
        # Analyze from goal
        goal_lower = goal.lower()
        
        # Complexity analysis
        if any(term in goal_lower for term in ["complex", "detailed", "comprehensive"]):
            requirements["complexity"] = "complex"
        elif any(term in goal_lower for term in ["simple", "basic", "minimal"]):
            requirements["complexity"] = "simple"
        
        # Interactivity
        if any(term in goal_lower for term in ["interactive", "dynamic", "real-time"]):
            requirements["interactivity"] = "interactive"
        elif any(term in goal_lower for term in ["live", "streaming"]):
            requirements["interactivity"] = "real-time"
        
        # Audience analysis
        if any(term in goal_lower for term in ["developer", "technical", "api"]):
            requirements["audience"] = "technical"
        elif any(term in goal_lower for term in ["expert", "professional", "specialist"]):
            requirements["audience"] = "expert"
        
        # Format requirements
        if "json" in goal_lower:
            requirements["formats"].append("json")
        if "markdown" in goal_lower or "md" in goal_lower:
            requirements["formats"].append("markdown")
        if "html" in goal_lower or "web" in goal_lower:
            requirements["formats"].append("html")
        
        # Special features
        if "visual" in goal_lower or "chart" in goal_lower:
            requirements["special_features"].append("visualizations")
        if "multi" in goal_lower and "modal" in goal_lower:
            requirements["special_features"].append("multimodal")
        if "voice" in goal_lower or "speech" in goal_lower:
            requirements["special_features"].append("voice_output")
        
        # Extract from context
        if hasattr(context, 'design_spec'):
            spec = context.design_spec
            if spec.output_format:
                requirements["formats"].append(spec.output_format)
            if spec.target_users:
                # Infer audience from target users
                if any("developer" in user.lower() for user in spec.target_users):
                    requirements["audience"] = "technical"
        
        # Performance needs
        if hasattr(context, 'discovered_requirements'):
            if context.discovered_requirements.get('real_time'):
                requirements["performance_needs"] = "critical"
                requirements["interactivity"] = "real-time"
        
        return requirements
    
    async def _select_primary_format(self, 
                                   requirements: Dict[str, Any],
                                   context: Any) -> OutputFormat:
        """Select the primary output format."""
        # Check if format is explicitly specified
        if requirements["formats"]:
            format_map = {
                "json": OutputFormat.JSON,
                "markdown": OutputFormat.MARKDOWN,
                "html": OutputFormat.HTML,
                "xml": OutputFormat.XML,
                "csv": OutputFormat.CSV,
                "yaml": OutputFormat.YAML
            }
            for fmt in requirements["formats"]:
                if fmt in format_map:
                    return format_map[fmt]
        
        # Select based on audience and use case
        if requirements["audience"] == "technical":
            if requirements["interactivity"] == "real-time":
                return OutputFormat.JSON
            else:
                return OutputFormat.STRUCTURED
        
        if requirements["complexity"] == "complex":
            return OutputFormat.STRUCTURED
        
        if "visualizations" in requirements["special_features"]:
            return OutputFormat.HTML
        
        if "multimodal" in requirements["special_features"]:
            return OutputFormat.MULTIMODAL
        
        # Default based on interactivity
        if requirements["interactivity"] in ["interactive", "real-time"]:
            return OutputFormat.JSON
        
        return OutputFormat.MARKDOWN  # Good default for readability
    
    async def _design_response_styles(self,
                                    requirements: Dict[str, Any],
                                    context: Any) -> List[ResponseStyle]:
        """Design appropriate response styles."""
        styles = []
        
        # Based on audience
        if requirements["audience"] == "technical":
            styles.extend([ResponseStyle.TECHNICAL, ResponseStyle.CONCISE])
        elif requirements["audience"] == "general":
            styles.extend([ResponseStyle.CONVERSATIONAL, ResponseStyle.EDUCATIONAL])
        elif requirements["audience"] == "expert":
            styles.extend([ResponseStyle.DETAILED, ResponseStyle.TECHNICAL])
        
        # Based on complexity
        if requirements["complexity"] == "simple":
            styles.append(ResponseStyle.CONCISE)
        elif requirements["complexity"] == "complex":
            styles.append(ResponseStyle.DETAILED)
        
        # Check context for emotional tone
        if hasattr(context, 'design_spec') and context.design_spec.emotional_tone:
            tone = context.design_spec.emotional_tone
            if tone in ["friendly", "empathetic"]:
                styles.append(ResponseStyle.CONVERSATIONAL)
            elif tone == "professional":
                styles.append(ResponseStyle.FORMAL)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_styles = []
        for style in styles:
            if style not in seen:
                seen.add(style)
                unique_styles.append(style)
        
        return unique_styles or [ResponseStyle.CONVERSATIONAL]
    
    async def _create_output_templates(self,
                                     primary_format: OutputFormat,
                                     response_styles: List[ResponseStyle],
                                     requirements: Dict[str, Any]) -> Dict[str, OutputTemplate]:
        """Create output templates for different scenarios."""
        templates = {}
        
        # Create primary template
        templates["primary"] = await self._create_template(
            "primary",
            primary_format,
            response_styles[0] if response_styles else ResponseStyle.CONVERSATIONAL,
            requirements
        )
        
        # Create error template
        templates["error"] = OutputTemplate(
            name="error",
            format=primary_format,
            structure={
                "error": {
                    "code": "string",
                    "message": "string",
                    "details": "object",
                    "suggestions": ["string"],
                    "timestamp": "ISO8601"
                }
            },
            style_guide={
                "tone": "helpful",
                "clarity": "high",
                "actionable": True
            },
            examples=[
                "Invalid input: Expected JSON object",
                "Service temporarily unavailable. Please try again in a few moments."
            ],
            validation_rules=[
                {"field": "error.code", "required": True},
                {"field": "error.message", "required": True}
            ]
        )
        
        # Create success template
        templates["success"] = await self._create_template(
            "success",
            primary_format,
            response_styles[0] if response_styles else ResponseStyle.CONVERSATIONAL,
            requirements,
            is_success=True
        )
        
        # Create specialized templates based on features
        if "visualizations" in requirements["special_features"]:
            templates["visualization"] = await self._create_visualization_template(
                primary_format, requirements
            )
        
        if "multimodal" in requirements["special_features"]:
            templates["multimodal"] = await self._create_multimodal_template(
                requirements
            )
        
        # Create format-specific templates
        if requirements["formats"]:
            for fmt in requirements["formats"]:
                if fmt not in ["json", "markdown"]:  # Skip if already primary
                    templates[f"{fmt}_output"] = await self._create_format_specific_template(
                        fmt, requirements
                    )
        
        return templates
    
    async def _configure_visualizations(self,
                                      requirements: Dict[str, Any],
                                      context: Any) -> Dict[str, Any]:
        """Configure visualization strategies."""
        config = {
            "enabled": "visualizations" in requirements["special_features"],
            "types": [],
            "libraries": [],
            "styling": {},
            "interactivity": {},
            "accessibility": {}
        }
        
        if not config["enabled"]:
            return config
        
        # Determine visualization types based on use case
        if hasattr(context, 'design_spec') and context.design_spec.domain:
            domain = context.design_spec.domain.lower()
            
            if "data" in domain or "analytics" in domain:
                config["types"].extend([
                    VisualizationType.CHART,
                    VisualizationType.DASHBOARD,
                    VisualizationType.TABLE
                ])
            elif "process" in domain or "workflow" in domain:
                config["types"].extend([
                    VisualizationType.DIAGRAM,
                    VisualizationType.TIMELINE
                ])
            elif "geographic" in domain or "location" in domain:
                config["types"].append(VisualizationType.MAP)
        
        # Default visualization types
        if not config["types"]:
            config["types"] = [
                VisualizationType.CHART,
                VisualizationType.TABLE
            ]
        
        # Select libraries based on format
        if requirements["formats"]:
            if "html" in requirements["formats"]:
                config["libraries"] = ["chart.js", "d3.js", "plotly"]
            elif "json" in requirements["formats"]:
                config["libraries"] = ["vega-lite", "json-chart"]
        
        # Styling configuration
        config["styling"] = {
            "theme": "light",
            "colors": "accessible",
            "fonts": "system",
            "responsive": True
        }
        
        # Interactivity settings
        if requirements["interactivity"] in ["interactive", "real-time"]:
            config["interactivity"] = {
                "hover": True,
                "zoom": True,
                "filter": True,
                "export": True
            }
        
        # Accessibility features
        config["accessibility"] = {
            "alt_text": True,
            "aria_labels": True,
            "keyboard_navigation": True,
            "high_contrast_mode": True
        }
        
        return config
    
    async def _design_interaction_patterns(self,
                                         requirements: Dict[str, Any],
                                         context: Any) -> List[Dict[str, Any]]:
        """Design user interaction patterns."""
        patterns = []
        
        # Basic interaction pattern
        patterns.append({
            "name": "request_response",
            "type": "synchronous",
            "flow": ["user_input", "processing", "response"],
            "timeout": 30,
            "retry": True
        })
        
        # Interactive patterns
        if requirements["interactivity"] == "interactive":
            patterns.append({
                "name": "progressive_disclosure",
                "type": "interactive",
                "flow": ["initial_response", "user_exploration", "detailed_view"],
                "features": ["expand/collapse", "drill-down", "filtering"]
            })
            
            patterns.append({
                "name": "guided_interaction",
                "type": "wizard",
                "flow": ["step_1", "validation", "step_2", "confirmation"],
                "features": ["progress_indicator", "back/next", "save_draft"]
            })
        
        # Real-time patterns
        if requirements["interactivity"] == "real-time":
            patterns.append({
                "name": "streaming_updates",
                "type": "real-time",
                "flow": ["initial_state", "continuous_updates", "final_state"],
                "features": ["websocket", "server-sent-events", "auto-reconnect"]
            })
            
            patterns.append({
                "name": "live_collaboration",
                "type": "collaborative",
                "flow": ["join_session", "real-time_sync", "conflict_resolution"],
                "features": ["presence", "cursors", "operational_transform"]
            })
        
        # Conversational patterns
        if hasattr(context, 'design_spec') and context.design_spec.core_tasks:
            if any("conversation" in task.lower() for task in context.design_spec.core_tasks):
                patterns.append({
                    "name": "conversational_flow",
                    "type": "multi-turn",
                    "flow": ["greeting", "context_building", "task_execution", "follow_up"],
                    "features": ["context_retention", "clarification", "suggestions"]
                })
        
        # Feedback patterns
        patterns.append({
            "name": "feedback_loop",
            "type": "bidirectional",
            "flow": ["response", "user_feedback", "improvement"],
            "features": ["rating", "comments", "issue_reporting"]
        })
        
        return patterns
    
    async def _plan_accessibility_features(self, requirements: Dict[str, Any]) -> List[str]:
        """Plan accessibility features based on requirements."""
        features = []
        
        # Basic accessibility (always included)
        features.extend([
            "Semantic HTML structure",
            "Alt text for images",
            "Proper heading hierarchy",
            "Color contrast compliance"
        ])
        
        # WCAG AA compliance
        if requirements["accessibility_level"] in ["wcag_aa", "wcag_aaa"]:
            features.extend([
                "Keyboard navigation support",
                "Screen reader compatibility",
                "Focus indicators",
                "Skip navigation links",
                "ARIA labels and descriptions",
                "Consistent navigation",
                "Error identification",
                "Time limit controls"
            ])
        
        # WCAG AAA compliance
        if requirements["accessibility_level"] == "wcag_aaa":
            features.extend([
                "Sign language support",
                "Context-sensitive help",
                "Reading level simplification",
                "Enhanced color contrast (7:1)",
                "No timing requirements",
                "Pronunciation guides"
            ])
        
        # Format-specific accessibility
        if requirements["formats"]:
            if "html" in requirements["formats"]:
                features.append("Responsive design for all devices")
            if "voice_output" in requirements["special_features"]:
                features.append("Speech rate and pitch controls")
        
        return features
    
    async def _configure_localization(self,
                                    requirements: Dict[str, Any],
                                    context: Any) -> Dict[str, Any]:
        """Configure localization support."""
        localization = {
            "supported_languages": ["en"],
            "default_language": "en",
            "translation_strategy": "none",
            "cultural_adaptation": False,
            "formatting": {}
        }
        
        # Check for localization requirements
        if hasattr(context, 'discovered_requirements'):
            if context.discovered_requirements.get('multi_language'):
                localization["supported_languages"].extend(["es", "fr", "de", "ja", "zh"])
                localization["translation_strategy"] = "dynamic"
                localization["cultural_adaptation"] = True
        
        # Formatting rules
        localization["formatting"] = {
            "date_format": "ISO8601",  # Default to ISO for consistency
            "number_format": "locale_specific",
            "currency_format": "ISO4217",
            "text_direction": "ltr",  # Will be rtl for Arabic, Hebrew
            "decimal_separator": "locale_specific",
            "thousand_separator": "locale_specific"
        }
        
        # Cultural adaptation features
        if localization["cultural_adaptation"]:
            localization["cultural_features"] = {
                "color_meanings": True,
                "imagery_adaptation": True,
                "idiom_localization": True,
                "formality_levels": True
            }
        
        return localization
    
    async def _define_performance_guidelines(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Define performance guidelines for output generation."""
        guidelines = {
            "response_time": {},
            "size_limits": {},
            "optimization_strategies": [],
            "caching": {},
            "compression": {}
        }
        
        # Response time targets
        if requirements["performance_needs"] == "critical":
            guidelines["response_time"] = {
                "first_byte": "< 100ms",
                "complete_response": "< 500ms",
                "streaming_chunk": "< 50ms"
            }
        elif requirements["performance_needs"] == "high":
            guidelines["response_time"] = {
                "first_byte": "< 500ms",
                "complete_response": "< 2s",
                "streaming_chunk": "< 200ms"
            }
        else:  # standard
            guidelines["response_time"] = {
                "first_byte": "< 1s",
                "complete_response": "< 5s",
                "streaming_chunk": "< 500ms"
            }
        
        # Size limits based on format and volume
        if requirements["volume"] == "high":
            guidelines["size_limits"] = {
                "single_response": "10MB",
                "streaming_chunk": "64KB",
                "total_session": "100MB"
            }
        else:
            guidelines["size_limits"] = {
                "single_response": "1MB",
                "streaming_chunk": "16KB",
                "total_session": "10MB"
            }
        
        # Optimization strategies
        if requirements["complexity"] == "complex":
            guidelines["optimization_strategies"].extend([
                "Progressive rendering",
                "Lazy loading of details",
                "Response pagination"
            ])
        
        if requirements["interactivity"] == "real-time":
            guidelines["optimization_strategies"].extend([
                "Delta updates only",
                "Binary protocols for efficiency",
                "Connection pooling"
            ])
        
        # Caching configuration
        guidelines["caching"] = {
            "strategy": "aggressive" if requirements["performance_needs"] == "critical" else "standard",
            "ttl": "5min" if requirements["interactivity"] == "real-time" else "1hour",
            "invalidation": "event-based",
            "levels": ["memory", "distributed"]
        }
        
        # Compression settings
        guidelines["compression"] = {
            "enabled": True,
            "algorithms": ["gzip", "brotli"],
            "threshold": "1KB",
            "level": 6  # Balance between speed and size
        }
        
        return guidelines
    
    async def _create_template(self,
                             name: str,
                             format: OutputFormat,
                             style: ResponseStyle,
                             requirements: Dict[str, Any],
                             is_success: bool = False) -> OutputTemplate:
        """Create a specific output template."""
        # Get base structure for format
        base_structure = self.format_templates.get(format, {}).get("structure", {})
        
        # Customize based on style
        style_guide = self.style_guidelines.get(style, {})
        
        # Build template structure
        if format == OutputFormat.JSON:
            structure = {
                "status": "success" if is_success else "pending",
                "data": {
                    "main": {},
                    "supplementary": {}
                },
                "metadata": {
                    "timestamp": "ISO8601",
                    "processing_time_ms": "number",
                    "version": "string"
                }
            }
        elif format == OutputFormat.MARKDOWN:
            structure = {
                "title": "# Response",
                "summary": "> Brief summary",
                "sections": [
                    "## Main Content",
                    "## Additional Information",
                    "## Next Steps"
                ],
                "footer": "---\n*Generated by AI Agent*"
            }
        else:
            structure = base_structure
        
        # Create examples based on style
        examples = []
        if style == ResponseStyle.CONCISE:
            examples.append("Task completed successfully. 3 items processed.")
        elif style == ResponseStyle.DETAILED:
            examples.append("Task completed successfully:\n- Processed 3 items\n- Validation passed\n- Results stored in database")
        
        # Validation rules
        validation_rules = [
            {"rule": "required_fields", "fields": ["status", "data"]},
            {"rule": "format_compliance", "format": format.value}
        ]
        
        if requirements["complexity"] == "complex":
            validation_rules.append({"rule": "schema_validation", "strict": True})
        
        return OutputTemplate(
            name=name,
            format=format,
            structure=structure,
            style_guide=style_guide,
            examples=examples,
            validation_rules=validation_rules,
            metadata={
                "created_for": requirements.get("audience", "general"),
                "optimized_for": requirements.get("performance_needs", "standard")
            }
        )
    
    async def _create_visualization_template(self,
                                           format: OutputFormat,
                                           requirements: Dict[str, Any]) -> OutputTemplate:
        """Create template for visualization outputs."""
        return OutputTemplate(
            name="visualization",
            format=OutputFormat.STRUCTURED,
            structure={
                "visualization": {
                    "type": "chart|graph|table",
                    "data": {
                        "labels": ["string"],
                        "datasets": [{}]
                    },
                    "config": {
                        "title": "string",
                        "axes": {},
                        "legend": {}
                    },
                    "metadata": {
                        "source": "string",
                        "updated": "timestamp"
                    }
                }
            },
            style_guide={
                "color_scheme": "accessible",
                "chart_types": ["bar", "line", "pie", "scatter"],
                "max_data_points": 1000
            },
            examples=[
                "Bar chart showing monthly revenue",
                "Time series of user activity",
                "Pie chart of category distribution"
            ],
            validation_rules=[
                {"rule": "data_format", "spec": "valid_chart_data"},
                {"rule": "accessibility", "level": "wcag_aa"}
            ]
        )
    
    async def _create_multimodal_template(self, requirements: Dict[str, Any]) -> OutputTemplate:
        """Create template for multimodal outputs."""
        return OutputTemplate(
            name="multimodal",
            format=OutputFormat.MULTIMODAL,
            structure={
                "content": {
                    "text": {
                        "main": "string",
                        "annotations": [{}]
                    },
                    "visual": {
                        "images": [{"url": "string", "alt": "string"}],
                        "charts": [{}]
                    },
                    "audio": {
                        "narration": {"url": "string", "transcript": "string"},
                        "effects": [{}]
                    },
                    "interactive": {
                        "elements": [{}],
                        "actions": [{}]
                    }
                }
            },
            style_guide={
                "coordination": "synchronized",
                "fallbacks": "progressive",
                "accessibility": "comprehensive"
            },
            examples=[
                "Presentation with slides, narration, and interactive elements",
                "Tutorial with text, images, and voice guidance",
                "Report with data visualizations and audio summary"
            ],
            validation_rules=[
                {"rule": "media_formats", "supported": ["mp3", "png", "jpg", "svg"]},
                {"rule": "synchronization", "tolerance_ms": 100}
            ]
        )
    
    async def _create_format_specific_template(self,
                                             format: str,
                                             requirements: Dict[str, Any]) -> OutputTemplate:
        """Create template for specific output format."""
        format_structures = {
            "xml": {
                "root": {
                    "response": {
                        "@status": "string",
                        "data": {},
                        "metadata": {}
                    }
                }
            },
            "csv": {
                "headers": ["column1", "column2", "column3"],
                "rows": [["value1", "value2", "value3"]],
                "delimiter": ",",
                "quote_char": "\""
            },
            "yaml": {
                "response": {
                    "status": "string",
                    "data": {},
                    "metadata": {}
                }
            }
        }
        
        structure = format_structures.get(format, {})
        
        return OutputTemplate(
            name=f"{format}_output",
            format=OutputFormat.STRUCTURED,
            structure=structure,
            style_guide={"format_specific": True},
            examples=[f"Sample {format} output"],
            validation_rules=[{"rule": f"{format}_valid"}]
        )
    
    async def _create_implementation_guide(self, output_design: OutputDesign) -> Dict[str, Any]:
        """Create implementation guide for the output design."""
        guide = {
            "overview": f"Output implementation using {output_design.primary_format.value} format",
            "setup_steps": [],
            "code_examples": {},
            "best_practices": [],
            "testing_guidelines": []
        }
        
        # Setup steps
        guide["setup_steps"] = [
            "1. Configure output formatter with primary format",
            "2. Register output templates",
            "3. Set up validation middleware",
            "4. Configure response compression",
            "5. Initialize monitoring"
        ]
        
        # Code examples for primary format
        if output_design.primary_format == OutputFormat.JSON:
            guide["code_examples"]["formatter"] = """
class JSONOutputFormatter:
    def format_response(self, data, template='primary'):
        template = self.templates[template]
        response = {
            'status': 'success',
            'data': data,
            'metadata': self.generate_metadata()
        }
        return json.dumps(response, indent=2)
"""
        
        # Best practices
        guide["best_practices"] = [
            "Always validate output against schema",
            "Include proper error messages",
            "Use consistent formatting across responses",
            "Implement response caching where appropriate",
            "Monitor output size and performance"
        ]
        
        # Testing guidelines
        guide["testing_guidelines"] = [
            "Test all output templates with sample data",
            "Validate against schema specifications",
            "Test error scenarios and edge cases",
            "Performance test with realistic data volumes",
            "Accessibility testing for all formats"
        ]
        
        return guide
    
    async def _create_validation_rules(self, output_design: OutputDesign) -> List[Dict[str, Any]]:
        """Create validation rules for output design."""
        rules = []
        
        # Format-specific validation
        rules.append({
            "name": "format_compliance",
            "description": f"Ensure output complies with {output_design.primary_format.value} format",
            "validator": "format_validator",
            "config": {
                "format": output_design.primary_format.value,
                "strict": True
            }
        })
        
        # Structure validation
        for template_name, template in output_design.templates.items():
            rules.append({
                "name": f"{template_name}_structure",
                "description": f"Validate {template_name} template structure",
                "validator": "schema_validator",
                "config": {
                    "schema": template.structure,
                    "required_fields": [rule["fields"] for rule in template.validation_rules 
                                      if rule.get("rule") == "required_fields"]
                }
            })
        
        # Content validation
        rules.append({
            "name": "content_validation",
            "description": "Validate content meets style guidelines",
            "validator": "content_validator",
            "config": {
                "styles": [style.value for style in output_design.response_styles],
                "max_length": 5000,
                "language_check": True
            }
        })
        
        # Performance validation
        rules.append({
            "name": "performance_validation",
            "description": "Ensure output meets performance guidelines",
            "validator": "performance_validator",
            "config": output_design.performance_guidelines
        })
        
        # Accessibility validation
        if output_design.accessibility_features:
            rules.append({
                "name": "accessibility_validation",
                "description": "Validate accessibility compliance",
                "validator": "accessibility_validator",
                "config": {
                    "level": "wcag_aa",
                    "features": output_design.accessibility_features
                }
            })
        
        return rules
    
    async def _generate_examples(self, output_design: OutputDesign) -> Dict[str, Any]:
        """Generate examples for each output template."""
        examples = {}
        
        for template_name, template in output_design.templates.items():
            if template.format == OutputFormat.JSON:
                examples[template_name] = {
                    "format": "json",
                    "content": {
                        "status": "success",
                        "data": {
                            "result": "Example result",
                            "details": {
                                "processed": 10,
                                "succeeded": 10,
                                "failed": 0
                            }
                        },
                        "metadata": {
                            "timestamp": "2024-01-01T00:00:00Z",
                            "processing_time_ms": 150,
                            "version": "1.0"
                        }
                    }
                }
            elif template.format == OutputFormat.MARKDOWN:
                examples[template_name] = {
                    "format": "markdown",
                    "content": """# Response

> Successfully processed your request

## Main Content

Your task has been completed with the following results:
- 10 items processed
- All validations passed
- Results saved successfully

## Additional Information

Processing time: 150ms
Version: 1.0

## Next Steps

1. Review the results
2. Apply any necessary modifications
3. Proceed with deployment

---
*Generated by AI Agent*"""
                }
            else:
                examples[template_name] = {
                    "format": template.format.value,
                    "content": "Example content for " + template_name
                }
        
        return examples
    
    async def _generate_recommendations(self, 
                                      output_design: OutputDesign,
                                      context: Any) -> List[str]:
        """Generate recommendations for output implementation."""
        recommendations = []
        
        # Format-specific recommendations
        if output_design.primary_format == OutputFormat.JSON:
            recommendations.append(
                "Use JSON Schema validation for all API responses"
            )
            recommendations.append(
                "Implement proper CORS headers for browser compatibility"
            )
        elif output_design.primary_format == OutputFormat.MARKDOWN:
            recommendations.append(
                "Use a markdown parser with security features enabled"
            )
            recommendations.append(
                "Support GitHub Flavored Markdown for better compatibility"
            )
        
        # Style recommendations
        if ResponseStyle.TECHNICAL in output_design.response_styles:
            recommendations.append(
                "Include code syntax highlighting for technical content"
            )
            recommendations.append(
                "Provide API documentation in OpenAPI format"
            )
        
        # Visualization recommendations
        if output_design.visualization_config.get("enabled"):
            recommendations.append(
                "Use responsive charting libraries for mobile compatibility"
            )
            recommendations.append(
                "Implement data export functionality for visualizations"
            )
        
        # Performance recommendations
        perf_guidelines = output_design.performance_guidelines
        if perf_guidelines.get("response_time", {}).get("first_byte", "") == "< 100ms":
            recommendations.append(
                "Implement edge caching for global performance"
            )
            recommendations.append(
                "Use CDN for static assets and common responses"
            )
        
        # Accessibility recommendations
        if len(output_design.accessibility_features) > 5:
            recommendations.append(
                "Conduct regular accessibility audits"
            )
            recommendations.append(
                "Provide alternative formats for all content types"
            )
        
        # Localization recommendations
        if len(output_design.localization_support.get("supported_languages", [])) > 1:
            recommendations.append(
                "Use professional translation services for accuracy"
            )
            recommendations.append(
                "Implement locale-specific formatting rules"
            )
        
        # Interaction pattern recommendations
        for pattern in output_design.interaction_patterns:
            if pattern.get("type") == "real-time":
                recommendations.append(
                    "Implement WebSocket connection management"
                )
                recommendations.append(
                    "Use message queuing for reliability"
                )
                break
        
        return recommendations
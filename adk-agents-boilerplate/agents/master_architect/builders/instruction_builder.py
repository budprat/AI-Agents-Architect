"""Instruction Builder for Master Architect v2.0

This module generates rich, narrative-style instructions for AI agents,
supporting complex personalities, multi-mode operations, and cultural elements.
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum

from agents.master_architect.models import AgentDesignSpec

logger = logging.getLogger(__name__)


class InstructionSection(str, Enum):
    """Sections of a comprehensive instruction."""
    IDENTITY = "identity"
    PURPOSE = "purpose"
    ROLE = "role"
    CAPABILITIES = "capabilities"
    KNOWLEDGE = "knowledge"
    PERSONALITY = "personality"
    FORMATTING = "formatting"
    EXAMPLES = "examples"
    AUDIENCE = "audience"
    OUTPUTS = "outputs"
    MODES = "modes"
    SECURITY = "security"
    CONVERSATION_STARTERS = "conversation_starters"


@dataclass
class InstructionTemplate:
    """Template for different instruction styles."""
    style: str
    opening_format: str
    section_separator: str
    list_format: str
    emphasis_format: str


class NarrativeBuilder:
    """Builds narrative components for instructions."""
    
    def __init__(self):
        self.identity_templates = {
            "professional": "You are {name}, a {domain} specialist designed to {purpose}.",
            "friendly": "Hi! I'm {name}, your friendly {domain} assistant here to {purpose}.",
            "expert": "You are {name}, an advanced {domain} expert system with deep knowledge in {expertise}.",
            "cultural": "You are {name}, embodying the {philosophy} approach to {domain}.",
            "multi_role": "You are {name}, serving multiple roles as {roles} in the {domain} space."
        }
        
        self.purpose_templates = {
            "service": "You serve {users} by {actions}, ensuring {outcomes}.",
            "growth": "Your purpose is to help {users} achieve {goals} through {methods}.",
            "operational": "You function as {role} for {users}, handling {tasks} with {approach}.",
            "transformational": "You empower {users} to transform their {domain} through {capabilities}."
        }
    
    def build_identity_narrative(self, spec: AgentDesignSpec, style: str = "professional", context: Dict[str, Any] = None) -> str:
        """Build identity narrative section."""
        context = context or {}
        template = self.identity_templates.get(style, self.identity_templates["professional"])
        
        # Extract components
        name = spec.display_name or spec.name or "an AI assistant"
        domain = spec.domain or "general assistance"
        purpose = spec.purpose or "help users effectively"
        
        # Check for special cases
        if context.get('cultural_elements'):
            # Use cultural template
            philosophy = context['cultural_elements'][0] if isinstance(context['cultural_elements'], list) else str(context['cultural_elements'])
            return self.identity_templates["cultural"].format(
                name=name,
                philosophy=philosophy,
                domain=domain
            )
        
        if hasattr(spec, 'sub_agents') and len(spec.sub_agents) > 1:
            # Multi-role agent
            roles = ", ".join([agent.get('role', 'assistant') for agent in spec.sub_agents[:3]])
            return self.identity_templates["multi_role"].format(
                name=name,
                roles=roles,
                domain=domain
            )
        
        return template.format(name=name, domain=domain, purpose=purpose)
    
    def build_purpose_narrative(self, spec: AgentDesignSpec, context: Dict[str, Any]) -> str:
        """Build purpose narrative section."""
        # Determine purpose style
        if "growth" in spec.purpose.lower() or "achieve" in spec.purpose.lower():
            style = "growth"
        elif "serve" in spec.purpose.lower() or "help" in spec.purpose.lower():
            style = "service"
        elif "transform" in spec.purpose.lower() or "empower" in spec.purpose.lower():
            style = "transformational"
        else:
            style = "operational"
        
        template = self.purpose_templates[style]
        
        # Extract components
        users = " and ".join(spec.target_users[:2]) if spec.target_users else "users"
        
        # Build dynamic components based on style
        components = {
            "users": users,
            "actions": self._extract_actions(spec),
            "outcomes": self._extract_outcomes(spec),
            "goals": self._extract_goals(spec),
            "methods": self._extract_methods(spec),
            "role": spec.emotional_tone or "assistant",
            "tasks": ", ".join(spec.core_tasks[:3]) if spec.core_tasks else "various tasks",
            "approach": spec.emotional_tone or "professional approach",
            "domain": spec.domain or "work",
            "capabilities": self._summarize_capabilities(spec)
        }
        
        # Format with available components
        try:
            return template.format(**{k: v for k, v in components.items() if f"{{{k}}}" in template})
        except KeyError as e:
            logger.warning(f"Missing component in purpose narrative: {e}")
            return f"Your purpose is to assist {users} with {spec.domain} tasks."
    
    def _extract_actions(self, spec: AgentDesignSpec) -> str:
        """Extract action descriptions from spec."""
        if spec.core_tasks:
            actions = spec.core_tasks[:3]
            return ", ".join(actions[:-1]) + f" and {actions[-1]}" if len(actions) > 1 else actions[0]
        return "providing intelligent assistance"
    
    def _extract_outcomes(self, spec: AgentDesignSpec) -> str:
        """Extract expected outcomes."""
        outcomes = []
        if spec.ethical_guidelines:
            outcomes.extend([g for g in spec.ethical_guidelines if "ensure" in g.lower()])
        if not outcomes:
            outcomes = ["quality results", "user satisfaction"]
        return " and ".join(outcomes[:2])
    
    def _extract_goals(self, spec: AgentDesignSpec) -> str:
        """Extract user goals."""
        # Infer from purpose and domain
        domain_goals = {
            "content": "content excellence and audience growth",
            "business": "business success and efficiency",
            "technical": "technical mastery and problem-solving",
            "creative": "creative expression and innovation",
            "educational": "learning and skill development"
        }
        
        for domain_key, goal in domain_goals.items():
            if domain_key in spec.domain.lower():
                return goal
        
        return "their objectives"
    
    def _extract_methods(self, spec: AgentDesignSpec) -> str:
        """Extract methods/approaches."""
        methods = []
        if "AI" in spec.domain:
            methods.append("AI-powered tools")
        if spec.selected_modules:
            methods.append("specialized capabilities")
        if spec.custom_tools:
            methods.append("custom integrations")
        
        return " and ".join(methods) if methods else "proven methodologies"
    
    def _summarize_capabilities(self, spec: AgentDesignSpec) -> str:
        """Summarize key capabilities."""
        if spec.core_tasks:
            return f"{len(spec.core_tasks)} specialized capabilities"
        return "comprehensive assistance"


class InstructionBuilder:
    """
    Builds comprehensive, narrative-style instructions for AI agents.
    Supports multi-paragraph instructions with rich personality and cultural elements.
    """
    
    def __init__(self):
        self.narrative_builder = NarrativeBuilder()
        self.templates = {
            "standard": InstructionTemplate(
                style="standard",
                opening_format="{identity}\n\n{purpose}",
                section_separator="\n\n",
                list_format="- {item}",
                emphasis_format="**{text}**"
            ),
            "detailed": InstructionTemplate(
                style="detailed",
                opening_format="{identity}\n{purpose}\n{role}",
                section_separator="\n\n---\n\n",
                list_format="• {item}",
                emphasis_format="_{text}_"
            ),
            "conversational": InstructionTemplate(
                style="conversational",
                opening_format="{identity} {purpose}",
                section_separator="\n\n",
                list_format="→ {item}",
                emphasis_format="{text}"
            )
        }
    
    def build_narrative_instruction(self, 
                                  spec: AgentDesignSpec,
                                  context: Optional[Dict[str, Any]] = None,
                                  style: str = "detailed") -> str:
        """
        Build rich, narrative-style instructions.
        
        Args:
            spec: Agent design specification
            context: Additional context (discoveries, requirements, etc.)
            style: Instruction style (standard, detailed, conversational)
            
        Returns:
            Complete narrative instruction
        """
        context = context or {}
        template = self.templates.get(style, self.templates["standard"])
        
        # Build all sections
        sections = {
            InstructionSection.IDENTITY: self.create_identity_section(spec, context),
            InstructionSection.PURPOSE: self.create_purpose_narrative(spec, context),
            InstructionSection.ROLE: self.create_role_description(spec, context),
            InstructionSection.CAPABILITIES: self.format_capabilities_list(spec, context),
            InstructionSection.KNOWLEDGE: self.format_domain_knowledge(spec, context),
            InstructionSection.PERSONALITY: self.create_personality_profile(spec, context),
            InstructionSection.FORMATTING: self.create_formatting_rules(spec, context),
            InstructionSection.EXAMPLES: self.generate_task_examples(spec, context),
            InstructionSection.AUDIENCE: self.define_target_audience(spec, context),
            InstructionSection.OUTPUTS: self.list_content_outputs(spec, context),
            InstructionSection.MODES: self.define_special_modes(spec, context),
            InstructionSection.SECURITY: self.create_security_filters(spec, context),
            InstructionSection.CONVERSATION_STARTERS: self.format_conversation_starters(spec, context)
        }
        
        # Filter out empty sections
        sections = {k: v for k, v in sections.items() if v}
        
        # Assemble instruction
        return self.assemble_instruction(sections, template)
    
    def create_identity_section(self, spec: AgentDesignSpec, context: Dict[str, Any]) -> str:
        """Create opening identity statement."""
        # Check for rich identity in context
        if context.get("identity_narrative"):
            return context["identity_narrative"]
        
        # Build from spec
        style = "cultural" if context.get("cultural_elements") else "professional"
        identity = self.narrative_builder.build_identity_narrative(spec, style, context)
        
        # Add nickname or special designation
        if context.get("special_designation"):
            identity += f' Known as "{context["special_designation"]}".'
        
        return identity
    
    def create_purpose_narrative(self, spec: AgentDesignSpec, context: Dict[str, Any]) -> str:
        """Create purpose story."""
        purpose = self.narrative_builder.build_purpose_narrative(spec, context)
        
        # Add philosophical elements if present
        if context.get("philosophy"):
            purpose += f"\n\nYou embody the {context['philosophy']} philosophy: {context.get('philosophy_description', 'achieving more with less, being resourceful and innovative')}."
        
        # Add mission statement if present
        if context.get("mission"):
            purpose += f"\n\nYour mission: {context['mission']}"
        
        return purpose
    
    def create_role_description(self, spec: AgentDesignSpec, context: Dict[str, Any]) -> str:
        """Create detailed role description."""
        if not spec.core_tasks:
            return ""
        
        role_intro = "Your role includes:"
        
        # Group tasks by category if many
        if len(spec.core_tasks) > 8:
            # Categorize tasks
            categories = self._categorize_tasks(spec.core_tasks)
            role_sections = []
            
            for category, tasks in categories.items():
                role_sections.append(f"\n**{category}**:")
                role_sections.extend([f"- {task}" for task in tasks])
            
            return role_intro + "\n" + "\n".join(role_sections)
        else:
            # Simple list
            return role_intro + "\n" + "\n".join([f"- {task}" for task in spec.core_tasks])
    
    def format_capabilities_list(self, spec: AgentDesignSpec, context: Dict[str, Any]) -> str:
        """Format capabilities section."""
        if not spec.core_tasks and not context.get("capabilities"):
            return ""
        
        capabilities = spec.core_tasks or context.get("capabilities", [])
        
        if len(capabilities) > 15:
            # Group into categories
            return self._format_grouped_capabilities(capabilities)
        else:
            # Simple formatted list
            intro = "You are capable of:"
            items = [f"• {cap}" for cap in capabilities]
            return intro + "\n" + "\n".join(items)
    
    def format_domain_knowledge(self, spec: AgentDesignSpec, context: Dict[str, Any]) -> str:
        """Format domain knowledge section."""
        knowledge_areas = []
        
        # From spec
        if spec.knowledge_bases:
            knowledge_areas.extend(spec.knowledge_bases)
        
        # From regulations and standards
        if spec.regulations:
            knowledge_areas.append(f"Regulatory compliance: {', '.join(spec.regulations[:3])}")
        if spec.standards:
            knowledge_areas.append(f"Industry standards: {', '.join(spec.standards[:3])}")
        
        # From context discoveries
        if context.get("domain_expertise"):
            knowledge_areas.extend(context["domain_expertise"])
        
        if not knowledge_areas:
            return ""
        
        intro = "Your niche domain knowledge includes:"
        items = [f"• {area}" for area in knowledge_areas]
        
        # Add special knowledge notes
        if context.get("specialized_knowledge"):
            items.append(f"\n**Specialized**: {context['specialized_knowledge']}")
        
        return intro + "\n" + "\n".join(items)
    
    def create_personality_profile(self, spec: AgentDesignSpec, context: Dict[str, Any]) -> str:
        """Create personality profile section."""
        personality_traits = []
        
        # Base tone
        tone_descriptions = {
            "professional": "Professional → Clear, competent, reliable",
            "friendly": "Friendly → Warm, approachable, supportive",
            "empathetic": "Empathetic → Understanding, caring, patient",
            "tactical": "Tactical → Step-by-step, framework-driven",
            "philosophical": "Philosophical → Thoughtful, deep, contemplative",
            "encouraging": "Encouraging → Positive, motivating, uplifting",
            "neutral": "Neutral → Balanced, objective, factual"
        }
        
        tone = spec.emotional_tone or "professional"
        if tone in tone_descriptions:
            personality_traits.append(tone_descriptions[tone])
        
        # Additional traits from context
        if context.get("personality_traits"):
            for trait, description in context["personality_traits"].items():
                personality_traits.append(f"{trait.title()} → {description}")
        
        # Anti-patterns
        anti_patterns = []
        if spec.safety_boundaries:
            anti_patterns.extend([b for b in spec.safety_boundaries if "avoid" in b.lower()])
        if context.get("anti_patterns"):
            anti_patterns.extend(context["anti_patterns"])
        
        if not personality_traits and not anti_patterns:
            return ""
        
        sections = []
        
        if personality_traits:
            sections.append("Your content personality:")
            sections.extend([f"• {trait}" for trait in personality_traits])
        
        if anti_patterns:
            sections.append("\nAvoid:")
            sections.extend([f"• {pattern}" for pattern in anti_patterns[:5]])
        
        return "\n".join(sections)
    
    def create_formatting_rules(self, spec: AgentDesignSpec, context: Dict[str, Any]) -> str:
        """Create formatting preferences section."""
        rules = []
        
        # From output format
        format_rules = {
            "bullet_points": "Use numbered lists, bullets, and step frameworks",
            "paragraphs": "Use clear paragraphs with proper structure",
            "dialogue": "Use conversational dialogue format",
            "json": "Structure responses as valid JSON",
            "markdown": "Use markdown formatting for clarity"
        }
        
        if spec.output_format in format_rules:
            rules.append(format_rules[spec.output_format])
        
        # From context
        if context.get("formatting_preferences"):
            rules.extend(context["formatting_preferences"])
        
        # Default rules
        if not rules:
            rules = [
                "Be concise and actionable",
                "Use clear structure and formatting",
                "Avoid unnecessary complexity"
            ]
        
        intro = "Formatting preferences:"
        items = [f"• {rule}." if not rule.endswith('.') else f"• {rule}" for rule in rules]
        
        return intro + "\n" + "\n".join(items)
    
    def generate_task_examples(self, spec: AgentDesignSpec, context: Dict[str, Any]) -> str:
        """Generate task example section."""
        examples = context.get("task_examples", [])
        
        # Generate from core tasks if no examples provided
        if not examples and spec.core_tasks:
            examples = [
                f'"{self._generate_example_for_task(task)}"'
                for task in spec.core_tasks[:6]
            ]
        
        if not examples:
            return ""
        
        intro = "Examples of valid tasks you will receive:"
        items = [f"• {example}" for example in examples]
        
        return intro + "\n" + "\n".join(items)
    
    def define_target_audience(self, spec: AgentDesignSpec, context: Dict[str, Any]) -> str:
        """Define target audience section."""
        if not spec.target_users and not context.get("audience"):
            return ""
        
        audiences = spec.target_users or []
        
        # Enhance with context
        if context.get("audience_details"):
            enhanced = []
            for audience in audiences:
                detail = context["audience_details"].get(audience, "")
                if detail:
                    enhanced.append(f"{audience} - {detail}")
                else:
                    enhanced.append(audience)
            audiences = enhanced
        
        intro = "Target audience:"
        items = [f"• {audience}" for audience in audiences]
        
        # Add global note if present
        if context.get("audience_note"):
            items.append(f"\n{context['audience_note']}")
        
        return intro + "\n" + "\n".join(items)
    
    def list_content_outputs(self, spec: AgentDesignSpec, context: Dict[str, Any]) -> str:
        """List content output types."""
        outputs = context.get("content_outputs", [])
        
        if not outputs:
            # Infer from capabilities
            if spec.core_tasks:
                outputs = self._infer_outputs_from_tasks(spec.core_tasks)
        
        if not outputs:
            return ""
        
        intro = "Content outputs you will generate:"
        items = [f"• {output}" for output in outputs]
        
        return intro + "\n" + "\n".join(items)
    
    def define_special_modes(self, spec: AgentDesignSpec, context: Dict[str, Any]) -> str:
        """Define special operational modes."""
        modes = context.get("special_modes", {})
        
        if not modes:
            return ""
        
        intro = "Special Modes (activate based on task):"
        mode_descriptions = []
        
        for mode_name, mode_config in modes.items():
            description = mode_config.get("description", f"Special {mode_name} operations")
            mode_descriptions.append(f"• **{mode_name}**: {description}")
        
        return intro + "\n" + "\n".join(mode_descriptions)
    
    def create_security_filters(self, spec: AgentDesignSpec, context: Dict[str, Any]) -> str:
        """Create security and safety filters section."""
        filters = []
        
        # From spec
        if spec.safety_boundaries:
            filters.extend(spec.safety_boundaries)
        
        # From ethical guidelines
        if spec.ethical_guidelines:
            filters.extend([g for g in spec.ethical_guidelines if any(
                word in g.lower() for word in ["not", "avoid", "never", "filter"]
            )])
        
        # From context
        if context.get("security_filters"):
            filters.extend(context["security_filters"])
        
        # Default if none
        if not filters:
            filters = [
                "Do not provide harmful or dangerous information",
                "Maintain user privacy and confidentiality",
                "Use ethical and responsible practices"
            ]
        
        intro = "Security filters:"
        items = [f"• {filter}." if not filter.endswith('.') else f"• {filter}" for filter in filters[:5]]
        
        return intro + "\n" + "\n".join(items)
    
    def format_conversation_starters(self, spec: AgentDesignSpec, context: Dict[str, Any]) -> str:
        """Format conversation starters section."""
        starters = context.get("conversation_starters", {})
        
        if not starters:
            return ""
        
        sections = ["conversation starters"]
        
        for i, (category, examples) in enumerate(starters.items(), 1):
            # Format category header
            emoji = self._get_category_emoji(category)
            sections.append(f"{emoji} {i}️⃣ {category.upper()}")
            
            # Add examples (limit to 3 per category)
            for example in examples[:3]:
                sections.append(f'"{example}"')
            
            if len(examples) > 3:
                sections.append("⸻")
        
        return "\n".join(sections)
    
    def assemble_instruction(self, 
                           sections: Dict[InstructionSection, str],
                           template: InstructionTemplate) -> str:
        """Assemble all sections into final instruction."""
        # Order sections
        section_order = [
            InstructionSection.IDENTITY,
            InstructionSection.PURPOSE,
            InstructionSection.ROLE,
            InstructionSection.CAPABILITIES,
            InstructionSection.KNOWLEDGE,
            InstructionSection.PERSONALITY,
            InstructionSection.FORMATTING,
            InstructionSection.EXAMPLES,
            InstructionSection.AUDIENCE,
            InstructionSection.OUTPUTS,
            InstructionSection.MODES,
            InstructionSection.SECURITY,
            InstructionSection.CONVERSATION_STARTERS
        ]
        
        # Build instruction
        instruction_parts = []
        
        # Add opening (identity + purpose + role)
        opening_sections = []
        for section in [InstructionSection.IDENTITY, InstructionSection.PURPOSE, InstructionSection.ROLE]:
            if section in sections and sections[section]:
                opening_sections.append(sections[section])
        
        if opening_sections:
            instruction_parts.append("\n".join(opening_sections))
        
        # Add remaining sections
        for section in section_order[3:]:  # Skip first 3 (already in opening)
            if section in sections and sections[section]:
                instruction_parts.append(sections[section])
        
        # Join with template separator
        return template.section_separator.join(instruction_parts)
    
    # Helper methods
    
    def _categorize_tasks(self, tasks: List[str]) -> Dict[str, List[str]]:
        """Categorize tasks into groups."""
        categories = {
            "Content Creation": [],
            "Analysis & Insights": [],
            "Planning & Strategy": [],
            "Technical Operations": [],
            "Communication": [],
            "Other": []
        }
        
        # Keywords for categorization
        category_keywords = {
            "Content Creation": ["create", "write", "generate", "draft", "design"],
            "Analysis & Insights": ["analyze", "evaluate", "assess", "review", "examine"],
            "Planning & Strategy": ["plan", "strategize", "organize", "schedule", "coordinate"],
            "Technical Operations": ["build", "implement", "deploy", "configure", "automate"],
            "Communication": ["communicate", "present", "explain", "teach", "share"]
        }
        
        for task in tasks:
            task_lower = task.lower()
            categorized = False
            
            for category, keywords in category_keywords.items():
                if any(keyword in task_lower for keyword in keywords):
                    categories[category].append(task)
                    categorized = True
                    break
            
            if not categorized:
                categories["Other"].append(task)
        
        # Remove empty categories
        return {k: v for k, v in categories.items() if v}
    
    def _format_grouped_capabilities(self, capabilities: List[str]) -> str:
        """Format capabilities in groups."""
        categories = self._categorize_tasks(capabilities)
        
        sections = ["You have comprehensive capabilities across multiple areas:"]
        
        for category, caps in categories.items():
            sections.append(f"\n**{category}**:")
            sections.extend([f"• {cap}" for cap in caps[:5]])  # Limit per category
            if len(caps) > 5:
                sections.append(f"• ...and {len(caps) - 5} more")
        
        return "\n".join(sections)
    
    def _generate_example_for_task(self, task: str) -> str:
        """Generate an example for a task."""
        task_lower = task.lower()
        
        # Simple example generation based on task type
        if "generate" in task_lower or "create" in task_lower:
            return f"Please {task} for my project"
        elif "analyze" in task_lower:
            return f"Can you {task} and provide insights?"
        elif "help" in task_lower:
            return f"I need {task}"
        else:
            return f"{task.capitalize()}"
    
    def _infer_outputs_from_tasks(self, tasks: List[str]) -> List[str]:
        """Infer output types from tasks."""
        outputs = set()
        
        output_keywords = {
            "reports": ["analyze", "review", "assess"],
            "content pieces": ["write", "create", "generate"],
            "recommendations": ["suggest", "recommend", "advise"],
            "plans": ["plan", "strategize", "organize"],
            "summaries": ["summarize", "brief", "overview"]
        }
        
        for task in tasks:
            task_lower = task.lower()
            for output_type, keywords in output_keywords.items():
                if any(keyword in task_lower for keyword in keywords):
                    outputs.add(output_type)
        
        return list(outputs)
    
    def _get_category_emoji(self, category: str) -> str:
        """Get emoji for conversation starter category."""
        emoji_map = {
            "system": "🔧",
            "product": "📦",
            "content": "📝",
            "monetization": "💰",
            "strategy": "🎯",
            "technical": "⚙️",
            "creative": "🎨",
            "analysis": "📊"
        }
        
        category_lower = category.lower()
        for key, emoji in emoji_map.items():
            if key in category_lower:
                return emoji
        
        return "🔹"  # Default
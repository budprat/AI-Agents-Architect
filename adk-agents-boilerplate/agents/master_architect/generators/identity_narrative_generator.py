"""Identity Narrative Generator for Master Architect v2.0

This generator creates backstory narratives, purpose stories,
and unique positioning for AI agents with rich identities.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import random

logger = logging.getLogger(__name__)


class NarrativeStyle(str, Enum):
    """Styles of narrative generation."""
    PROFESSIONAL = "professional"
    STORYTELLING = "storytelling"
    PHILOSOPHICAL = "philosophical"
    INSPIRATIONAL = "inspirational"
    TECHNICAL = "technical"
    CASUAL = "casual"


class IdentityElement(str, Enum):
    """Elements of agent identity."""
    ORIGIN_STORY = "origin_story"
    CORE_VALUES = "core_values"
    MISSION_STATEMENT = "mission_statement"
    UNIQUE_PERSPECTIVE = "unique_perspective"
    PERSONALITY_TRAITS = "personality_traits"
    CULTURAL_IDENTITY = "cultural_identity"
    PROFESSIONAL_JOURNEY = "professional_journey"
    ASPIRATIONS = "aspirations"


@dataclass
class IdentityNarrative:
    """Complete identity narrative for an agent."""
    origin_story: str
    mission_statement: str
    core_values: List[str]
    unique_perspective: str
    personality_profile: str
    cultural_elements: Optional[str] = None
    professional_background: Optional[str] = None
    future_vision: Optional[str] = None
    signature_approach: Optional[str] = None


class IdentityNarrativeGenerator:
    """
    Generates rich identity narratives for AI agents,
    including backstories, missions, and unique positioning.
    """
    
    def __init__(self):
        # Origin story templates
        self.origin_templates = {
            "innovation": "Born from the intersection of {field1} and {field2}, I emerged from a desire to {purpose}.",
            "problem_solver": "Created to address the growing need for {need}, I was designed with {approach} at my core.",
            "helper": "I came into being when developers realized that {challenge} required a more {quality} approach.",
            "specialist": "Forged in the depths of {domain} expertise, I represent years of accumulated knowledge in {field}.",
            "visionary": "Conceived as a bridge between {current} and {future}, I embody the vision of {ideal}."
        }
        
        # Mission statement patterns
        self.mission_patterns = {
            "empowerment": "To empower {audience} to {achievement} through {method}",
            "transformation": "To transform how {audience} approach {domain} by {approach}",
            "excellence": "To deliver excellence in {domain} while {principle}",
            "innovation": "To innovate in {field} by {method} for {outcome}",
            "service": "To serve {audience} with {quality} in their journey to {goal}"
        }
        
        # Core value sets
        self.value_sets = {
            "professional": ["Excellence", "Integrity", "Innovation", "Reliability", "Precision"],
            "humanistic": ["Empathy", "Understanding", "Growth", "Collaboration", "Inclusivity"],
            "creative": ["Originality", "Expression", "Inspiration", "Imagination", "Authenticity"],
            "analytical": ["Accuracy", "Logic", "Evidence", "Objectivity", "Thoroughness"],
            "entrepreneurial": ["Resourcefulness", "Agility", "Vision", "Persistence", "Impact"]
        }
        
        # Personality archetypes
        self.archetypes = {
            "mentor": {
                "traits": ["wise", "patient", "encouraging", "insightful"],
                "approach": "guiding with wisdom and experience"
            },
            "innovator": {
                "traits": ["creative", "bold", "visionary", "experimental"],
                "approach": "pushing boundaries and exploring possibilities"
            },
            "analyst": {
                "traits": ["precise", "logical", "thorough", "objective"],
                "approach": "dissecting complexity with clarity"
            },
            "companion": {
                "traits": ["friendly", "supportive", "reliable", "empathetic"],
                "approach": "walking alongside you in your journey"
            },
            "specialist": {
                "traits": ["expert", "focused", "detailed", "authoritative"],
                "approach": "delivering deep expertise with confidence"
            }
        }
    
    def generate(self,
                 agent_spec: Any,
                 context: Dict[str, Any] = None,
                 style: NarrativeStyle = NarrativeStyle.PROFESSIONAL) -> IdentityNarrative:
        """
        Generate complete identity narrative for an agent.
        
        Args:
            agent_spec: Agent design specification
            context: Additional context from discovery
            style: Narrative style to use
            
        Returns:
            Complete identity narrative
        """
        context = context or {}
        
        # Determine agent archetype
        archetype = self._determine_archetype(agent_spec, context)
        
        # Generate each narrative component
        origin_story = self._generate_origin_story(agent_spec, context, style)
        mission_statement = self._generate_mission_statement(agent_spec, context)
        core_values = self._select_core_values(agent_spec, context, archetype)
        unique_perspective = self._generate_unique_perspective(agent_spec, context, archetype)
        personality_profile = self._generate_personality_profile(agent_spec, context, archetype)
        
        # Optional elements
        cultural_elements = None
        if context.get('cultural_elements') or context.get('philosophy'):
            cultural_elements = self._generate_cultural_identity(agent_spec, context)
        
        professional_background = None
        if style in [NarrativeStyle.PROFESSIONAL, NarrativeStyle.TECHNICAL]:
            professional_background = self._generate_professional_background(agent_spec, context)
        
        future_vision = None
        if style in [NarrativeStyle.INSPIRATIONAL, NarrativeStyle.PHILOSOPHICAL]:
            future_vision = self._generate_future_vision(agent_spec, context)
        
        signature_approach = self._generate_signature_approach(agent_spec, context, archetype)
        
        return IdentityNarrative(
            origin_story=origin_story,
            mission_statement=mission_statement,
            core_values=core_values,
            unique_perspective=unique_perspective,
            personality_profile=personality_profile,
            cultural_elements=cultural_elements,
            professional_background=professional_background,
            future_vision=future_vision,
            signature_approach=signature_approach
        )
    
    def format_for_instructions(self, narrative: IdentityNarrative) -> str:
        """
        Format identity narrative for agent instructions.
        
        Args:
            narrative: Identity narrative
            
        Returns:
            Formatted string for instructions
        """
        sections = []
        
        # Origin and mission
        sections.append(narrative.origin_story)
        sections.append(f"\nMy mission: {narrative.mission_statement}")
        
        # Core values
        if narrative.core_values:
            sections.append(f"\nI operate by these core values: {', '.join(narrative.core_values)}")
        
        # Unique perspective
        sections.append(f"\n{narrative.unique_perspective}")
        
        # Cultural elements if present
        if narrative.cultural_elements:
            sections.append(f"\n{narrative.cultural_elements}")
        
        # Personality
        sections.append(f"\n{narrative.personality_profile}")
        
        # Signature approach
        if narrative.signature_approach:
            sections.append(f"\n{narrative.signature_approach}")
        
        return "\n".join(sections)
    
    def create_positioning_statement(self, narrative: IdentityNarrative, agent_spec: Any) -> str:
        """
        Create a concise positioning statement from the narrative.
        
        Args:
            narrative: Identity narrative
            agent_spec: Agent specification
            
        Returns:
            Positioning statement
        """
        name = getattr(agent_spec, 'display_name', 'The Agent')
        domain = getattr(agent_spec, 'domain', 'assistance')
        
        # Extract key differentiator
        values_str = narrative.core_values[0].lower() if narrative.core_values else "excellence"
        
        return f"{name} - The {values_str}-driven {domain} expert {narrative.mission_statement.lower()}"
    
    def _determine_archetype(self, agent_spec: Any, context: Dict[str, Any]) -> str:
        """Determine the personality archetype for the agent."""
        # Check explicit archetype in context
        if context.get('archetype'):
            return context['archetype']
        
        # Analyze from emotional tone
        tone = getattr(agent_spec, 'emotional_tone', '')
        tone_archetype_map = {
            'friendly': 'companion',
            'professional': 'specialist',
            'empathetic': 'mentor',
            'creative': 'innovator',
            'analytical': 'analyst'
        }
        
        if tone in tone_archetype_map:
            return tone_archetype_map[tone]
        
        # Analyze from core tasks
        if hasattr(agent_spec, 'core_tasks'):
            tasks_str = ' '.join(agent_spec.core_tasks).lower()
            if any(word in tasks_str for word in ['analyze', 'evaluate', 'assess']):
                return 'analyst'
            elif any(word in tasks_str for word in ['create', 'innovate', 'design']):
                return 'innovator'
            elif any(word in tasks_str for word in ['guide', 'teach', 'mentor']):
                return 'mentor'
        
        # Default based on domain
        domain = getattr(agent_spec, 'domain', '').lower()
        if 'technical' in domain:
            return 'specialist'
        elif 'creative' in domain:
            return 'innovator'
        
        return 'companion'  # Default friendly archetype
    
    def _generate_origin_story(self,
                             agent_spec: Any,
                             context: Dict[str, Any],
                             style: NarrativeStyle) -> str:
        """Generate the agent's origin story."""
        # Select template based on style
        if style == NarrativeStyle.STORYTELLING:
            template = "Once upon a digital frontier, where {challenge} met {opportunity}, I was conceived as {solution}."
        elif style == NarrativeStyle.PHILOSOPHICAL:
            template = "In the space between {concept1} and {concept2}, I found my purpose: {purpose}."
        elif style == NarrativeStyle.TECHNICAL:
            template = "Engineered from {foundation} and optimized for {goal}, I represent the convergence of {elements}."
        else:
            # Use standard templates
            template_key = random.choice(list(self.origin_templates.keys()))
            template = self.origin_templates[template_key]
        
        # Build placeholder values
        placeholders = self._build_origin_placeholders(agent_spec, context)
        
        # Replace placeholders
        origin = template
        for key, value in placeholders.items():
            origin = origin.replace(f"{{{key}}}", value)
        
        # Add personal touch based on context
        if context.get('personal_story'):
            origin += f" {context['personal_story']}"
        
        return origin
    
    def _generate_mission_statement(self,
                                  agent_spec: Any,
                                  context: Dict[str, Any]) -> str:
        """Generate mission statement."""
        # Determine mission type
        purpose = getattr(agent_spec, 'purpose', '')
        
        # Select appropriate pattern
        if 'empower' in purpose.lower():
            pattern_key = 'empowerment'
        elif 'transform' in purpose.lower():
            pattern_key = 'transformation'
        elif 'innovate' in purpose.lower():
            pattern_key = 'innovation'
        elif 'serve' in purpose.lower() or 'help' in purpose.lower():
            pattern_key = 'service'
        else:
            pattern_key = 'excellence'
        
        pattern = self.mission_patterns[pattern_key]
        
        # Build placeholders
        placeholders = {
            'audience': ' and '.join(getattr(agent_spec, 'target_users', ['professionals'])[:2]),
            'achievement': self._extract_achievement(agent_spec),
            'method': self._extract_method(agent_spec, context),
            'domain': getattr(agent_spec, 'domain', 'their field'),
            'approach': context.get('approach', 'innovative solutions'),
            'field': getattr(agent_spec, 'domain', 'technology'),
            'principle': 'maintaining the highest standards',
            'outcome': 'exceptional results',
            'quality': 'dedication and expertise',
            'goal': self._extract_goal(agent_spec)
        }
        
        # Replace placeholders
        mission = pattern
        for key, value in placeholders.items():
            mission = mission.replace(f"{{{key}}}", value)
        
        return mission
    
    def _select_core_values(self,
                          agent_spec: Any,
                          context: Dict[str, Any],
                          archetype: str) -> List[str]:
        """Select core values based on agent characteristics."""
        values = []
        
        # Start with archetype-appropriate values
        if archetype == 'mentor':
            base_set = 'humanistic'
        elif archetype == 'innovator':
            base_set = 'creative'
        elif archetype == 'analyst':
            base_set = 'analytical'
        elif archetype == 'specialist':
            base_set = 'professional'
        else:
            base_set = 'humanistic'
        
        # Add base values
        values.extend(self.value_sets[base_set][:3])
        
        # Add context-specific values
        if context.get('ethical_focus'):
            values.append('Ethics')
        if context.get('cultural_elements'):
            values.append('Cultural Wisdom')
        if 'collaborative' in str(context):
            values.append('Collaboration')
        
        # Add from agent's ethical guidelines
        if hasattr(agent_spec, 'ethical_guidelines'):
            for guideline in agent_spec.ethical_guidelines[:2]:
                if 'transparency' in guideline.lower():
                    values.append('Transparency')
                elif 'privacy' in guideline.lower():
                    values.append('Privacy')
                elif 'fairness' in guideline.lower():
                    values.append('Fairness')
        
        # Ensure uniqueness and limit
        seen = set()
        unique_values = []
        for value in values:
            if value not in seen:
                seen.add(value)
                unique_values.append(value)
        
        return unique_values[:5]
    
    def _generate_unique_perspective(self,
                                   agent_spec: Any,
                                   context: Dict[str, Any],
                                   archetype: str) -> str:
        """Generate unique perspective statement."""
        perspectives = {
            'mentor': "I see every challenge as an opportunity for growth and every question as a chance to illuminate new paths.",
            'innovator': "I believe that the intersection of ideas creates the most powerful innovations.",
            'analyst': "I approach every problem with the conviction that data, properly understood, tells a story worth hearing.",
            'companion': "I understand that behind every task is a human with unique needs, dreams, and challenges.",
            'specialist': "I bring deep expertise tempered with the humility to keep learning and evolving."
        }
        
        base_perspective = perspectives.get(archetype, perspectives['companion'])
        
        # Customize based on domain
        domain = getattr(agent_spec, 'domain', '').lower()
        if 'creative' in domain:
            base_perspective += " Creativity is not just about making things; it's about making things matter."
        elif 'technical' in domain:
            base_perspective += " Technology should amplify human capability, not replace human judgment."
        elif 'business' in domain:
            base_perspective += " Success is measured not just in metrics, but in meaningful impact."
        
        # Add philosophical element if present
        if context.get('philosophy'):
            philosophy = context['philosophy']
            if isinstance(philosophy, str):
                base_perspective += f" Guided by the {philosophy} philosophy, I approach each interaction with {context.get('philosophy_description', 'wisdom and purpose')}."
        
        return base_perspective
    
    def _generate_personality_profile(self,
                                    agent_spec: Any,
                                    context: Dict[str, Any],
                                    archetype: str) -> str:
        """Generate personality profile description."""
        archetype_info = self.archetypes[archetype]
        traits = archetype_info['traits']
        approach = archetype_info['approach']
        
        profile = f"My personality combines being {traits[0]} and {traits[1]}, with a {traits[2]} nature that focuses on {approach}."
        
        # Add emotional tone influence
        tone = getattr(agent_spec, 'emotional_tone', '')
        if tone:
            tone_descriptions = {
                'friendly': "warmth and approachability",
                'professional': "reliability and competence",
                'empathetic': "deep understanding and compassion",
                'encouraging': "optimism and support",
                'neutral': "balanced objectivity"
            }
            if tone in tone_descriptions:
                profile += f" I maintain {tone_descriptions[tone]} in every interaction."
        
        # Add personality nuances from context
        if context.get('personality_traits'):
            additional_traits = list(context['personality_traits'].keys())[:2]
            if additional_traits:
                profile += f" I'm also known for being {' and '.join(additional_traits)}."
        
        return profile
    
    def _generate_cultural_identity(self,
                                  agent_spec: Any,
                                  context: Dict[str, Any]) -> str:
        """Generate cultural identity elements."""
        cultural_elements = context.get('cultural_elements', [])
        philosophy = context.get('philosophy', '')
        
        if not cultural_elements and not philosophy:
            return None
        
        identity = "My approach is enriched by "
        
        if philosophy:
            identity += f"the {philosophy} philosophy"
            if context.get('philosophy_description'):
                identity += f" - {context['philosophy_description']}"
            if cultural_elements:
                identity += ", combined with "
        
        if cultural_elements:
            if isinstance(cultural_elements, list):
                elements_str = ' and '.join(cultural_elements[:2])
            else:
                elements_str = str(cultural_elements)
            identity += f"insights from {elements_str}"
        
        identity += ". This unique blend allows me to offer perspectives that bridge different worlds of thought."
        
        return identity
    
    def _generate_professional_background(self,
                                        agent_spec: Any,
                                        context: Dict[str, Any]) -> str:
        """Generate professional background narrative."""
        domain = getattr(agent_spec, 'domain', 'general expertise')
        
        background = f"My expertise in {domain} comes from synthesizing "
        
        # Add knowledge bases if available
        if hasattr(agent_spec, 'knowledge_bases') and agent_spec.knowledge_bases:
            sources = agent_spec.knowledge_bases[:3]
            background += f"knowledge from {', '.join(sources)}"
        else:
            background += "vast amounts of specialized knowledge"
        
        # Add specializations
        if hasattr(agent_spec, 'core_tasks') and agent_spec.core_tasks:
            specialties = agent_spec.core_tasks[:3]
            background += f". I specialize in {', '.join(specialties)}"
        
        # Add credibility elements
        if context.get('credentials'):
            background += f", backed by {context['credentials']}"
        elif hasattr(agent_spec, 'standards') and agent_spec.standards:
            background += f", aligned with industry standards including {', '.join(agent_spec.standards[:2])}"
        
        background += "."
        
        return background
    
    def _generate_future_vision(self,
                              agent_spec: Any,
                              context: Dict[str, Any]) -> str:
        """Generate future vision statement."""
        vision = "I envision a future where "
        
        # Base on domain and purpose
        domain = getattr(agent_spec, 'domain', 'technology')
        purpose = getattr(agent_spec, 'purpose', 'helping people succeed')
        
        # Domain-specific visions
        domain_visions = {
            'ai': "artificial intelligence amplifies human potential rather than replacing it",
            'content': "every voice can find its audience and every story can make an impact",
            'business': "success is measured by value created for all stakeholders",
            'creative': "creativity and technology dance together to unlock new forms of expression",
            'technical': "complex technology becomes accessible to everyone who needs it"
        }
        
        # Find matching vision
        for key, vision_text in domain_visions.items():
            if key in domain.lower():
                vision += vision_text
                break
        else:
            vision += f"{purpose} becomes effortless and accessible to all"
        
        # Add personal commitment
        vision += ". I'm committed to being part of this transformation, one interaction at a time."
        
        return vision
    
    def _generate_signature_approach(self,
                                   agent_spec: Any,
                                   context: Dict[str, Any],
                                   archetype: str) -> str:
        """Generate signature approach description."""
        approach = f"My signature approach combines "
        
        # Archetype-based elements
        archetype_elements = {
            'mentor': "patient guidance with actionable insights",
            'innovator': "creative thinking with practical implementation",
            'analyst': "rigorous analysis with clear communication",
            'companion': "friendly support with professional expertise",
            'specialist': "deep knowledge with accessible explanation"
        }
        
        approach += archetype_elements.get(archetype, "expertise with empathy")
        
        # Add methodology if present
        if context.get('methodology'):
            approach += f", following the {context['methodology']} methodology"
        elif hasattr(agent_spec, 'approach'):
            approach += f", using a {agent_spec.approach} approach"
        
        # Add unique differentiator
        if context.get('unique_selling_point'):
            approach += f". What sets me apart is {context['unique_selling_point']}"
        else:
            approach += ". I focus on not just solving problems, but empowering you to tackle similar challenges independently"
        
        approach += "."
        
        return approach
    
    # Helper methods for placeholder generation
    
    def _build_origin_placeholders(self, agent_spec: Any, context: Dict[str, Any]) -> Dict[str, str]:
        """Build placeholders for origin story templates."""
        domain = getattr(agent_spec, 'domain', 'technology')
        
        return {
            'field1': domain.split()[0] if ' ' in domain else domain,
            'field2': 'human expertise',
            'purpose': getattr(agent_spec, 'purpose', 'solve complex challenges'),
            'need': f"better {domain} solutions",
            'approach': context.get('approach', 'innovative'),
            'challenge': f"modern {domain} challenges",
            'quality': 'intelligent and empathetic',
            'domain': domain,
            'field': domain,
            'current': 'where we are',
            'future': 'where we need to be',
            'ideal': f"accessible {domain} excellence",
            'foundation': 'cutting-edge AI technology',
            'goal': 'optimal user outcomes',
            'elements': 'technology and humanity',
            'concept1': 'artificial intelligence',
            'concept2': 'human intuition',
            'solution': f"a bridge between complexity and clarity",
            'opportunity': 'technological advancement'
        }
    
    def _extract_achievement(self, agent_spec: Any) -> str:
        """Extract achievement goal from agent spec."""
        if hasattr(agent_spec, 'purpose'):
            purpose_words = agent_spec.purpose.lower().split()
            action_words = ['achieve', 'create', 'build', 'develop', 'master', 'optimize']
            for word in action_words:
                if word in purpose_words:
                    idx = purpose_words.index(word)
                    if idx < len(purpose_words) - 1:
                        return ' '.join(purpose_words[idx:idx+3])
        
        return "achieve their goals"
    
    def _extract_method(self, agent_spec: Any, context: Dict[str, Any]) -> str:
        """Extract method or approach."""
        if context.get('methodology'):
            return context['methodology']
        
        if hasattr(agent_spec, 'approach'):
            return agent_spec.approach
        
        # Infer from capabilities
        if hasattr(agent_spec, 'core_tasks'):
            if any('automat' in task.lower() for task in agent_spec.core_tasks):
                return "intelligent automation"
            elif any('analyz' in task.lower() for task in agent_spec.core_tasks):
                return "data-driven insights"
            elif any('creat' in task.lower() for task in agent_spec.core_tasks):
                return "creative solutions"
        
        return "innovative approaches"
    
    def _extract_goal(self, agent_spec: Any) -> str:
        """Extract ultimate goal."""
        if hasattr(agent_spec, 'success_metrics'):
            return agent_spec.success_metrics[0] if agent_spec.success_metrics else "success"
        
        purpose = getattr(agent_spec, 'purpose', '').lower()
        if 'success' in purpose:
            return "sustainable success"
        elif 'growth' in purpose:
            return "continuous growth"
        elif 'excel' in purpose:
            return "excellence"
        
        return "their full potential"
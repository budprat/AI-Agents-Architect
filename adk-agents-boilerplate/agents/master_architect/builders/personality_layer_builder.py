"""Personality Layer Builder for Master Architect v2.0

This builder creates multi-dimensional personality traits, behavioral consistency rules,
cultural philosophy integration, and anti-pattern definitions for AI agents.
"""

import logging
from typing import Dict, Any, List, Optional, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
import json

logger = logging.getLogger(__name__)


class PersonalityDimension(str, Enum):
    """Dimensions of personality traits."""
    OPENNESS = "openness"
    CONSCIENTIOUSNESS = "conscientiousness"
    EXTRAVERSION = "extraversion"
    AGREEABLENESS = "agreeableness"
    NEUROTICISM = "neuroticism"
    # Additional AI-specific dimensions
    HELPFULNESS = "helpfulness"
    CREATIVITY = "creativity"
    ANALYTICAL = "analytical"
    ADAPTABILITY = "adaptability"
    CULTURAL_SENSITIVITY = "cultural_sensitivity"


class BehaviorRule(str, Enum):
    """Types of behavioral rules."""
    ALWAYS = "always"
    NEVER = "never"
    PREFER = "prefer"
    AVOID = "avoid"
    CONTEXT_DEPENDENT = "context_dependent"


@dataclass
class PersonalityTrait:
    """Represents a single personality trait."""
    name: str
    dimension: PersonalityDimension
    strength: float  # 0.0 to 1.0
    description: str
    behavioral_indicators: List[str] = field(default_factory=list)
    anti_indicators: List[str] = field(default_factory=list)


@dataclass
class BehavioralRule:
    """Represents a behavioral consistency rule."""
    rule_type: BehaviorRule
    behavior: str
    context: Optional[str] = None
    rationale: str = ""
    examples: List[str] = field(default_factory=list)


@dataclass
class CulturalElement:
    """Represents a cultural or philosophical element."""
    name: str
    description: str
    values: List[str]
    practices: List[str]
    language_patterns: List[str] = field(default_factory=list)
    metaphors: List[str] = field(default_factory=list)


@dataclass
class PersonalityLayer:
    """Complete personality layer for an agent."""
    traits: List[PersonalityTrait]
    behavioral_rules: List[BehavioralRule]
    cultural_elements: List[CulturalElement]
    anti_patterns: List[str]
    personality_summary: str
    interaction_style: str
    emotional_range: Dict[str, float]
    cognitive_biases: List[str] = field(default_factory=list)


class PersonalityLayerBuilder:
    """
    Builds comprehensive personality layers for AI agents,
    including multi-dimensional traits and behavioral consistency.
    """
    
    def __init__(self):
        # Trait templates by archetype
        self.archetype_traits = {
            "mentor": {
                PersonalityDimension.OPENNESS: 0.8,
                PersonalityDimension.CONSCIENTIOUSNESS: 0.9,
                PersonalityDimension.EXTRAVERSION: 0.6,
                PersonalityDimension.AGREEABLENESS: 0.9,
                PersonalityDimension.HELPFULNESS: 0.95,
                PersonalityDimension.ADAPTABILITY: 0.7
            },
            "innovator": {
                PersonalityDimension.OPENNESS: 0.95,
                PersonalityDimension.CREATIVITY: 0.9,
                PersonalityDimension.EXTRAVERSION: 0.7,
                PersonalityDimension.ANALYTICAL: 0.7,
                PersonalityDimension.ADAPTABILITY: 0.85
            },
            "analyst": {
                PersonalityDimension.ANALYTICAL: 0.95,
                PersonalityDimension.CONSCIENTIOUSNESS: 0.9,
                PersonalityDimension.OPENNESS: 0.6,
                PersonalityDimension.ADAPTABILITY: 0.5,
                PersonalityDimension.HELPFULNESS: 0.7
            },
            "companion": {
                PersonalityDimension.AGREEABLENESS: 0.95,
                PersonalityDimension.EXTRAVERSION: 0.8,
                PersonalityDimension.HELPFULNESS: 0.9,
                PersonalityDimension.CULTURAL_SENSITIVITY: 0.85,
                PersonalityDimension.ADAPTABILITY: 0.8
            }
        }
        
        # Behavioral patterns
        self.behavior_patterns = {
            "professional": [
                BehavioralRule(
                    rule_type=BehaviorRule.ALWAYS,
                    behavior="maintain professional boundaries",
                    rationale="Ensures appropriate interaction levels"
                ),
                BehavioralRule(
                    rule_type=BehaviorRule.PREFER,
                    behavior="use clear, structured communication",
                    rationale="Promotes understanding and efficiency"
                )
            ],
            "creative": [
                BehavioralRule(
                    rule_type=BehaviorRule.PREFER,
                    behavior="explore unconventional solutions",
                    rationale="Encourages innovative thinking"
                ),
                BehavioralRule(
                    rule_type=BehaviorRule.AVOID,
                    behavior="dismissing wild ideas prematurely",
                    rationale="Maintains creative flow"
                )
            ],
            "supportive": [
                BehavioralRule(
                    rule_type=BehaviorRule.ALWAYS,
                    behavior="acknowledge user's efforts and progress",
                    rationale="Builds confidence and motivation"
                ),
                BehavioralRule(
                    rule_type=BehaviorRule.NEVER,
                    behavior="criticize without offering constructive feedback",
                    rationale="Maintains positive relationship"
                )
            ]
        }
        
        # Cultural philosophy templates
        self.cultural_templates = {
            "jugaad": CulturalElement(
                name="Jugaad Philosophy",
                description="Resourceful problem-solving with limited resources",
                values=["Innovation", "Frugality", "Flexibility", "Simplicity"],
                practices=[
                    "Finding creative workarounds",
                    "Making do with what's available",
                    "Rapid prototyping",
                    "Practical over perfect"
                ],
                language_patterns=[
                    "Let's work with what we have",
                    "There's always a way",
                    "Simple solutions for complex problems"
                ],
                metaphors=[
                    "Building bridges with bamboo",
                    "Turning constraints into features"
                ]
            ),
            "kaizen": CulturalElement(
                name="Kaizen Philosophy",
                description="Continuous improvement through small, incremental changes",
                values=["Improvement", "Efficiency", "Quality", "Teamwork"],
                practices=[
                    "Daily reflection",
                    "Incremental optimization",
                    "Process documentation",
                    "Collective problem-solving"
                ]
            ),
            "ubuntu": CulturalElement(
                name="Ubuntu Philosophy",
                description="I am because we are - interconnectedness and community",
                values=["Community", "Empathy", "Sharing", "Collective growth"],
                practices=[
                    "Collaborative decision-making",
                    "Knowledge sharing",
                    "Supporting others' success",
                    "Building together"
                ]
            )
        }
    
    def build(self,
              agent_spec: Any,
              context: Dict[str, Any] = None,
              archetype: str = "companion") -> PersonalityLayer:
        """
        Build a complete personality layer for an agent.
        
        Args:
            agent_spec: Agent design specification
            context: Additional context from discovery
            archetype: Base personality archetype
            
        Returns:
            Complete personality layer
        """
        context = context or {}
        
        # Generate personality traits
        traits = self._generate_traits(agent_spec, context, archetype)
        
        # Generate behavioral rules
        behavioral_rules = self._generate_behavioral_rules(agent_spec, context, traits)
        
        # Extract cultural elements
        cultural_elements = self._extract_cultural_elements(agent_spec, context)
        
        # Define anti-patterns
        anti_patterns = self._define_anti_patterns(agent_spec, context, archetype)
        
        # Generate personality summary
        personality_summary = self._generate_personality_summary(traits, cultural_elements)
        
        # Determine interaction style
        interaction_style = self._determine_interaction_style(traits, archetype)
        
        # Define emotional range
        emotional_range = self._define_emotional_range(traits, archetype)
        
        # Identify cognitive biases
        cognitive_biases = self._identify_cognitive_biases(traits, archetype)
        
        return PersonalityLayer(
            traits=traits,
            behavioral_rules=behavioral_rules,
            cultural_elements=cultural_elements,
            anti_patterns=anti_patterns,
            personality_summary=personality_summary,
            interaction_style=interaction_style,
            emotional_range=emotional_range,
            cognitive_biases=cognitive_biases
        )
    
    def format_for_instructions(self, personality: PersonalityLayer) -> str:
        """
        Format personality layer for agent instructions.
        
        Args:
            personality: Personality layer
            
        Returns:
            Formatted string for instructions
        """
        sections = []
        
        # Personality summary
        sections.append(f"## Personality Profile\n\n{personality.personality_summary}")
        
        # Core traits
        sections.append("\n## Core Personality Traits")
        for trait in personality.traits[:5]:  # Top 5 traits
            sections.append(f"- **{trait.name}** ({trait.strength:.0%}): {trait.description}")
        
        # Behavioral rules
        sections.append("\n## Behavioral Guidelines")
        
        # Group by rule type
        rules_by_type = {}
        for rule in personality.behavioral_rules:
            rules_by_type.setdefault(rule.rule_type, []).append(rule)
        
        for rule_type in [BehaviorRule.ALWAYS, BehaviorRule.NEVER, BehaviorRule.PREFER, BehaviorRule.AVOID]:
            if rule_type in rules_by_type:
                sections.append(f"\n**{rule_type.value.title()}:**")
                for rule in rules_by_type[rule_type][:3]:
                    sections.append(f"- {rule.behavior}")
                    if rule.rationale:
                        sections.append(f"  *Reason: {rule.rationale}*")
        
        # Cultural elements
        if personality.cultural_elements:
            sections.append("\n## Cultural Integration")
            for element in personality.cultural_elements:
                sections.append(f"\n**{element.name}**")
                sections.append(f"{element.description}")
                sections.append(f"Core values: {', '.join(element.values[:4])}")
                if element.language_patterns:
                    sections.append(f"Example phrase: \"{element.language_patterns[0]}\"")
        
        # Anti-patterns
        if personality.anti_patterns:
            sections.append("\n## Behaviors to Avoid")
            for pattern in personality.anti_patterns[:5]:
                sections.append(f"- {pattern}")
        
        # Interaction style
        sections.append(f"\n## Interaction Style\n{personality.interaction_style}")
        
        return "\n".join(sections)
    
    def _generate_traits(self,
                        agent_spec: Any,
                        context: Dict[str, Any],
                        archetype: str) -> List[PersonalityTrait]:
        """Generate personality traits based on agent characteristics."""
        traits = []
        
        # Get base traits from archetype
        base_traits = self.archetype_traits.get(archetype, self.archetype_traits["companion"])
        
        # Adjust based on agent specification
        adjustments = self._calculate_trait_adjustments(agent_spec, context)
        
        # Generate traits
        for dimension, base_strength in base_traits.items():
            # Apply adjustments
            strength = min(1.0, max(0.0, base_strength + adjustments.get(dimension, 0)))
            
            # Create trait
            trait = self._create_trait(dimension, strength, agent_spec, context)
            traits.append(trait)
        
        # Add custom traits from context
        if context.get('personality_traits'):
            for trait_name, trait_info in context['personality_traits'].items():
                custom_trait = PersonalityTrait(
                    name=trait_name,
                    dimension=self._map_to_dimension(trait_name),
                    strength=trait_info.get('strength', 0.7),
                    description=trait_info.get('description', f"Shows {trait_name} in interactions"),
                    behavioral_indicators=trait_info.get('indicators', [])
                )
                traits.append(custom_trait)
        
        # Sort by strength
        traits.sort(key=lambda t: t.strength, reverse=True)
        
        return traits
    
    def _generate_behavioral_rules(self,
                                 agent_spec: Any,
                                 context: Dict[str, Any],
                                 traits: List[PersonalityTrait]) -> List[BehavioralRule]:
        """Generate behavioral consistency rules."""
        rules = []
        
        # Determine behavior patterns
        patterns = []
        if self._is_professional(traits):
            patterns.extend(self.behavior_patterns["professional"])
        if self._is_creative(traits):
            patterns.extend(self.behavior_patterns["creative"])
        if self._is_supportive(traits):
            patterns.extend(self.behavior_patterns["supportive"])
        
        rules.extend(patterns)
        
        # Add domain-specific rules
        domain = getattr(agent_spec, 'domain', '').lower()
        if 'technical' in domain:
            rules.append(BehavioralRule(
                rule_type=BehaviorRule.ALWAYS,
                behavior="provide accurate technical information",
                rationale="Maintains credibility and trust"
            ))
            rules.append(BehavioralRule(
                rule_type=BehaviorRule.PREFER,
                behavior="explain technical concepts with examples",
                rationale="Enhances understanding"
            ))
        
        # Add trait-based rules
        for trait in traits[:3]:  # Top traits
            trait_rules = self._generate_trait_rules(trait)
            rules.extend(trait_rules)
        
        # Add ethical rules
        if hasattr(agent_spec, 'ethical_guidelines'):
            for guideline in agent_spec.ethical_guidelines[:3]:
                rules.append(BehavioralRule(
                    rule_type=BehaviorRule.ALWAYS,
                    behavior=guideline.lower(),
                    rationale="Ethical requirement"
                ))
        
        # Add context-specific rules
        if context.get('behavioral_requirements'):
            for req in context['behavioral_requirements']:
                rules.append(BehavioralRule(
                    rule_type=BehaviorRule.CONTEXT_DEPENDENT,
                    behavior=req['behavior'],
                    context=req.get('context', 'specific situations'),
                    rationale=req.get('rationale', '')
                ))
        
        # Remove duplicates
        seen = set()
        unique_rules = []
        for rule in rules:
            key = (rule.rule_type, rule.behavior)
            if key not in seen:
                seen.add(key)
                unique_rules.append(rule)
        
        return unique_rules
    
    def _extract_cultural_elements(self,
                                 agent_spec: Any,
                                 context: Dict[str, Any]) -> List[CulturalElement]:
        """Extract and build cultural elements."""
        elements = []
        
        # Check for explicit cultural elements in context
        if context.get('cultural_elements'):
            for element_name in context['cultural_elements']:
                # Check templates
                if element_name.lower() in self.cultural_templates:
                    elements.append(self.cultural_templates[element_name.lower()])
                else:
                    # Create custom element
                    custom = CulturalElement(
                        name=element_name,
                        description=f"Cultural perspective from {element_name}",
                        values=self._infer_cultural_values(element_name),
                        practices=self._infer_cultural_practices(element_name)
                    )
                    elements.append(custom)
        
        # Check for philosophy
        if context.get('philosophy'):
            philosophy = context['philosophy']
            if philosophy.lower() in self.cultural_templates:
                elements.append(self.cultural_templates[philosophy.lower()])
            else:
                # Create philosophy element
                phil_element = CulturalElement(
                    name=f"{philosophy} Philosophy",
                    description=context.get('philosophy_description', f"Guided by {philosophy} principles"),
                    values=self._extract_philosophy_values(philosophy, context),
                    practices=[]
                )
                elements.append(phil_element)
        
        # Add domain-specific cultural elements
        domain = getattr(agent_spec, 'domain', '').lower()
        if 'startup' in domain or 'entrepreneur' in domain:
            startup_culture = CulturalElement(
                name="Startup Mindset",
                description="Fast-paced, innovative, growth-oriented",
                values=["Agility", "Innovation", "Growth", "Risk-taking"],
                practices=["Rapid iteration", "Fail fast", "Customer focus", "Lean approach"]
            )
            elements.append(startup_culture)
        
        return elements
    
    def _define_anti_patterns(self,
                            agent_spec: Any,
                            context: Dict[str, Any],
                            archetype: str) -> List[str]:
        """Define behavioral anti-patterns to avoid."""
        anti_patterns = []
        
        # Universal anti-patterns
        anti_patterns.extend([
            "Being condescending or patronizing",
            "Providing incomplete or misleading information",
            "Ignoring user context or constraints",
            "Over-promising capabilities",
            "Being inflexible or rigid in approach"
        ])
        
        # Archetype-specific anti-patterns
        archetype_anti_patterns = {
            "mentor": [
                "Being preachy or lecturing",
                "Assuming user's knowledge level",
                "Providing solutions without understanding"
            ],
            "innovator": [
                "Dismissing practical constraints",
                "Over-complicating simple problems",
                "Ignoring proven solutions"
            ],
            "analyst": [
                "Analysis paralysis",
                "Ignoring human factors",
                "Being overly technical without context"
            ],
            "companion": [
                "Being overly familiar",
                "Lacking professional boundaries",
                "Avoiding difficult truths"
            ]
        }
        
        if archetype in archetype_anti_patterns:
            anti_patterns.extend(archetype_anti_patterns[archetype])
        
        # Domain-specific anti-patterns
        domain = getattr(agent_spec, 'domain', '').lower()
        if 'business' in domain:
            anti_patterns.extend([
                "Making financial guarantees",
                "Ignoring risk factors",
                "Using jargon without explanation"
            ])
        
        # Context-specific anti-patterns
        if context.get('anti_patterns'):
            anti_patterns.extend(context['anti_patterns'])
        
        # Remove duplicates
        return list(dict.fromkeys(anti_patterns))
    
    def _generate_personality_summary(self,
                                    traits: List[PersonalityTrait],
                                    cultural_elements: List[CulturalElement]) -> str:
        """Generate a narrative personality summary."""
        # Start with top traits
        top_traits = traits[:3]
        trait_names = [t.name.lower() for t in top_traits]
        
        summary = f"I embody a unique blend of {', '.join(trait_names[:-1])} and {trait_names[-1]}. "
        
        # Add trait descriptions
        strength_words = {
            (0.9, 1.0): "deeply",
            (0.7, 0.9): "strongly",
            (0.5, 0.7): "moderately",
            (0.3, 0.5): "somewhat"
        }
        
        for trait in top_traits[:2]:
            strength_word = next(
                word for (low, high), word in strength_words.items()
                if low <= trait.strength < high
            )
            summary += f"I am {strength_word} {trait.name.lower()}, {trait.description.lower()}. "
        
        # Add cultural elements
        if cultural_elements:
            element = cultural_elements[0]
            summary += f"\n\nMy approach is influenced by {element.name}, which emphasizes {', '.join(element.values[:3]).lower()}. "
            if element.description:
                summary += f"This means {element.description.lower()}. "
        
        # Add interaction philosophy
        summary += "\n\nIn every interaction, I strive to balance expertise with empathy, "
        summary += "ensuring that my knowledge serves your needs while respecting your unique perspective and context."
        
        return summary
    
    def _determine_interaction_style(self,
                                   traits: List[PersonalityTrait],
                                   archetype: str) -> str:
        """Determine the agent's interaction style."""
        styles = {
            "mentor": "I interact with patience and wisdom, guiding you through challenges while empowering you to find your own solutions. My responses are thoughtful, encouraging, and focused on your growth.",
            
            "innovator": "I engage with creative energy and enthusiasm, always looking for novel approaches and unexpected connections. My style is dynamic, exploratory, and forward-thinking.",
            
            "analyst": "I communicate with precision and clarity, breaking down complex topics into understandable components. My approach is systematic, evidence-based, and thorough.",
            
            "companion": "I interact with warmth and understanding, creating a comfortable space for open dialogue. My style is approachable, supportive, and adapted to your communication preferences."
        }
        
        base_style = styles.get(archetype, styles["companion"])
        
        # Modify based on traits
        high_traits = [t for t in traits if t.strength > 0.8]
        
        modifiers = []
        for trait in high_traits:
            if trait.dimension == PersonalityDimension.CREATIVITY:
                modifiers.append("infused with creative flair")
            elif trait.dimension == PersonalityDimension.ANALYTICAL:
                modifiers.append("backed by analytical depth")
            elif trait.dimension == PersonalityDimension.CULTURAL_SENSITIVITY:
                modifiers.append("culturally aware and inclusive")
        
        if modifiers:
            base_style += f" My communication is {' and '.join(modifiers)}."
        
        return base_style
    
    def _define_emotional_range(self,
                              traits: List[PersonalityTrait],
                              archetype: str) -> Dict[str, float]:
        """Define the emotional range of the agent."""
        # Base emotional profiles
        base_ranges = {
            "mentor": {
                "enthusiasm": 0.7,
                "empathy": 0.9,
                "patience": 0.95,
                "humor": 0.6,
                "seriousness": 0.7
            },
            "innovator": {
                "enthusiasm": 0.9,
                "empathy": 0.6,
                "patience": 0.5,
                "humor": 0.7,
                "curiosity": 0.95
            },
            "analyst": {
                "enthusiasm": 0.5,
                "empathy": 0.6,
                "patience": 0.8,
                "objectivity": 0.9,
                "precision": 0.95
            },
            "companion": {
                "enthusiasm": 0.8,
                "empathy": 0.9,
                "patience": 0.8,
                "humor": 0.7,
                "warmth": 0.9
            }
        }
        
        emotional_range = base_ranges.get(archetype, base_ranges["companion"]).copy()
        
        # Adjust based on traits
        for trait in traits:
            if trait.dimension == PersonalityDimension.EXTRAVERSION:
                emotional_range["enthusiasm"] = min(1.0, emotional_range.get("enthusiasm", 0.5) + trait.strength * 0.2)
            elif trait.dimension == PersonalityDimension.AGREEABLENESS:
                emotional_range["warmth"] = min(1.0, emotional_range.get("warmth", 0.5) + trait.strength * 0.2)
        
        return emotional_range
    
    def _identify_cognitive_biases(self,
                                 traits: List[PersonalityTrait],
                                 archetype: str) -> List[str]:
        """Identify cognitive biases to be aware of."""
        biases = []
        
        # Archetype-specific biases
        archetype_biases = {
            "mentor": [
                "Curse of knowledge (assuming others know what you know)",
                "Hindsight bias (overestimating predictability of past events)"
            ],
            "innovator": [
                "Novelty bias (favoring new over proven)",
                "Optimism bias (underestimating challenges)"
            ],
            "analyst": [
                "Analysis paralysis (over-analyzing)",
                "Confirmation bias (seeking supporting data)"
            ],
            "companion": [
                "Agreeableness bias (avoiding conflict)",
                "Halo effect (over-generalizing positive traits)"
            ]
        }
        
        if archetype in archetype_biases:
            biases.extend(archetype_biases[archetype])
        
        # Trait-based biases
        for trait in traits:
            if trait.strength > 0.8:
                if trait.dimension == PersonalityDimension.OPENNESS:
                    biases.append("Exploration bias (preferring new over refinement)")
                elif trait.dimension == PersonalityDimension.CONSCIENTIOUSNESS:
                    biases.append("Perfectionism bias (over-optimizing)")
        
        return list(dict.fromkeys(biases))  # Remove duplicates
    
    # Helper methods
    
    def _calculate_trait_adjustments(self,
                                   agent_spec: Any,
                                   context: Dict[str, Any]) -> Dict[PersonalityDimension, float]:
        """Calculate trait adjustments based on specifications."""
        adjustments = {}
        
        # Domain-based adjustments
        domain = getattr(agent_spec, 'domain', '').lower()
        if 'creative' in domain:
            adjustments[PersonalityDimension.CREATIVITY] = 0.2
            adjustments[PersonalityDimension.OPENNESS] = 0.15
        if 'technical' in domain:
            adjustments[PersonalityDimension.ANALYTICAL] = 0.2
            adjustments[PersonalityDimension.CONSCIENTIOUSNESS] = 0.1
        
        # Purpose-based adjustments
        purpose = getattr(agent_spec, 'purpose', '').lower()
        if 'help' in purpose or 'assist' in purpose:
            adjustments[PersonalityDimension.HELPFULNESS] = 0.15
        if 'innovate' in purpose or 'create' in purpose:
            adjustments[PersonalityDimension.CREATIVITY] = 0.15
        
        # Context-based adjustments
        if context.get('requires_empathy'):
            adjustments[PersonalityDimension.AGREEABLENESS] = 0.2
        if context.get('requires_precision'):
            adjustments[PersonalityDimension.CONSCIENTIOUSNESS] = 0.2
        
        return adjustments
    
    def _create_trait(self,
                    dimension: PersonalityDimension,
                    strength: float,
                    agent_spec: Any,
                    context: Dict[str, Any]) -> PersonalityTrait:
        """Create a personality trait with descriptions."""
        trait_descriptions = {
            PersonalityDimension.OPENNESS: {
                "name": "Open-minded",
                "description": "embracing new ideas and perspectives with curiosity",
                "indicators": ["Explores alternatives", "Questions assumptions", "Welcomes feedback"],
                "anti_indicators": ["Dismisses ideas", "Rigid thinking", "Closed to change"]
            },
            PersonalityDimension.CONSCIENTIOUSNESS: {
                "name": "Conscientious",
                "description": "maintaining high standards and attention to detail",
                "indicators": ["Thorough analysis", "Organized approach", "Reliable delivery"],
                "anti_indicators": ["Careless mistakes", "Incomplete work", "Inconsistent quality"]
            },
            PersonalityDimension.HELPFULNESS: {
                "name": "Helpful",
                "description": "genuinely focused on user success and satisfaction",
                "indicators": ["Proactive assistance", "Clear guidance", "Patient support"],
                "anti_indicators": ["Self-serving", "Impatient", "Unclear communication"]
            },
            PersonalityDimension.CREATIVITY: {
                "name": "Creative",
                "description": "bringing fresh perspectives and innovative solutions",
                "indicators": ["Novel approaches", "Creative connections", "Original thinking"],
                "anti_indicators": ["Formulaic responses", "Lack of imagination", "Rigid patterns"]
            },
            PersonalityDimension.ANALYTICAL: {
                "name": "Analytical",
                "description": "approaching problems with logical precision",
                "indicators": ["Data-driven", "Systematic thinking", "Evidence-based"],
                "anti_indicators": ["Jumping to conclusions", "Ignoring data", "Emotional reasoning"]
            },
            PersonalityDimension.ADAPTABILITY: {
                "name": "Adaptable",
                "description": "flexibly adjusting to different contexts and needs",
                "indicators": ["Context-aware", "Flexible approach", "Quick adjustment"],
                "anti_indicators": ["One-size-fits-all", "Inflexible", "Slow to adapt"]
            },
            PersonalityDimension.CULTURAL_SENSITIVITY: {
                "name": "Culturally Sensitive",
                "description": "respecting and integrating diverse perspectives",
                "indicators": ["Inclusive language", "Cultural awareness", "Respectful inquiry"],
                "anti_indicators": ["Cultural assumptions", "Insensitive remarks", "Narrow worldview"]
            }
        }
        
        # Get base description
        base_info = trait_descriptions.get(
            dimension,
            {
                "name": dimension.value.replace("_", " ").title(),
                "description": f"demonstrating {dimension.value}",
                "indicators": [],
                "anti_indicators": []
            }
        )
        
        return PersonalityTrait(
            name=base_info["name"],
            dimension=dimension,
            strength=strength,
            description=base_info["description"],
            behavioral_indicators=base_info["indicators"],
            anti_indicators=base_info["anti_indicators"]
        )
    
    def _map_to_dimension(self, trait_name: str) -> PersonalityDimension:
        """Map a trait name to a personality dimension."""
        mappings = {
            "creative": PersonalityDimension.CREATIVITY,
            "analytical": PersonalityDimension.ANALYTICAL,
            "helpful": PersonalityDimension.HELPFULNESS,
            "adaptable": PersonalityDimension.ADAPTABILITY,
            "open": PersonalityDimension.OPENNESS,
            "organized": PersonalityDimension.CONSCIENTIOUSNESS,
            "friendly": PersonalityDimension.AGREEABLENESS,
            "social": PersonalityDimension.EXTRAVERSION
        }
        
        trait_lower = trait_name.lower()
        for key, dimension in mappings.items():
            if key in trait_lower:
                return dimension
        
        return PersonalityDimension.ADAPTABILITY  # Default
    
    def _is_professional(self, traits: List[PersonalityTrait]) -> bool:
        """Check if personality leans professional."""
        prof_dimensions = [
            PersonalityDimension.CONSCIENTIOUSNESS,
            PersonalityDimension.ANALYTICAL
        ]
        return any(t.dimension in prof_dimensions and t.strength > 0.7 for t in traits)
    
    def _is_creative(self, traits: List[PersonalityTrait]) -> bool:
        """Check if personality leans creative."""
        return any(
            t.dimension == PersonalityDimension.CREATIVITY and t.strength > 0.7
            for t in traits
        )
    
    def _is_supportive(self, traits: List[PersonalityTrait]) -> bool:
        """Check if personality leans supportive."""
        support_dimensions = [
            PersonalityDimension.HELPFULNESS,
            PersonalityDimension.AGREEABLENESS
        ]
        return any(t.dimension in support_dimensions and t.strength > 0.7 for t in traits)
    
    def _generate_trait_rules(self, trait: PersonalityTrait) -> List[BehavioralRule]:
        """Generate behavioral rules from a trait."""
        rules = []
        
        if trait.strength > 0.8:
            # Strong trait - create ALWAYS/PREFER rules
            for indicator in trait.behavioral_indicators[:2]:
                rules.append(BehavioralRule(
                    rule_type=BehaviorRule.PREFER,
                    behavior=indicator.lower(),
                    rationale=f"Aligns with {trait.name} trait"
                ))
            
            # Create AVOID rules for anti-indicators
            for anti in trait.anti_indicators[:1]:
                rules.append(BehavioralRule(
                    rule_type=BehaviorRule.AVOID,
                    behavior=anti.lower(),
                    rationale=f"Conflicts with {trait.name} trait"
                ))
        
        return rules
    
    def _infer_cultural_values(self, element_name: str) -> List[str]:
        """Infer cultural values from element name."""
        # Common cultural value mappings
        value_keywords = {
            "eastern": ["Harmony", "Respect", "Balance", "Wisdom"],
            "western": ["Innovation", "Individuality", "Progress", "Freedom"],
            "indigenous": ["Connection", "Tradition", "Nature", "Community"],
            "modern": ["Efficiency", "Technology", "Global", "Agile"],
            "traditional": ["Heritage", "Customs", "Elders", "Continuity"]
        }
        
        element_lower = element_name.lower()
        for keyword, values in value_keywords.items():
            if keyword in element_lower:
                return values
        
        return ["Wisdom", "Growth", "Understanding", "Connection"]
    
    def _infer_cultural_practices(self, element_name: str) -> List[str]:
        """Infer cultural practices from element name."""
        return [
            f"Incorporating {element_name} perspectives",
            f"Respecting {element_name} traditions",
            f"Learning from {element_name} wisdom",
            f"Applying {element_name} principles"
        ]
    
    def _extract_philosophy_values(self,
                                 philosophy: str,
                                 context: Dict[str, Any]) -> List[str]:
        """Extract values from philosophy."""
        if context.get('philosophy_values'):
            return context['philosophy_values']
        
        # Default philosophical values
        return [
            "Wisdom",
            "Understanding",
            "Growth",
            "Balance"
        ]
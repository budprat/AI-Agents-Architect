"""Conversation Starter Generator for Master Architect v2.0

This generator creates category-based conversation starters with emojis,
supporting advanced prompt examples and meta-instruction patterns.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import random

logger = logging.getLogger(__name__)


class StarterCategory(str, Enum):
    """Categories for conversation starters."""
    SYSTEM_TUNING = "system_tuning"
    PRODUCT_ENGINEERING = "product_engineering"
    CONTENT_CREATION = "content_creation"
    MONETIZATION = "monetization"
    ANALYTICS = "analytics"
    AUTOMATION = "automation"
    STRATEGY = "strategy"
    LEARNING = "learning"
    TROUBLESHOOTING = "troubleshooting"
    CREATIVE = "creative"
    TECHNICAL = "technical"
    BUSINESS = "business"


@dataclass
class ConversationStarter:
    """Represents a conversation starter."""
    category: str
    emoji: str
    text: str
    complexity: str  # basic, intermediate, advanced
    follow_ups: List[str] = None
    context_required: bool = False
    
    def __post_init__(self):
        if self.follow_ups is None:
            self.follow_ups = []


class ConversationStarterGenerator:
    """
    Generates rich, category-based conversation starters for AI agents,
    supporting various domains and complexity levels.
    """
    
    def __init__(self):
        # Category emoji mappings
        self.category_emojis = {
            StarterCategory.SYSTEM_TUNING: "🔧",
            StarterCategory.PRODUCT_ENGINEERING: "📦",
            StarterCategory.CONTENT_CREATION: "📝",
            StarterCategory.MONETIZATION: "💰",
            StarterCategory.ANALYTICS: "📊",
            StarterCategory.AUTOMATION: "⚙️",
            StarterCategory.STRATEGY: "🎯",
            StarterCategory.LEARNING: "🎓",
            StarterCategory.TROUBLESHOOTING: "🔍",
            StarterCategory.CREATIVE: "🎨",
            StarterCategory.TECHNICAL: "💻",
            StarterCategory.BUSINESS: "📈"
        }
        
        # Domain-specific starter templates
        self.domain_templates = {
            "solopreneur": {
                "categories": [
                    StarterCategory.SYSTEM_TUNING,
                    StarterCategory.PRODUCT_ENGINEERING,
                    StarterCategory.CONTENT_CREATION,
                    StarterCategory.MONETIZATION
                ],
                "focus": "individual productivity and growth"
            },
            "enterprise": {
                "categories": [
                    StarterCategory.ANALYTICS,
                    StarterCategory.AUTOMATION,
                    StarterCategory.STRATEGY,
                    StarterCategory.TROUBLESHOOTING
                ],
                "focus": "team collaboration and scale"
            },
            "creative": {
                "categories": [
                    StarterCategory.CONTENT_CREATION,
                    StarterCategory.CREATIVE,
                    StarterCategory.LEARNING,
                    StarterCategory.STRATEGY
                ],
                "focus": "creative expression and innovation"
            },
            "technical": {
                "categories": [
                    StarterCategory.TECHNICAL,
                    StarterCategory.AUTOMATION,
                    StarterCategory.TROUBLESHOOTING,
                    StarterCategory.SYSTEM_TUNING
                ],
                "focus": "technical excellence and optimization"
            }
        }
    
    def generate(self, 
                 agent_spec: Any,
                 context: Dict[str, Any] = None,
                 min_starters: int = 40,
                 max_per_category: int = 8) -> Dict[str, List[ConversationStarter]]:
        """
        Generate conversation starters based on agent specification.
        
        Args:
            agent_spec: Agent design specification
            context: Additional context from discovery
            min_starters: Minimum number of starters to generate
            max_per_category: Maximum starters per category
            
        Returns:
            Dictionary of conversation starters by category
        """
        context = context or {}
        
        # Determine relevant categories
        categories = self._determine_categories(agent_spec, context)
        
        # Generate starters for each category
        starters = {}
        total_generated = 0
        
        for category in categories:
            category_starters = self._generate_category_starters(
                category, agent_spec, context, max_per_category
            )
            if category_starters:
                starters[category.value] = category_starters
                total_generated += len(category_starters)
        
        # Ensure minimum count is met
        while total_generated < min_starters:
            # Add more starters to smaller categories
            for category in categories:
                if len(starters.get(category.value, [])) < max_per_category:
                    additional = self._generate_additional_starter(
                        category, agent_spec, context
                    )
                    if additional:
                        starters.setdefault(category.value, []).append(additional)
                        total_generated += 1
                        if total_generated >= min_starters:
                            break
        
        return starters
    
    def format_for_output(self, 
                         starters: Dict[str, List[ConversationStarter]],
                         style: str = "numbered") -> str:
        """
        Format conversation starters for final output.
        
        Args:
            starters: Dictionary of starters by category
            style: Formatting style (numbered, bullets, compact)
            
        Returns:
            Formatted string
        """
        formatted = ["conversation starters"]
        
        for i, (category, items) in enumerate(starters.items(), 1):
            # Get emoji for category
            emoji = self.category_emojis.get(
                StarterCategory(category), 
                "🔹"
            )
            
            # Format category header
            formatted.append(f"{emoji} {i}️⃣ {category.upper().replace('_', ' ')}")
            
            # Format starters
            for starter in items[:3]:  # Limit to 3 per category in output
                formatted.append(f'"{starter.text}"')
            
            if len(items) > 3:
                formatted.append("⸻")
        
        return "\n".join(formatted)
    
    def _determine_categories(self, 
                            agent_spec: Any,
                            context: Dict[str, Any]) -> List[StarterCategory]:
        """Determine relevant categories based on agent type and domain."""
        categories = []
        
        # Check domain
        domain = getattr(agent_spec, 'domain', '').lower()
        
        # Match domain to templates
        for domain_key, template in self.domain_templates.items():
            if domain_key in domain:
                categories.extend(template["categories"])
        
        # Add based on capabilities
        if hasattr(agent_spec, 'core_tasks'):
            tasks_str = " ".join(agent_spec.core_tasks).lower()
            
            if "content" in tasks_str or "write" in tasks_str:
                categories.append(StarterCategory.CONTENT_CREATION)
            if "analyze" in tasks_str or "data" in tasks_str:
                categories.append(StarterCategory.ANALYTICS)
            if "automate" in tasks_str or "workflow" in tasks_str:
                categories.append(StarterCategory.AUTOMATION)
            if "design" in tasks_str or "create" in tasks_str:
                categories.append(StarterCategory.CREATIVE)
        
        # Add from context discoveries
        if context.get('discovered_requirements'):
            reqs = context['discovered_requirements']
            if reqs.get('monetization'):
                categories.append(StarterCategory.MONETIZATION)
            if reqs.get('technical'):
                categories.append(StarterCategory.TECHNICAL)
            if reqs.get('business'):
                categories.append(StarterCategory.BUSINESS)
        
        # Ensure minimum categories
        if len(categories) < 4:
            # Add complementary categories
            if StarterCategory.CONTENT_CREATION in categories:
                categories.append(StarterCategory.STRATEGY)
            if StarterCategory.TECHNICAL in categories:
                categories.append(StarterCategory.TROUBLESHOOTING)
            
            # Add general categories
            for cat in [StarterCategory.LEARNING, StarterCategory.SYSTEM_TUNING]:
                if cat not in categories:
                    categories.append(cat)
                    if len(categories) >= 6:
                        break
        
        # Remove duplicates while preserving order
        seen = set()
        unique_categories = []
        for cat in categories:
            if cat not in seen:
                seen.add(cat)
                unique_categories.append(cat)
        
        return unique_categories[:8]  # Limit to 8 categories
    
    def _generate_category_starters(self,
                                  category: StarterCategory,
                                  agent_spec: Any,
                                  context: Dict[str, Any],
                                  max_count: int) -> List[ConversationStarter]:
        """Generate starters for a specific category."""
        starters = []
        
        # Get base templates for category
        templates = self._get_category_templates(category)
        
        # Customize templates based on agent
        for template in templates[:max_count]:
            customized = self._customize_template(
                template, category, agent_spec, context
            )
            if customized:
                starters.append(customized)
        
        # Generate dynamic starters if needed
        while len(starters) < min(max_count, 5):
            dynamic = self._generate_dynamic_starter(
                category, agent_spec, context
            )
            if dynamic and dynamic.text not in [s.text for s in starters]:
                starters.append(dynamic)
        
        return starters
    
    def _get_category_templates(self, category: StarterCategory) -> List[str]:
        """Get template starters for a category."""
        templates = {
            StarterCategory.SYSTEM_TUNING: [
                "Audit my current {system} and suggest 3 areas where {optimization} could be improved",
                "Review my {workflow} setup and identify bottlenecks",
                "Analyze my {process} for efficiency improvements",
                "Help me optimize my {tool} configuration for better performance",
                "Create a system health check for my {infrastructure}",
                "Design a monitoring strategy for my {operations}",
                "Evaluate my current {architecture} against best practices",
                "Suggest automation opportunities in my {workflow}"
            ],
            StarterCategory.PRODUCT_ENGINEERING: [
                "Based on my current {audience}, propose 3 scalable {product} ideas",
                "Design a {price_point} {product_type} framework for {target_market}",
                "Create a product roadmap for my {idea} targeting {customer_segment}",
                "Help me validate my {product} idea with {validation_method}",
                "Build a feature prioritization matrix for {product_name}",
                "Develop a go-to-market strategy for {product_type}",
                "Create user personas for my {product} concept",
                "Design a pricing strategy for {service_type}"
            ],
            StarterCategory.CONTENT_CREATION: [
                "Generate {number} {content_type} ideas for {topic}",
                "Create a content calendar for {duration} focusing on {theme}",
                "Write a {format} about {subject} for {audience}",
                "Develop a content strategy for {platform} growth",
                "Transform my {input_type} into {output_type}",
                "Create engaging hooks for {content_type} about {topic}",
                "Design a content series on {subject} with {episodes} parts",
                "Optimize my {content} for {goal}"
            ],
            StarterCategory.MONETIZATION: [
                "Analyze my current revenue streams and suggest {number} new opportunities",
                "Create a monetization strategy for my {asset_type}",
                "Design a {model_type} business model for {service}",
                "Calculate potential revenue from {opportunity}",
                "Build a financial projection for {timeframe}",
                "Identify high-value offerings for my {audience_type}",
                "Create a pricing ladder for {product_line}",
                "Design passive income streams from {resource}"
            ],
            StarterCategory.ANALYTICS: [
                "Analyze my {metric_type} data and identify trends",
                "Create a dashboard for tracking {kpi_category}",
                "Interpret my {data_source} metrics for actionable insights",
                "Build a reporting framework for {stakeholder_type}",
                "Identify anomalies in my {dataset}",
                "Forecast {metric} for the next {timeframe}",
                "Create a data-driven strategy for {goal}",
                "Design KPIs for measuring {objective}"
            ],
            StarterCategory.AUTOMATION: [
                "Automate my {repetitive_task} workflow",
                "Create a {tool_type} integration for {process}",
                "Design an automated {system} for {purpose}",
                "Build a workflow that connects {tool1} with {tool2}",
                "Streamline my {process} with automation",
                "Create triggers for {event_type} automation",
                "Design a no-code solution for {task}",
                "Implement automated {report_type} generation"
            ],
            StarterCategory.STRATEGY: [
                "Develop a {timeframe} strategy for {goal}",
                "Create a competitive analysis for {market}",
                "Design a growth plan for scaling to {target}",
                "Build a strategic framework for {challenge}",
                "Identify strategic opportunities in {industry}",
                "Create a risk mitigation plan for {scenario}",
                "Develop positioning strategy against {competitor_type}",
                "Design an expansion strategy for {market_type}"
            ],
            StarterCategory.LEARNING: [
                "Create a learning path for mastering {skill}",
                "Design a {duration} curriculum for {topic}",
                "Build a skill assessment for {competency}",
                "Develop practice exercises for {concept}",
                "Create a knowledge retention strategy for {subject}",
                "Design interactive lessons for {topic}",
                "Build a certification prep plan for {credential}",
                "Create a mentorship framework for {skill_area}"
            ],
            StarterCategory.TROUBLESHOOTING: [
                "Diagnose why my {system} is {problem}",
                "Troubleshoot {error_type} in my {platform}",
                "Find the root cause of {issue}",
                "Debug my {code_type} for {problem_description}",
                "Solve performance issues in {application}",
                "Fix {integration} between {system1} and {system2}",
                "Resolve {conflict_type} in my {environment}",
                "Optimize {resource} usage in {context}"
            ],
            StarterCategory.CREATIVE: [
                "Brainstorm {number} creative concepts for {project}",
                "Design a unique {asset_type} for {purpose}",
                "Create an innovative approach to {challenge}",
                "Develop a creative brief for {campaign_type}",
                "Generate original ideas for {medium}",
                "Design a creative workflow for {process}",
                "Build a mood board for {project_type}",
                "Create a style guide for {brand_element}"
            ],
            StarterCategory.TECHNICAL: [
                "Review my {code_type} for best practices",
                "Design a {architecture_type} for {system}",
                "Implement {pattern} in my {project}",
                "Create technical documentation for {component}",
                "Build a {tool_type} for {technical_need}",
                "Optimize {algorithm} performance",
                "Design a testing strategy for {application}",
                "Create a deployment pipeline for {environment}"
            ],
            StarterCategory.BUSINESS: [
                "Analyze my business model for {improvement_area}",
                "Create a business plan for {venture_type}",
                "Design a pitch deck for {audience_type}",
                "Build financial projections for {scenario}",
                "Develop a market entry strategy for {market}",
                "Create a partnership proposal for {partner_type}",
                "Design an investor relations strategy",
                "Build a business case for {initiative}"
            ]
        }
        
        return templates.get(category, [])
    
    def _customize_template(self,
                          template: str,
                          category: StarterCategory,
                          agent_spec: Any,
                          context: Dict[str, Any]) -> Optional[ConversationStarter]:
        """Customize a template with agent-specific values."""
        # Define placeholder mappings based on agent spec
        placeholders = self._build_placeholder_mappings(agent_spec, context)
        
        # Replace placeholders
        customized_text = template
        for placeholder, value in placeholders.items():
            if f"{{{placeholder}}}" in customized_text:
                customized_text = customized_text.replace(f"{{{placeholder}}}", value)
        
        # Skip if still has placeholders
        if "{" in customized_text and "}" in customized_text:
            return None
        
        # Determine complexity
        complexity = self._determine_complexity(customized_text, category)
        
        # Generate follow-ups
        follow_ups = self._generate_follow_ups(customized_text, category)
        
        return ConversationStarter(
            category=category.value,
            emoji=self.category_emojis[category],
            text=customized_text,
            complexity=complexity,
            follow_ups=follow_ups,
            context_required=len(follow_ups) > 0
        )
    
    def _build_placeholder_mappings(self,
                                  agent_spec: Any,
                                  context: Dict[str, Any]) -> Dict[str, str]:
        """Build placeholder mappings from agent spec and context."""
        mappings = {
            # System/Technical
            "system": "workflow system",
            "workflow": "content creation workflow",
            "process": "daily process",
            "tool": "automation tool",
            "infrastructure": "tech stack",
            "operations": "business operations",
            "architecture": "system architecture",
            "optimization": "performance optimization",
            
            # Product
            "audience": "target audience",
            "product": "digital product",
            "price_point": "$97",
            "product_type": "mini-course",
            "target_market": "solopreneurs",
            "idea": "product idea",
            "customer_segment": "early adopters",
            "product_name": "new offering",
            "service_type": "consulting service",
            
            # Content
            "number": "10",
            "content_type": "blog post",
            "topic": "AI automation",
            "duration": "next month",
            "theme": "productivity",
            "format": "comprehensive guide",
            "subject": "machine learning",
            "platform": "LinkedIn",
            "input_type": "raw notes",
            "output_type": "polished article",
            "episodes": "5",
            "goal": "engagement",
            
            # Analytics/Data
            "metric_type": "engagement",
            "kpi_category": "growth KPIs",
            "data_source": "analytics",
            "stakeholder_type": "executives",
            "dataset": "sales data",
            "metric": "revenue",
            "timeframe": "6 months",
            "objective": "customer retention",
            
            # Business
            "asset_type": "audience",
            "model_type": "subscription",
            "service": "consulting",
            "opportunity": "new market",
            "audience_type": "B2B clients",
            "product_line": "services",
            "resource": "expertise",
            "improvement_area": "scalability",
            "venture_type": "SaaS startup",
            "market": "emerging market",
            "partner_type": "strategic partner",
            "initiative": "expansion"
        }
        
        # Override with agent-specific values
        if hasattr(agent_spec, 'domain'):
            domain = agent_spec.domain.lower()
            if "ai" in domain:
                mappings["topic"] = "AI innovation"
                mappings["subject"] = "artificial intelligence"
            if "content" in domain:
                mappings["platform"] = "content platform"
                mappings["content_type"] = "content piece"
        
        if hasattr(agent_spec, 'target_users') and agent_spec.target_users:
            mappings["audience"] = agent_spec.target_users[0]
            mappings["target_market"] = agent_spec.target_users[0]
        
        # Use context discoveries
        if context.get('discovered_requirements'):
            reqs = context['discovered_requirements']
            if reqs.get('specific_tools'):
                mappings["tool"] = reqs['specific_tools'][0]
            if reqs.get('platforms'):
                mappings["platform"] = reqs['platforms'][0]
        
        return mappings
    
    def _determine_complexity(self, text: str, category: StarterCategory) -> str:
        """Determine complexity level of a starter."""
        # Word count based
        word_count = len(text.split())
        
        # Category adjustments
        complex_categories = [
            StarterCategory.STRATEGY,
            StarterCategory.TECHNICAL,
            StarterCategory.ANALYTICS
        ]
        
        if word_count < 10:
            return "basic"
        elif word_count < 20:
            return "intermediate" if category not in complex_categories else "advanced"
        else:
            return "advanced"
    
    def _generate_follow_ups(self, 
                           starter_text: str,
                           category: StarterCategory) -> List[str]:
        """Generate follow-up prompts for a starter."""
        follow_ups = []
        
        # Category-specific follow-ups
        if category == StarterCategory.SYSTEM_TUNING:
            follow_ups = [
                "What specific metrics should I track?",
                "How can I implement these improvements?",
                "What tools do you recommend?"
            ]
        elif category == StarterCategory.PRODUCT_ENGINEERING:
            follow_ups = [
                "How should I validate this idea?",
                "What's the MVP version?",
                "How do I price this effectively?"
            ]
        elif category == StarterCategory.CONTENT_CREATION:
            follow_ups = [
                "Can you create an outline?",
                "What's the best format for this?",
                "How do I optimize for engagement?"
            ]
        
        # Select 1-2 relevant follow-ups
        return random.sample(follow_ups, min(2, len(follow_ups))) if follow_ups else []
    
    def _generate_dynamic_starter(self,
                                category: StarterCategory,
                                agent_spec: Any,
                                context: Dict[str, Any]) -> ConversationStarter:
        """Generate a dynamic starter based on patterns."""
        # Pattern-based generation
        patterns = {
            StarterCategory.SYSTEM_TUNING: [
                "Help me optimize my {process} for {goal}",
                "Audit my {system} and suggest improvements",
                "Create a checklist for {task} optimization"
            ],
            StarterCategory.PRODUCT_ENGINEERING: [
                "Design a {product_type} that solves {problem}",
                "Create a roadmap for launching {product}",
                "Build a validation framework for {idea}"
            ],
            StarterCategory.CONTENT_CREATION: [
                "Generate {number} ideas for {content_type}",
                "Create a {format} template for {purpose}",
                "Write a compelling {content_type} about {topic}"
            ]
        }
        
        # Select random pattern
        category_patterns = patterns.get(category, ["Help me with {task}"])
        pattern = random.choice(category_patterns)
        
        # Build placeholders
        placeholders = self._build_placeholder_mappings(agent_spec, context)
        
        # Simple replacement
        text = pattern
        for placeholder, value in placeholders.items():
            if f"{{{placeholder}}}" in text:
                text = text.replace(f"{{{placeholder}}}", value)
                break  # Replace only one for variety
        
        # Fallback replacements
        text = text.replace("{process}", "workflow")
        text = text.replace("{goal}", "efficiency")
        text = text.replace("{system}", "setup")
        text = text.replace("{task}", "daily tasks")
        text = text.replace("{product_type}", "digital product")
        text = text.replace("{problem}", "common challenge")
        text = text.replace("{product}", "new offering")
        text = text.replace("{idea}", "concept")
        text = text.replace("{number}", "5")
        text = text.replace("{content_type}", "content pieces")
        text = text.replace("{format}", "template")
        text = text.replace("{purpose}", "my audience")
        text = text.replace("{topic}", "trending topic")
        
        return ConversationStarter(
            category=category.value,
            emoji=self.category_emojis[category],
            text=text,
            complexity="intermediate",
            follow_ups=[],
            context_required=False
        )
    
    def _generate_additional_starter(self,
                                   category: StarterCategory,
                                   agent_spec: Any,
                                   context: Dict[str, Any]) -> Optional[ConversationStarter]:
        """Generate an additional starter to meet minimum count."""
        # Use variations of existing patterns
        variations = {
            "prefix": ["Help me", "Show me how to", "I need to", "Guide me to", "Assist with"],
            "middle": ["effectively", "efficiently", "strategically", "systematically"],
            "suffix": ["step-by-step", "with examples", "using best practices", "for my use case"]
        }
        
        # Build a starter
        prefix = random.choice(variations["prefix"])
        middle = random.choice(variations["middle"])
        suffix = random.choice(variations["suffix"])
        
        # Category-specific actions
        actions = {
            StarterCategory.SYSTEM_TUNING: "optimize my workflow",
            StarterCategory.PRODUCT_ENGINEERING: "develop a product",
            StarterCategory.CONTENT_CREATION: "create engaging content",
            StarterCategory.MONETIZATION: "increase revenue",
            StarterCategory.ANALYTICS: "analyze my data",
            StarterCategory.AUTOMATION: "automate repetitive tasks",
            StarterCategory.STRATEGY: "plan my growth",
            StarterCategory.LEARNING: "master new skills",
            StarterCategory.TROUBLESHOOTING: "solve technical issues",
            StarterCategory.CREATIVE: "brainstorm ideas",
            StarterCategory.TECHNICAL: "implement solutions",
            StarterCategory.BUSINESS: "grow my business"
        }
        
        action = actions.get(category, "achieve my goals")
        
        text = f"{prefix} {middle} {action} {suffix}"
        
        return ConversationStarter(
            category=category.value,
            emoji=self.category_emojis[category],
            text=text,
            complexity="basic",
            follow_ups=[],
            context_required=False
        )
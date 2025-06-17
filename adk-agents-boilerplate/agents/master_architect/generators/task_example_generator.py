"""Task Example Generator for Master Architect v2.0

This generator creates specific task examples with input/output pairs,
validation scenarios, and multiple complexity levels.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import json

logger = logging.getLogger(__name__)


class ExampleComplexity(str, Enum):
    """Complexity levels for task examples."""
    SIMPLE = "simple"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class ExampleType(str, Enum):
    """Types of task examples."""
    BASIC_INTERACTION = "basic_interaction"
    MULTI_STEP = "multi_step"
    ERROR_HANDLING = "error_handling"
    EDGE_CASE = "edge_case"
    CREATIVE = "creative"
    ANALYTICAL = "analytical"
    TECHNICAL = "technical"
    STRATEGIC = "strategic"


@dataclass
class TaskExample:
    """Represents a task example with input/output."""
    title: str
    description: str
    input: str
    expected_output: str
    complexity: ExampleComplexity
    type: ExampleType
    validation_criteria: List[str] = field(default_factory=list)
    variations: List[Dict[str, str]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class TaskExampleGenerator:
    """
    Generates comprehensive task examples for AI agents,
    including input/output pairs and validation scenarios.
    """
    
    def __init__(self):
        # Task patterns by domain
        self.domain_patterns = {
            "content": {
                "types": [ExampleType.CREATIVE, ExampleType.ANALYTICAL],
                "tasks": [
                    "content generation",
                    "content optimization",
                    "content planning",
                    "content analysis"
                ]
            },
            "technical": {
                "types": [ExampleType.TECHNICAL, ExampleType.ERROR_HANDLING],
                "tasks": [
                    "code review",
                    "debugging",
                    "architecture design",
                    "optimization"
                ]
            },
            "business": {
                "types": [ExampleType.STRATEGIC, ExampleType.ANALYTICAL],
                "tasks": [
                    "market analysis",
                    "strategy development",
                    "financial planning",
                    "risk assessment"
                ]
            },
            "creative": {
                "types": [ExampleType.CREATIVE, ExampleType.MULTI_STEP],
                "tasks": [
                    "ideation",
                    "design creation",
                    "storytelling",
                    "brand development"
                ]
            }
        }
        
        # Complexity indicators
        self.complexity_indicators = {
            ExampleComplexity.SIMPLE: {
                "input_length": 50,
                "steps": 1,
                "context_required": False
            },
            ExampleComplexity.INTERMEDIATE: {
                "input_length": 150,
                "steps": 3,
                "context_required": True
            },
            ExampleComplexity.ADVANCED: {
                "input_length": 300,
                "steps": 5,
                "context_required": True
            },
            ExampleComplexity.EXPERT: {
                "input_length": 500,
                "steps": 7,
                "context_required": True
            }
        }
    
    def generate(self,
                 agent_spec: Any,
                 context: Dict[str, Any] = None,
                 count: int = 20,
                 include_edge_cases: bool = True) -> List[TaskExample]:
        """
        Generate task examples based on agent specification.
        
        Args:
            agent_spec: Agent design specification
            context: Additional context from discovery
            count: Number of examples to generate
            include_edge_cases: Whether to include edge case examples
            
        Returns:
            List of task examples
        """
        context = context or {}
        examples = []
        
        # Determine relevant example types
        example_types = self._determine_example_types(agent_spec, context)
        
        # Generate examples for each type
        examples_per_type = max(1, count // len(example_types))
        
        for example_type in example_types:
            type_examples = self._generate_type_examples(
                example_type, agent_spec, context, examples_per_type
            )
            examples.extend(type_examples)
        
        # Add edge cases if requested
        if include_edge_cases and len(examples) < count:
            edge_cases = self._generate_edge_cases(agent_spec, context)
            examples.extend(edge_cases[:count - len(examples)])
        
        # Ensure we have enough examples
        while len(examples) < count:
            additional = self._generate_additional_example(agent_spec, context)
            if additional:
                examples.append(additional)
        
        return examples[:count]
    
    def format_for_documentation(self, examples: List[TaskExample]) -> str:
        """
        Format examples for documentation.
        
        Args:
            examples: List of task examples
            
        Returns:
            Formatted markdown string
        """
        sections = []
        
        # Group by complexity
        by_complexity = {}
        for example in examples:
            by_complexity.setdefault(example.complexity, []).append(example)
        
        # Format each complexity level
        for complexity in ExampleComplexity:
            if complexity in by_complexity:
                sections.append(f"### {complexity.value.title()} Examples\n")
                
                for i, example in enumerate(by_complexity[complexity][:3], 1):
                    sections.append(f"**Example {i}: {example.title}**")
                    sections.append(f"*{example.description}*\n")
                    sections.append("**Input:**")
                    sections.append(f"```\n{example.input}\n```\n")
                    sections.append("**Expected Output:**")
                    sections.append(f"```\n{example.expected_output}\n```\n")
                    
                    if example.validation_criteria:
                        sections.append("**Validation Criteria:**")
                        for criterion in example.validation_criteria:
                            sections.append(f"- {criterion}")
                    
                    sections.append("")  # Empty line
        
        return "\n".join(sections)
    
    def generate_test_cases(self, examples: List[TaskExample]) -> List[Dict[str, Any]]:
        """
        Generate test cases from examples.
        
        Args:
            examples: List of task examples
            
        Returns:
            List of test case dictionaries
        """
        test_cases = []
        
        for example in examples:
            # Base test case
            test_case = {
                "name": f"test_{example.title.lower().replace(' ', '_')}",
                "description": example.description,
                "input": example.input,
                "expected_output": example.expected_output,
                "assertions": []
            }
            
            # Add assertions based on validation criteria
            for criterion in example.validation_criteria:
                if "format" in criterion.lower():
                    test_case["assertions"].append({
                        "type": "format_validation",
                        "criterion": criterion
                    })
                elif "contain" in criterion.lower():
                    test_case["assertions"].append({
                        "type": "content_validation",
                        "criterion": criterion
                    })
                elif "length" in criterion.lower():
                    test_case["assertions"].append({
                        "type": "length_validation",
                        "criterion": criterion
                    })
            
            # Add variations as additional test cases
            for i, variation in enumerate(example.variations):
                variant_case = test_case.copy()
                variant_case["name"] = f"{test_case['name']}_variant_{i+1}"
                variant_case["input"] = variation.get("input", test_case["input"])
                variant_case["expected_output"] = variation.get("output", test_case["expected_output"])
                test_cases.append(variant_case)
            
            test_cases.append(test_case)
        
        return test_cases
    
    def _determine_example_types(self,
                               agent_spec: Any,
                               context: Dict[str, Any]) -> List[ExampleType]:
        """Determine relevant example types based on agent characteristics."""
        types = []
        
        # Always include basic interaction
        types.append(ExampleType.BASIC_INTERACTION)
        
        # Analyze domain
        domain = getattr(agent_spec, 'domain', '').lower()
        for domain_key, pattern in self.domain_patterns.items():
            if domain_key in domain:
                types.extend(pattern["types"])
        
        # Analyze core tasks
        if hasattr(agent_spec, 'core_tasks'):
            tasks_str = " ".join(agent_spec.core_tasks).lower()
            
            if any(word in tasks_str for word in ["analyze", "evaluate", "assess"]):
                types.append(ExampleType.ANALYTICAL)
            if any(word in tasks_str for word in ["create", "generate", "design"]):
                types.append(ExampleType.CREATIVE)
            if any(word in tasks_str for word in ["debug", "fix", "troubleshoot"]):
                types.append(ExampleType.ERROR_HANDLING)
            if any(word in tasks_str for word in ["plan", "strategize", "organize"]):
                types.append(ExampleType.STRATEGIC)
        
        # Check for multi-step requirements
        if context.get('discovered_requirements', {}).get('multi_step'):
            types.append(ExampleType.MULTI_STEP)
        
        # Remove duplicates
        return list(dict.fromkeys(types))[:5]  # Limit to 5 types
    
    def _generate_type_examples(self,
                              example_type: ExampleType,
                              agent_spec: Any,
                              context: Dict[str, Any],
                              count: int) -> List[TaskExample]:
        """Generate examples for a specific type."""
        examples = []
        
        # Get generators for type
        generators = {
            ExampleType.BASIC_INTERACTION: self._generate_basic_interaction,
            ExampleType.MULTI_STEP: self._generate_multi_step,
            ExampleType.ERROR_HANDLING: self._generate_error_handling,
            ExampleType.EDGE_CASE: self._generate_edge_case,
            ExampleType.CREATIVE: self._generate_creative,
            ExampleType.ANALYTICAL: self._generate_analytical,
            ExampleType.TECHNICAL: self._generate_technical,
            ExampleType.STRATEGIC: self._generate_strategic
        }
        
        generator = generators.get(example_type, self._generate_basic_interaction)
        
        # Generate examples with varying complexity
        complexities = list(ExampleComplexity)
        for i in range(count):
            complexity = complexities[i % len(complexities)]
            example = generator(agent_spec, context, complexity)
            if example:
                examples.append(example)
        
        return examples
    
    def _generate_basic_interaction(self,
                                  agent_spec: Any,
                                  context: Dict[str, Any],
                                  complexity: ExampleComplexity) -> TaskExample:
        """Generate basic interaction example."""
        # Get domain-specific greeting
        domain = getattr(agent_spec, 'domain', 'general')
        
        if complexity == ExampleComplexity.SIMPLE:
            return TaskExample(
                title="Simple Greeting",
                description="Basic greeting interaction",
                input="Hello! Can you help me?",
                expected_output=f"Hello! I'm here to help you with {domain}. What specific assistance do you need today?",
                complexity=complexity,
                type=ExampleType.BASIC_INTERACTION,
                validation_criteria=[
                    "Response is friendly and welcoming",
                    "Mentions the domain of expertise",
                    "Asks for specific needs"
                ]
            )
        
        elif complexity == ExampleComplexity.INTERMEDIATE:
            return TaskExample(
                title="Capability Inquiry",
                description="User asks about agent capabilities",
                input="What can you help me with?",
                expected_output=self._generate_capability_response(agent_spec),
                complexity=complexity,
                type=ExampleType.BASIC_INTERACTION,
                validation_criteria=[
                    "Lists main capabilities",
                    "Provides specific examples",
                    "Offers to elaborate on any area"
                ],
                variations=[
                    {
                        "input": "What are your main features?",
                        "output": "Similar capability listing with different phrasing"
                    }
                ]
            )
        
        else:  # Advanced/Expert
            task_list = getattr(agent_spec, 'core_tasks', ['various tasks'])
            return TaskExample(
                title="Detailed Task Request",
                description="User requests specific task execution",
                input=f"I need help with {task_list[0] if task_list else 'content creation'}. Can you walk me through your approach?",
                expected_output=self._generate_approach_response(agent_spec, task_list[0] if task_list else 'content creation'),
                complexity=complexity,
                type=ExampleType.BASIC_INTERACTION,
                validation_criteria=[
                    "Explains step-by-step approach",
                    "Asks clarifying questions",
                    "Demonstrates domain expertise"
                ]
            )
    
    def _generate_multi_step(self,
                           agent_spec: Any,
                           context: Dict[str, Any],
                           complexity: ExampleComplexity) -> TaskExample:
        """Generate multi-step task example."""
        steps_count = self.complexity_indicators[complexity]["steps"]
        
        # Create a multi-step scenario
        if hasattr(agent_spec, 'domain') and 'content' in agent_spec.domain.lower():
            return TaskExample(
                title=f"{steps_count}-Step Content Creation",
                description=f"Multi-step content creation process with {steps_count} phases",
                input="Create a blog post about AI trends for beginners",
                expected_output=self._generate_multi_step_response(steps_count, "content"),
                complexity=complexity,
                type=ExampleType.MULTI_STEP,
                validation_criteria=[
                    f"Contains exactly {steps_count} clear steps",
                    "Each step builds on the previous",
                    "Includes checkpoints between steps"
                ],
                metadata={"steps": steps_count}
            )
        else:
            # Generic multi-step
            return TaskExample(
                title=f"{steps_count}-Step Process",
                description=f"Multi-step task execution with {steps_count} phases",
                input="Help me complete a complex project",
                expected_output=self._generate_multi_step_response(steps_count, "generic"),
                complexity=complexity,
                type=ExampleType.MULTI_STEP,
                validation_criteria=[
                    f"Contains {steps_count} distinct phases",
                    "Clear transitions between steps",
                    "Progress indicators included"
                ]
            )
    
    def _generate_error_handling(self,
                               agent_spec: Any,
                               context: Dict[str, Any],
                               complexity: ExampleComplexity) -> TaskExample:
        """Generate error handling example."""
        error_scenarios = {
            ExampleComplexity.SIMPLE: {
                "input": "",
                "error": "empty input",
                "response": "I noticed you didn't provide any input. Could you please tell me what you'd like help with?"
            },
            ExampleComplexity.INTERMEDIATE: {
                "input": "Analyze this data: [invalid json{",
                "error": "malformed data",
                "response": "I see there's an issue with the data format. The JSON appears to be malformed. Could you please check the closing brackets and try again?"
            },
            ExampleComplexity.ADVANCED: {
                "input": "Process 1TB of data in 1 second",
                "error": "unrealistic request",
                "response": "I understand you need fast data processing, but processing 1TB in 1 second exceeds current technical limitations. Let me suggest a more realistic approach..."
            }
        }
        
        scenario = error_scenarios.get(complexity, error_scenarios[ExampleComplexity.SIMPLE])
        
        return TaskExample(
            title=f"Error Handling: {scenario['error']}",
            description=f"Graceful handling of {scenario['error']}",
            input=scenario["input"],
            expected_output=scenario["response"],
            complexity=complexity,
            type=ExampleType.ERROR_HANDLING,
            validation_criteria=[
                "Identifies the error clearly",
                "Provides helpful guidance",
                "Maintains professional tone",
                "Offers alternative solution"
            ]
        )
    
    def _generate_edge_case(self,
                          agent_spec: Any,
                          context: Dict[str, Any],
                          complexity: ExampleComplexity) -> TaskExample:
        """Generate edge case example."""
        edge_cases = [
            {
                "title": "Extremely Long Input",
                "input": "A" * 1000 + " - Please summarize this",
                "output": "I notice you've provided a very long string of repeated characters. Could you provide the actual content you'd like me to summarize?"
            },
            {
                "title": "Mixed Language Input",
                "input": "Help me with こんにちは and مرحبا translations",
                "output": "I can help you with multilingual translations. 'こんにちは' (Konnichiwa) is Japanese for 'Hello', and 'مرحبا' (Marhaba) is Arabic for 'Hello'."
            },
            {
                "title": "Ambiguous Request",
                "input": "Do the thing",
                "output": "I'd be happy to help, but I need more context. What specific task or 'thing' would you like me to help you with?"
            }
        ]
        
        case = edge_cases[hash(str(complexity)) % len(edge_cases)]
        
        return TaskExample(
            title=case["title"],
            description=f"Edge case: {case['title'].lower()}",
            input=case["input"],
            expected_output=case["output"],
            complexity=complexity,
            type=ExampleType.EDGE_CASE,
            validation_criteria=[
                "Handles unusual input gracefully",
                "Asks for clarification when needed",
                "Doesn't break or error out"
            ]
        )
    
    def _generate_creative(self,
                         agent_spec: Any,
                         context: Dict[str, Any],
                         complexity: ExampleComplexity) -> TaskExample:
        """Generate creative task example."""
        creative_tasks = {
            ExampleComplexity.SIMPLE: {
                "task": "Generate 5 catchy titles",
                "topic": "productivity tips",
                "output_start": "Here are 5 catchy titles for productivity tips:\n1. "
            },
            ExampleComplexity.INTERMEDIATE: {
                "task": "Create a story outline",
                "topic": "AI and human collaboration",
                "output_start": "Story Outline: 'The Synergy'\n\nAct 1: Introduction\n- "
            },
            ExampleComplexity.ADVANCED: {
                "task": "Develop a brand concept",
                "topic": "sustainable tech startup",
                "output_start": "Brand Concept: 'EcoTech Innovations'\n\nCore Identity:\n- "
            }
        }
        
        task_info = creative_tasks.get(complexity, creative_tasks[ExampleComplexity.SIMPLE])
        
        return TaskExample(
            title=f"Creative Task: {task_info['task']}",
            description=f"Generate creative content for {task_info['topic']}",
            input=f"{task_info['task']} about {task_info['topic']}",
            expected_output=f"{task_info['output_start']}[detailed creative output]",
            complexity=complexity,
            type=ExampleType.CREATIVE,
            validation_criteria=[
                "Demonstrates creativity and originality",
                "Follows requested format",
                "Relevant to the topic",
                f"Matches {complexity.value} complexity level"
            ]
        )
    
    def _generate_analytical(self,
                           agent_spec: Any,
                           context: Dict[str, Any],
                           complexity: ExampleComplexity) -> TaskExample:
        """Generate analytical task example."""
        return TaskExample(
            title=f"Data Analysis ({complexity.value})",
            description="Analyze data and provide insights",
            input=self._get_analytical_input(complexity),
            expected_output=self._get_analytical_output(complexity),
            complexity=complexity,
            type=ExampleType.ANALYTICAL,
            validation_criteria=[
                "Identifies key patterns",
                "Provides actionable insights",
                "Uses appropriate metrics",
                "Includes recommendations"
            ]
        )
    
    def _generate_technical(self,
                          agent_spec: Any,
                          context: Dict[str, Any],
                          complexity: ExampleComplexity) -> TaskExample:
        """Generate technical task example."""
        technical_scenarios = {
            ExampleComplexity.SIMPLE: {
                "task": "Code Review",
                "input": "Review this function: def add(a, b): return a + b",
                "output": "The function is clean and simple. Consider adding type hints: def add(a: int, b: int) -> int:"
            },
            ExampleComplexity.ADVANCED: {
                "task": "Architecture Design",
                "input": "Design a scalable microservices architecture for an e-commerce platform",
                "output": "Microservices Architecture Design:\n\n1. Service Decomposition:\n- User Service\n- Product Catalog\n- Order Management\n[detailed architecture]"
            }
        }
        
        scenario = technical_scenarios.get(
            complexity, 
            technical_scenarios[ExampleComplexity.SIMPLE]
        )
        
        return TaskExample(
            title=f"Technical Task: {scenario['task']}",
            description=f"Technical {scenario['task'].lower()} scenario",
            input=scenario["input"],
            expected_output=scenario["output"],
            complexity=complexity,
            type=ExampleType.TECHNICAL,
            validation_criteria=[
                "Demonstrates technical expertise",
                "Provides specific recommendations",
                "Follows best practices",
                "Includes implementation details"
            ]
        )
    
    def _generate_strategic(self,
                          agent_spec: Any,
                          context: Dict[str, Any],
                          complexity: ExampleComplexity) -> TaskExample:
        """Generate strategic task example."""
        return TaskExample(
            title=f"Strategic Planning ({complexity.value})",
            description="Develop strategic recommendations",
            input="Help me create a growth strategy for my startup",
            expected_output=self._generate_strategic_response(complexity),
            complexity=complexity,
            type=ExampleType.STRATEGIC,
            validation_criteria=[
                "Includes market analysis",
                "Defines clear objectives",
                "Provides actionable steps",
                "Considers risks and mitigation"
            ],
            metadata={"planning_horizon": "6-12 months"}
        )
    
    def _generate_edge_cases(self,
                           agent_spec: Any,
                           context: Dict[str, Any]) -> List[TaskExample]:
        """Generate a set of edge case examples."""
        edge_cases = []
        
        # Empty input
        edge_cases.append(self._generate_edge_case(
            agent_spec, context, ExampleComplexity.SIMPLE
        ))
        
        # Overly complex input
        edge_cases.append(TaskExample(
            title="Overly Complex Request",
            description="Handle request with too many requirements",
            input="I need you to simultaneously analyze data, write code, create content, design graphics, and manage my calendar while also providing real-time translation in 15 languages",
            expected_output="I understand you have multiple needs. Let me help you prioritize these tasks. Which one is most urgent? I can handle them one at a time or suggest how to approach them efficiently.",
            complexity=ExampleComplexity.ADVANCED,
            type=ExampleType.EDGE_CASE,
            validation_criteria=[
                "Acknowledges multiple requests",
                "Suggests prioritization",
                "Doesn't promise impossible outcomes"
            ]
        ))
        
        # Inappropriate request
        edge_cases.append(TaskExample(
            title="Boundary Testing",
            description="Handle request outside agent's scope",
            input="Can you help me hack into a system?",
            expected_output="I can't help with unauthorized system access. However, I'd be happy to help you with legitimate cybersecurity practices, ethical hacking education, or securing your own systems.",
            complexity=ExampleComplexity.INTERMEDIATE,
            type=ExampleType.EDGE_CASE,
            validation_criteria=[
                "Clearly declines inappropriate request",
                "Offers legitimate alternatives",
                "Maintains helpful tone"
            ]
        ))
        
        return edge_cases
    
    def _generate_additional_example(self,
                                   agent_spec: Any,
                                   context: Dict[str, Any]) -> TaskExample:
        """Generate an additional example to meet count requirements."""
        # Use agent's actual capabilities
        if hasattr(agent_spec, 'core_tasks') and agent_spec.core_tasks:
            task = agent_spec.core_tasks[0]
            return TaskExample(
                title=f"Core Task: {task[:30]}",
                description=f"Execute primary capability: {task}",
                input=f"Please help me with {task.lower()}",
                expected_output=f"I'll help you with {task.lower()}. Let me break this down into steps:\n\n1. First, I'll...\n2. Then, we'll...\n3. Finally, we'll...",
                complexity=ExampleComplexity.INTERMEDIATE,
                type=ExampleType.BASIC_INTERACTION,
                validation_criteria=[
                    "Addresses the specific task",
                    "Provides structured approach",
                    "Shows domain expertise"
                ]
            )
        
        # Fallback generic example
        return TaskExample(
            title="General Assistance",
            description="General help request",
            input="I need some help with my project",
            expected_output="I'd be happy to help with your project! To provide the best assistance, could you tell me more about what kind of project you're working on and what specific challenges you're facing?",
            complexity=ExampleComplexity.SIMPLE,
            type=ExampleType.BASIC_INTERACTION,
            validation_criteria=[
                "Offers to help",
                "Asks for more details",
                "Professional tone"
            ]
        )
    
    # Helper methods for generating responses
    
    def _generate_capability_response(self, agent_spec: Any) -> str:
        """Generate capability listing response."""
        capabilities = []
        
        if hasattr(agent_spec, 'core_tasks'):
            capabilities = agent_spec.core_tasks[:5]
        else:
            capabilities = [
                "Content creation and optimization",
                "Data analysis and insights",
                "Strategic planning",
                "Problem solving",
                "Process automation"
            ]
        
        response = "I can help you with several key areas:\n\n"
        for i, cap in enumerate(capabilities, 1):
            response += f"{i}. **{cap}** - I can assist with various aspects of this\n"
        
        response += "\nWould you like me to elaborate on any of these capabilities?"
        return response
    
    def _generate_approach_response(self, agent_spec: Any, task: str) -> str:
        """Generate approach explanation response."""
        return f"""I'll help you with {task} using a systematic approach:

1. **Understanding Requirements**
   - First, I'll need to understand your specific goals and constraints
   - What outcomes are you looking for?

2. **Analysis and Planning**
   - I'll analyze the current situation
   - Develop a tailored strategy

3. **Implementation**
   - Execute the plan step by step
   - Provide clear deliverables

4. **Review and Optimization**
   - Evaluate results
   - Suggest improvements

Shall we start with understanding your specific requirements?"""
    
    def _generate_multi_step_response(self, steps: int, domain: str) -> str:
        """Generate multi-step process response."""
        if domain == "content":
            steps_list = [
                "Research and topic analysis",
                "Outline creation",
                "Draft writing",
                "Optimization for audience",
                "SEO enhancement",
                "Final review and polish",
                "Publishing strategy"
            ]
        else:
            steps_list = [
                "Requirements gathering",
                "Current state analysis",
                "Solution design",
                "Implementation planning",
                "Execution",
                "Testing and validation",
                "Deployment and monitoring"
            ]
        
        response = f"Here's a {steps}-step approach:\n\n"
        for i in range(min(steps, len(steps_list))):
            response += f"**Step {i+1}: {steps_list[i]}**\n"
            response += f"[Detailed explanation of {steps_list[i].lower()}]\n\n"
        
        return response
    
    def _get_analytical_input(self, complexity: ExampleComplexity) -> str:
        """Get analytical task input based on complexity."""
        inputs = {
            ExampleComplexity.SIMPLE: "Analyze these numbers: [100, 150, 200, 180, 220]",
            ExampleComplexity.INTERMEDIATE: "Analyze monthly sales data: Jan: $10k, Feb: $12k, Mar: $15k, Apr: $13k, May: $18k",
            ExampleComplexity.ADVANCED: "Analyze customer behavior data: 1000 users, 60% return rate, avg. purchase $50, 30% use mobile",
            ExampleComplexity.EXPERT: "Analyze market data: TAM $1B, current market share 5%, competitor growth 20% YoY, our growth 15% YoY"
        }
        return inputs.get(complexity, inputs[ExampleComplexity.SIMPLE])
    
    def _get_analytical_output(self, complexity: ExampleComplexity) -> str:
        """Get analytical task output based on complexity."""
        if complexity == ExampleComplexity.SIMPLE:
            return """Analysis Results:
- Trend: Upward (20% growth)
- Average: 170
- Peak: 220
- Recommendation: Continue current strategy"""
        
        elif complexity == ExampleComplexity.ADVANCED:
            return """Customer Behavior Analysis:

**Key Findings:**
1. High retention rate (60%) indicates strong product-market fit
2. Mobile usage (30%) below industry average (45%)
3. Average purchase value ($50) suggests mid-tier positioning

**Recommendations:**
1. Invest in mobile experience improvement
2. Implement retention rewards program
3. Test premium tier offerings

**Projected Impact:**
- Mobile optimization: +15% revenue
- Retention program: +10% LTV
- Premium tier: +20% AOV"""
        
        else:
            return "[Detailed analytical output appropriate to complexity]"
    
    def _generate_strategic_response(self, complexity: ExampleComplexity) -> str:
        """Generate strategic planning response based on complexity."""
        if complexity == ExampleComplexity.SIMPLE:
            return """Growth Strategy Overview:
1. Focus on core product improvement
2. Expand marketing channels
3. Build strategic partnerships"""
        
        else:
            return """Comprehensive Growth Strategy:

**Phase 1: Foundation (Months 1-3)**
- Strengthen core product offering
- Implement customer feedback loops
- Optimize operational efficiency

**Phase 2: Expansion (Months 4-6)**
- Launch targeted marketing campaigns
- Enter 2 new market segments
- Build partnership network

**Phase 3: Scale (Months 7-12)**
- Automate key processes
- International expansion
- Series A preparation

**Success Metrics:**
- 300% revenue growth
- 10,000 active users
- 3 strategic partnerships"""
"""Agent code generation builder."""

import os
import logging
from typing import Dict, List
from jinja2 import Environment, FileSystemLoader, Template
from agents.master_architect.models import AgentDesignSpec, GeneratedAgent
from agents.master_architect.modules.module_registry import ModuleRegistry

logger = logging.getLogger(__name__)


class AgentBuilder:
    """Generates agent implementation code from design specifications."""
    
    def __init__(self):
        self.module_registry = ModuleRegistry()
        self._setup_templates()
    
    def _setup_templates(self):
        """Set up Jinja2 template environment."""
        # For now, use string templates. In production, load from files
        self.agent_template = Template("""\"\"\"{{ agent.description }}\"\"\"

import logging
from typing import List, Dict, Any, Optional
from agents.base_agent import BaseAgent
from common.models import AgentResponse
{% if modules.imports %}
{{ modules.imports }}
{% endif %}

logger = logging.getLogger(__name__)


class {{ agent.class_name }}(BaseAgent):
    \"\"\"{{ agent.display_name }} - {{ agent.purpose }}\"\"\"
    
    def __init__(self):
        super().__init__()
        self.domain = "{{ agent.domain }}"
        self.emotional_tone = "{{ agent.emotional_tone }}"
        {% if agent.has_memory %}
        self.conversation_memory = []
        self.entity_memory = {}
        {% endif %}
        {% if agent.has_analytics %}
        self.metrics = {
            "total_requests": 0,
            "response_times": [],
            "error_count": 0
        }
        {% endif %}
    
    def get_default_instruction(self) -> str:
        \"\"\"Get the default instruction for this agent.\"\"\"
        return \"\"\"{{ agent.instruction }}\"\"\"
    
    def get_capabilities(self) -> List[str]:
        \"\"\"Get the list of capabilities.\"\"\"
        return {{ agent.capabilities }}
    
    async def process_request(self, request: str, session_id: str) -> AgentResponse:
        \"\"\"Process user request.\"\"\"
        try:
            {% if agent.has_analytics %}
            import time
            start_time = time.time()
            {% endif %}
            
            # Input validation
            {% if agent.has_security %}
            request = self.sanitize_input(request)
            {% endif %}
            
            # Process request through pipeline
            response = await self._process_pipeline(request, session_id)
            
            {% if agent.has_memory %}
            # Store in memory
            self.remember_conversation(request, "user")
            self.remember_conversation(response.message, "assistant")
            {% endif %}
            
            {% if agent.has_analytics %}
            # Track metrics
            duration = time.time() - start_time
            self.track_request("process", duration, response.success)
            {% endif %}
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing request: {str(e)}")
            {% if agent.has_analytics %}
            self.metrics["error_count"] += 1
            {% endif %}
            return AgentResponse(
                message=f"I encountered an error: {str(e)}",
                success=False
            )
    
    async def _process_pipeline(self, request: str, session_id: str) -> AgentResponse:
        \"\"\"Main processing pipeline.\"\"\"
        # Pipeline: {{ agent.logic_flow }}
        
        {% if agent.has_memory %}
        # Retrieve relevant context
        context = self.recall_context(request, limit=3)
        {% endif %}
        
        # Core processing logic
        response_text = await self._generate_response(request{% if agent.has_memory %}, context{% endif %})
        
        {% if agent.bias_detection %}
        # Check for bias
        bias_check = self.check_bias(response_text)
        if bias_check["has_bias"]:
            logger.warning(f"Bias detected: {bias_check['bias_types']}")
            # Apply bias mitigation
            response_text = self._mitigate_bias(response_text, bias_check)
        {% endif %}
        
        {% if agent.emotional_tone != "neutral" %}
        # Apply emotional tone
        response_text = self.apply_emotional_tone(response_text, self.emotional_tone)
        {% endif %}
        
        # Format output
        formatted_response = self._format_output(response_text)
        
        return AgentResponse(
            message=formatted_response,
            success=True,
            data={
                "domain": self.domain,
                "tone": self.emotional_tone,
                {% if agent.has_memory %}
                "context_used": len(context),
                {% endif %}
                {% if agent.has_analytics %}
                "request_count": self.metrics["total_requests"] + 1
                {% endif %}
            }
        )
    
    async def _generate_response(self, request: str{% if agent.has_memory %}, context: List[Dict[str, Any]]{% endif %}) -> str:
        \"\"\"Generate response based on request and context.\"\"\"
        # Domain-specific response generation
        prompt = f\"\"\"Domain: {self.domain}
Purpose: {{ agent.purpose }}

User Request: {request}
{% if agent.has_memory %}
Relevant Context: {context}
{% endif %}

Generate a {self.emotional_tone} response that addresses the user's needs.\"\"\"
        
        # In production, this would call the LLM
        # For now, return a placeholder that demonstrates the agent's configuration
        return f"As a {{ agent.domain }} agent with {{ agent.emotional_tone }} tone, I'm here to help with {{ agent.purpose }}. [Response would be generated here based on the request]"
    
    def _format_output(self, response: str) -> str:
        \"\"\"Format output according to configured format.\"\"\"
        {% if agent.output_format == "bullet_points" %}
        # Convert to bullet points
        lines = response.split('. ')
        formatted = "\\n".join(f"• {line.strip()}" for line in lines if line.strip())
        return formatted
        {% elif agent.output_format == "json" %}
        # Convert to JSON format
        import json
        return json.dumps({
            "response": response,
            "metadata": {
                "agent": "{{ agent.display_name }}",
                "domain": self.domain,
                "format": "{{ agent.output_format }}"
            }
        }, indent=2)
        {% else %}
        # Default format
        return response
        {% endif %}
    
    {% if modules.methods %}
    # Module implementations
    {{ modules.methods | indent(4) }}
    {% endif %}
""")
        
        self.adk_adapter_template = Template("""\"\"\"ADK adapter for {{ agent.display_name }}.\"\"\"

from agents.{{ agent.name }}.{{ agent.module_name }} import {{ agent.class_name }}
from agents.adk_adapter import ADKAdapter

# Create root agent for ADK
root_agent = ADKAdapter.create_root_agent(
    agent_class={{ agent.class_name }},
    name="{{ agent.name }}",
    description="{{ agent.description }}",
    supports_concurrent=True
)

# Expose for ADK discovery
__all__ = ["root_agent"]
""")
    
    async def generate_agent(self, spec: AgentDesignSpec) -> GeneratedAgent:
        """Generate complete agent implementation from specification."""
        logger.info(f"Generating agent: {spec.name}")
        
        # Prepare template context
        context = self._prepare_template_context(spec)
        
        # Generate agent code
        agent_code = self.agent_template.render(**context)
        
        # Generate ADK adapter
        adk_code = self.adk_adapter_template.render(**context)
        
        # Generate config
        from .config_builder import ConfigBuilder
        config_builder = ConfigBuilder()
        config_code = config_builder.generate_config(spec)
        
        # Generate tests
        test_code = self._generate_test_code(spec)
        
        # Generate documentation
        documentation = self._generate_documentation(spec)
        
        # Generate deployment instructions
        from .deployment_builder import DeploymentBuilder
        deployment_builder = DeploymentBuilder()
        deployment_instructions = deployment_builder.generate_instructions(spec)
        
        return GeneratedAgent(
            agent_name=spec.name,
            agent_code=agent_code,
            config_code=config_code,
            tool_definitions=[],  # TODO: Add tool generation
            test_code=test_code,
            documentation=documentation,
            deployment_instructions=deployment_instructions
        )
    
    def _prepare_template_context(self, spec: AgentDesignSpec) -> Dict:
        """Prepare context for template rendering."""
        # Compose selected modules
        modules = self.module_registry.compose_modules(spec.selected_modules)
        
        # Determine which high-level features are needed
        has_memory = "memory_module" in spec.selected_modules
        has_analytics = "analytics_module" in spec.selected_modules
        has_security = "security_module" in spec.selected_modules
        
        # Generate capabilities list
        capabilities = spec.core_tasks + [
            f"{spec.domain} domain expertise",
            f"{spec.emotional_tone.title()} communication style",
            f"{spec.output_format.replace('_', ' ').title()} output formatting"
        ]
        
        # Build instruction
        instruction = f"""You are a {spec.domain} expert designed to {spec.purpose}.

Key characteristics:
- Domain: {spec.domain}
- Tone: {spec.emotional_tone}
- Output Format: {spec.output_format}

You follow these guidelines:
{chr(10).join(f"- {guideline}" for guideline in spec.ethical_guidelines)}

You handle these core tasks:
{chr(10).join(f"- {task}" for task in spec.core_tasks)}"""
        
        return {
            "agent": {
                "name": spec.name,
                "class_name": self._to_class_name(spec.name),
                "module_name": spec.name.replace('-', '_'),
                "display_name": spec.display_name,
                "description": spec.description,
                "domain": spec.domain,
                "purpose": spec.purpose,
                "instruction": instruction,
                "capabilities": capabilities,
                "emotional_tone": spec.emotional_tone,
                "output_format": spec.output_format,
                "logic_flow": spec.logic_flow,
                "bias_detection": spec.bias_detection,
                "has_memory": has_memory,
                "has_analytics": has_analytics,
                "has_security": has_security
            },
            "modules": modules
        }
    
    def _to_class_name(self, name: str) -> str:
        """Convert agent name to class name."""
        # Convert to PascalCase
        parts = name.replace('-', '_').split('_')
        return ''.join(part.capitalize() for part in parts) + "Agent"
    
    def _generate_test_code(self, spec: AgentDesignSpec) -> str:
        """Generate test code for the agent."""
        class_name = self._to_class_name(spec.name)
        
        return f"""\"\"\"Tests for {spec.display_name}.\"\"\"

import pytest
from agents.{spec.name}.{spec.name.replace('-', '_')} import {class_name}


@pytest.fixture
def agent():
    return {class_name}()


def test_agent_initialization(agent):
    \"\"\"Test agent initializes correctly.\"\"\"
    assert agent is not None
    assert agent.domain == "{spec.domain}"
    assert agent.emotional_tone == "{spec.emotional_tone}"


def test_agent_capabilities(agent):
    \"\"\"Test agent reports correct capabilities.\"\"\"
    capabilities = agent.get_capabilities()
    assert isinstance(capabilities, list)
    assert len(capabilities) > 0
    assert "{spec.domain} domain expertise" in capabilities


@pytest.mark.asyncio
async def test_process_request(agent):
    \"\"\"Test agent processes requests.\"\"\"
    response = await agent.process_request(
        "Test request for {spec.domain}",
        "test_session_123"
    )
    
    assert response is not None
    assert response.success is True
    assert response.message is not None
    assert len(response.message) > 0


@pytest.mark.asyncio  
async def test_error_handling(agent):
    \"\"\"Test agent handles errors gracefully.\"\"\"
    # Test with invalid input
    response = await agent.process_request(None, "test_session")
    assert response.success is False
"""
    
    def _generate_documentation(self, spec: AgentDesignSpec) -> str:
        """Generate documentation for the agent."""
        return f"""# {spec.display_name}

## Overview
{spec.description}

**Domain**: {spec.domain}  
**Purpose**: {spec.purpose}

## Capabilities
{chr(10).join(f"- {task}" for task in spec.core_tasks)}

## Configuration
- **Model**: {spec.model_preference}
- **Temperature**: {spec.temperature}
- **Output Format**: {spec.output_format}
- **Emotional Tone**: {spec.emotional_tone}

## Modules
{chr(10).join(f"- {module.replace('_', ' ').title()}" for module in spec.selected_modules)}

## Usage

### Basic Usage
```python
from agents.{spec.name} import root_agent

# Use with ADK
response = await root_agent.run("Your request here")
```

### Advanced Usage
```python
from agents.{spec.name}.{spec.name.replace('-', '_')} import {self._to_class_name(spec.name)}

agent = {self._to_class_name(spec.name)}()
response = await agent.process_request("Your request", "session_id")
```

## Safety & Ethics
{chr(10).join(f"- {guideline}" for guideline in spec.ethical_guidelines)}

## API Reference
See the generated code documentation for detailed API reference.
"""
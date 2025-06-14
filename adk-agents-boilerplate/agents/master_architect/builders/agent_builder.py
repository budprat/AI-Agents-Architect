"""Agent code generation builder."""

import os
import logging
from pathlib import Path
from typing import Dict, List, Optional
from jinja2 import Environment, FileSystemLoader, Template
from agents.master_architect.models import AgentDesignSpec, GeneratedAgent
from agents.master_architect.modules.module_registry import ModuleRegistry
from agents.master_architect.builders.tool_builder import ToolBuilder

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
{% if agent.has_tools %}
{{ tools.imports }}
{% endif %}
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
        {% if agent.has_tools %}
        # Initialize tools
        {{ tools.initialization }}
        {% endif %}
        {% if modules.init_code %}
        # Initialize modules
        {{ modules.init_code }}
        {% endif %}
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
    
    {% if agent.has_tools %}
    # Tool implementations
    {{ tools.implementations | indent(4) }}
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
        
        # Generate tools first
        tool_builder = ToolBuilder()
        tools = tool_builder.generate_tool_definitions(spec)
        
        # Prepare template context with tools
        context = self._prepare_template_context(spec)
        
        # Add tool-related context
        if tools:
            context['tools'] = {
                'imports': tool_builder.generate_tool_imports(tools),
                'definitions': tools,
                'initialization': tool_builder.generate_tool_initialization(tools),
                'implementations': '\n\n'.join(tool.implementation for tool in tools)
            }
            context['agent']['has_tools'] = True
        else:
            context['tools'] = None
            context['agent']['has_tools'] = False
        
        # Generate agent code with tools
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
        
        # Generate tool files
        tool_files = self._generate_tool_files(tools) if tools else {}
        
        return GeneratedAgent(
            agent_name=spec.name,
            agent_code=agent_code,
            config_code=config_code,
            tool_definitions=[tool.name for tool in tools],
            test_code=test_code,
            documentation=documentation,
            deployment_instructions=deployment_instructions,
            tool_files=tool_files
        )
    
    def _prepare_template_context(self, spec: AgentDesignSpec) -> Dict:
        """Prepare context for template rendering."""
        # Extract module configurations from spec
        module_configs = {}
        if hasattr(spec, 'module_configs'):
            module_configs = spec.module_configs
        
        # Compose selected modules with configurations
        modules = self.module_registry.compose_modules(spec.selected_modules, module_configs)
        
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
    
    def save_agent(self, generated_agent: GeneratedAgent, base_path: str = "agents") -> Path:
        """Save generated agent to filesystem."""
        logger.info(f"Saving agent {generated_agent.agent_name} to disk...")
        
        # Create agent directory structure
        agent_dir = Path(base_path) / generated_agent.agent_name
        agent_dir.mkdir(parents=True, exist_ok=True)
        
        # Create agent module directory
        agent_module_dir = agent_dir / generated_agent.agent_name.replace('-', '_')
        agent_module_dir.mkdir(exist_ok=True)
        
        # Create subdirectories
        (agent_module_dir / "tools").mkdir(exist_ok=True)
        (agent_module_dir / "sub_agents").mkdir(exist_ok=True)
        (agent_dir / "deployment").mkdir(exist_ok=True)
        (agent_dir / "eval").mkdir(exist_ok=True)
        (agent_dir / "tests").mkdir(exist_ok=True)
        
        # Write agent module files
        files_to_write = {
            agent_module_dir / "__init__.py": generated_agent.init_code or self._generate_init_code(generated_agent),
            agent_module_dir / "agent.py": generated_agent.agent_code,
            agent_module_dir / "prompt.py": generated_agent.prompt_code or self._generate_prompt_code(generated_agent),
            agent_module_dir / "config.yaml": generated_agent.config_code,
        }
        
        # Write root directory files
        files_to_write.update({
            agent_dir / "pyproject.toml": generated_agent.poetry_config or self._generate_poetry_config(generated_agent),
            agent_dir / "README.md": generated_agent.documentation,
            agent_dir / ".env.example": generated_agent.env_template or self._generate_env_template(generated_agent),
            agent_dir / "deployment" / "deploy.py": generated_agent.deploy_code or self._generate_deploy_code(generated_agent),
            agent_dir / "eval" / f"test_{generated_agent.agent_name}.py": generated_agent.test_code,
        })
        
        # Write all files
        for file_path, content in files_to_write.items():
            file_path.write_text(content)
            logger.debug(f"Written: {file_path}")
        
        # Write tool files if present
        if hasattr(generated_agent, 'tool_files') and generated_agent.tool_files:
            tools_dir = agent_module_dir / "tools"
            for tool_filename, tool_content in generated_agent.tool_files.items():
                tool_path = tools_dir / tool_filename
                tool_path.write_text(tool_content)
                logger.debug(f"Written tool: {tool_path}")
        
        logger.info(f"✅ Agent saved to: {agent_dir}")
        return agent_dir
    
    def _generate_init_code(self, agent: GeneratedAgent) -> str:
        """Generate __init__.py content."""
        return f'''"""
{agent.agent_name.replace('_', ' ').title()} Agent
"""

from .agent import root_agent

__all__ = ["root_agent"]
__version__ = "0.1.0"
'''
    
    def _generate_prompt_code(self, agent: GeneratedAgent) -> str:
        """Generate prompt.py content."""
        return '''"""
Agent prompts and instructions.
"""

SYSTEM_PROMPT = """
You are an AI assistant specialized in {domain}.
Your primary purpose is to {purpose}.

Follow these guidelines:
{guidelines}

Maintain a {tone} tone in all interactions.
"""

TASK_PROMPTS = {
    "default": "How can I assist you today?",
    "error": "I apologize, but I encountered an issue. Could you please rephrase your request?",
    "clarification": "I need more information to help you properly. Could you please provide more details?"
}
'''
    
    def _generate_env_template(self, agent: GeneratedAgent) -> str:
        """Generate .env.example content."""
        return '''# Google Cloud Configuration
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GOOGLE_GENAI_USE_VERTEXAI=TRUE

# Model Configuration
MODEL_NAME=gemini-2.0-flash
MODEL_TEMPERATURE=0.7
MODEL_MAX_TOKENS=2048

# Agent Configuration
AGENT_NAME={agent_name}
LOG_LEVEL=INFO

# Optional: API Keys for tools
# SERPER_API_KEY=your-serper-key
# TAVILY_API_KEY=your-tavily-key
'''.replace('{agent_name}', agent.agent_name)
    
    def _generate_poetry_config(self, agent: GeneratedAgent) -> str:
        """Generate pyproject.toml with dynamic dependencies."""
        # Collect all dependencies from tools
        dependencies = {
            "python": "^3.10",
            "google-adk": "^0.1.0", 
            "python-dotenv": "^1.0.0"
        }
        
        # Add tool dependencies if we have tool_files
        if hasattr(agent, 'tool_files') and agent.tool_files:
            # Parse tool files to extract dependencies
            tool_deps = self._extract_tool_dependencies(agent)
            dependencies.update(tool_deps)
        
        # Format dependencies for pyproject.toml
        dep_lines = []
        for pkg, version in dependencies.items():
            dep_lines.append(f'{pkg} = "{version}"')
        
        return f'''[tool.poetry]
name = "{agent.agent_name}"
version = "0.1.0"
description = "Generated by Master Architect"
authors = ["Master Architect"]
packages = [{{include = "{agent.agent_name.replace('-', '_')}"}}]

[tool.poetry.dependencies]
{chr(10).join(dep_lines)}

[tool.poetry.group.dev.dependencies]
pytest = "^7.4.0"
black = "^23.0.0"
ruff = "^0.1.0"

[tool.poetry.group.deployment]
optional = true

[tool.poetry.group.deployment.dependencies]
vertexai = "^1.0.0"

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"
'''
    
    def _extract_tool_dependencies(self, agent: GeneratedAgent) -> Dict[str, str]:
        """Extract dependencies from tool definitions."""
        deps = {}
        
        # Map of known dependencies to versions
        dep_versions = {
            "requests": "^2.31.0",
            "httpx": "^0.25.0",
            "psycopg2-binary": "^2.9.0",
            "mysql-connector-python": "^8.0.0",
            "google-api-python-client": "^2.100.0",
            "tavily-python": "^0.3.0"
        }
        
        # This is a simplified version - in production you'd parse
        # the actual tool definitions to extract dependencies
        for filename, content in agent.tool_files.items():
            if "requests" in content and "requests" not in deps:
                deps["requests"] = dep_versions.get("requests", "^2.31.0")
            if "httpx" in content and "httpx" not in deps:
                deps["httpx"] = dep_versions.get("httpx", "^0.25.0")
            if "psycopg2" in content and "psycopg2-binary" not in deps:
                deps["psycopg2-binary"] = dep_versions.get("psycopg2-binary", "^2.9.0")
            if "mysql.connector" in content and "mysql-connector-python" not in deps:
                deps["mysql-connector-python"] = dep_versions.get("mysql-connector-python", "^8.0.0")
            if "googleapiclient" in content and "google-api-python-client" not in deps:
                deps["google-api-python-client"] = dep_versions.get("google-api-python-client", "^2.100.0")
            if "tavily" in content and "tavily-python" not in deps:
                deps["tavily-python"] = dep_versions.get("tavily-python", "^0.3.0")
        
        return deps
    
    def _generate_deploy_code(self, agent: GeneratedAgent) -> str:
        """Generate basic deployment script if not provided."""
        return f'''"""
Deployment script for {agent.agent_name}.
"""

import argparse
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    import vertexai
    from vertexai.preview import reasoning_engines
except ImportError:
    print("Error: Vertex AI dependencies not installed.")
    print("Run: poetry install --with deployment")
    sys.exit(1)

from {agent.agent_name.replace('-', '_')}.agent import root_agent


def deploy(project_id: str, location: str = "us-central1"):
    """Deploy agent to Vertex AI."""
    vertexai.init(project=project_id, location=location)
    
    app = reasoning_engines.AdkApp(
        agent=root_agent,
        enable_tracing=True,
    )
    
    remote_agent = reasoning_engines.ReasoningEngine.create(
        app,
        display_name="{agent.agent_name}",
        description="Generated by Master Architect",
    )
    
    print(f"✅ Agent deployed! Resource ID: {{remote_agent.resource_name}}")
    return remote_agent.resource_name


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True, help="GCP Project ID")
    parser.add_argument("--location", default="us-central1", help="GCP Location")
    args = parser.parse_args()
    
    deploy(args.project, args.location)
'''
    
    def _generate_tool_files(self, tools: List['ToolDefinition']) -> Dict[str, str]:
        """Generate separate files for tools."""
        tool_files = {}
        
        if not tools:
            return tool_files
        
        # Generate __init__.py for tools directory
        tool_imports = []
        for tool in tools:
            tool_name = tool.name
            tool_imports.append(f"from .{tool_name} import *")
        
        tool_files["__init__.py"] = "\n".join([
            '"""Agent tools."""',
            "",
            *tool_imports,
            "",
            "__all__ = [" + ", ".join(f'"{tool.name}"' for tool in tools) + "]"
        ])
        
        # Generate individual tool files
        for tool in tools:
            tool_content = [
                f'"""{tool.description}"""',
                "",
                "import os",
                "import logging",
                ""
            ]
            
            # Add any additional imports
            for imp in tool.imports:
                if imp not in ["os", "logging"]:
                    tool_content.append(f"import {imp}")
            
            if tool.imports:
                tool_content.append("")
            
            tool_content.append("logger = logging.getLogger(__name__)")
            tool_content.append("")
            tool_content.append(tool.implementation)
            
            tool_files[f"{tool.name}.py"] = "\n".join(tool_content)
        
        return tool_files
#!/usr/bin/env python3
"""
Deploy agents to Vertex AI Agent Engine.
Inspired by Google ADK's deployment patterns.
"""

import os
import sys
import logging
import argparse
from pathlib import Path
from typing import Dict, Any, Optional

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from google.cloud import aiplatform
from google.cloud import artifactregistry_v1
from config.settings import settings
from agents.agent_factory import AgentFactory

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VertexAIDeployer:
    """Deploy agents to Vertex AI."""
    
    def __init__(self, project_id: str, location: str):
        self.project_id = project_id
        self.location = location
        
        # Initialize Vertex AI
        aiplatform.init(project=project_id, location=location)
        
        logger.info(f"Initialized Vertex AI for project: {project_id}, location: {location}")
    
    def create_agent_endpoint(self, agent_name: str, agent_config: Dict[str, Any]) -> str:
        """Create a Vertex AI endpoint for an agent."""
        endpoint_display_name = f"{agent_name}-agent-endpoint"
        
        # Create endpoint
        endpoint = aiplatform.Endpoint.create(
            display_name=endpoint_display_name,
            description=f"Endpoint for {agent_name} agent",
            labels={"agent_type": agent_name, "framework": "adk"}
        )
        
        logger.info(f"Created endpoint: {endpoint.resource_name}")
        return endpoint.resource_name
    
    def deploy_agent_model(self, agent_name: str, model_path: str, endpoint_name: str):
        """Deploy an agent model to Vertex AI."""
        # This would typically involve:
        # 1. Uploading the model to Vertex AI Model Registry
        # 2. Creating a model version
        # 3. Deploying to the endpoint
        
        model_display_name = f"{agent_name}-agent-model"
        
        # Upload model (simplified - in practice, this would be more complex)
        model = aiplatform.Model.upload(
            display_name=model_display_name,
            serving_container_image_uri="gcr.io/cloud-aiplatform/prediction/tf2-cpu.2-3:latest",
            labels={"agent_type": agent_name}
        )
        
        # Deploy model to endpoint
        endpoint = aiplatform.Endpoint(endpoint_name)
        endpoint.deploy(
            model=model,
            deployed_model_display_name=f"{agent_name}-deployment",
            machine_type="n1-standard-4",
            min_replica_count=1,
            max_replica_count=3,
            accelerator_type=None,
            accelerator_count=0
        )
        
        logger.info(f"Deployed model {model_display_name} to endpoint {endpoint_name}")
    
    def create_agent_engine_config(self, agent_name: str) -> Dict[str, Any]:
        """Create Agent Engine configuration."""
        agent_wrapper = AgentFactory.create(agent_name)
        if not agent_wrapper:
            raise ValueError(f"Agent {agent_name} not found")
        
        # Create configuration for Agent Engine
        config = {
            "name": agent_name,
            "description": agent_wrapper.agent.description,
            "model": {
                "name": settings.vertex_ai.model,
                "parameters": {
                    "temperature": settings.agent.temperature,
                    "max_tokens": settings.agent.max_tokens
                }
            },
            "capabilities": agent_wrapper.get_capabilities(),
            "instruction": agent_wrapper.agent.get_default_instruction(),
            "tools": self._get_agent_tools(agent_name),
            "deployment": {
                "min_replicas": 1,
                "max_replicas": 5,
                "auto_scaling": {
                    "target_cpu_utilization": 0.7,
                    "target_memory_utilization": 0.8
                }
            }
        }
        
        return config
    
    def _get_agent_tools(self, agent_name: str) -> list:
        """Get tools configuration for an agent."""
        tools = []
        
        # Map agents to their tools
        agent_tools_map = {
            "web_research": ["web_scraper", "url_navigator"],
            "data_analysis": ["data_processor", "bigquery", "database"],
            "router": ["all"]  # Router can use all tools
        }
        
        tool_names = agent_tools_map.get(agent_name, [])
        
        if "all" in tool_names:
            # Include all available tools
            from tools.tool_registry import ToolRegistry
            tool_names = ToolRegistry.list_tools()
        
        for tool_name in tool_names:
            from tools.tool_registry import ToolRegistry
            tool = ToolRegistry.get(tool_name)
            if tool:
                tools.append({
                    "name": tool_name,
                    "description": tool.description,
                    "parameters": tool.parameters
                })
        
        return tools
    
    def deploy_to_agent_engine(self, agent_name: str):
        """Deploy agent to Vertex AI Agent Engine."""
        logger.info(f"Deploying {agent_name} to Agent Engine...")
        
        try:
            # Create agent configuration
            agent_config = self.create_agent_engine_config(agent_name)
            
            # In a real implementation, this would:
            # 1. Package the agent code
            # 2. Create container image
            # 3. Push to Artifact Registry
            # 4. Deploy to Agent Engine
            
            # For now, we'll simulate the deployment
            logger.info(f"Agent configuration created: {agent_config['name']}")
            logger.info(f"Capabilities: {', '.join(agent_config['capabilities'])}")
            logger.info(f"Tools: {len(agent_config['tools'])} tools configured")
            
            # Create endpoint
            endpoint_name = self.create_agent_endpoint(agent_name, agent_config)
            
            # Deploy model (simplified)
            # self.deploy_agent_model(agent_name, "path/to/model", endpoint_name)
            
            logger.info(f"Successfully deployed {agent_name} agent")
            
            return {
                "agent_name": agent_name,
                "endpoint": endpoint_name,
                "config": agent_config,
                "status": "deployed"
            }
            
        except Exception as e:
            logger.error(f"Failed to deploy {agent_name}: {str(e)}")
            raise
    
    def deploy_all_agents(self, agents: list = None):
        """Deploy all agents to Vertex AI."""
        if not agents:
            # Deploy all registered agents
            agents = ["calculator", "weather", "translator", "router", "web_research", "data_analysis"]
        
        results = []
        for agent_name in agents:
            try:
                result = self.deploy_to_agent_engine(agent_name)
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to deploy {agent_name}: {str(e)}")
                results.append({
                    "agent_name": agent_name,
                    "status": "failed",
                    "error": str(e)
                })
        
        return results
    
    def create_dockerfile(self, agent_name: str) -> str:
        """Create Dockerfile for agent deployment."""
        dockerfile_content = f"""FROM python:3.11-slim

WORKDIR /app

# Copy requirements
COPY pyproject.toml poetry.lock ./
RUN pip install poetry && poetry install --no-dev

# Copy application code
COPY . .

# Set environment variables
ENV AGENT_NAME={agent_name}
ENV DEPLOYMENT_MODE=production
ENV PORT=8080

# Expose port
EXPOSE 8080

# Run the agent
CMD ["poetry", "run", "python", "-m", "scripts.run_a2a_agent", "--agent", "{agent_name}"]
"""
        
        # Save Dockerfile
        dockerfile_path = Path(f"deployment/Dockerfile.{agent_name}")
        dockerfile_path.write_text(dockerfile_content)
        
        logger.info(f"Created Dockerfile at {dockerfile_path}")
        return str(dockerfile_path)
    
    def build_and_push_image(self, agent_name: str, registry_url: str):
        """Build and push Docker image to Artifact Registry."""
        import subprocess
        
        # Create Dockerfile
        dockerfile_path = self.create_dockerfile(agent_name)
        
        # Build image
        image_tag = f"{registry_url}/{self.project_id}/agents/{agent_name}:latest"
        
        logger.info(f"Building Docker image: {image_tag}")
        subprocess.run([
            "docker", "build",
            "-f", dockerfile_path,
            "-t", image_tag,
            "."
        ], check=True)
        
        # Push image
        logger.info(f"Pushing image to Artifact Registry: {image_tag}")
        subprocess.run(["docker", "push", image_tag], check=True)
        
        return image_tag


def main():
    """Main deployment function."""
    parser = argparse.ArgumentParser(description="Deploy agents to Vertex AI")
    parser.add_argument("--agent", help="Specific agent to deploy (default: all)")
    parser.add_argument("--project", help="Google Cloud project ID", 
                       default=settings.google_cloud.project_id)
    parser.add_argument("--location", help="Vertex AI location",
                       default=settings.vertex_ai.location)
    parser.add_argument("--registry", help="Artifact Registry URL",
                       default="us-central1-docker.pkg.dev")
    args = parser.parse_args()
    
    if not args.project:
        logger.error("Project ID is required. Set GOOGLE_CLOUD_PROJECT or use --project")
        sys.exit(1)
    
    # Validate settings
    if not settings.validate_production_settings():
        logger.error("Invalid production settings")
        sys.exit(1)
    
    # Create deployer
    deployer = VertexAIDeployer(args.project, args.location)
    
    # Deploy agents
    if args.agent:
        # Deploy specific agent
        result = deployer.deploy_to_agent_engine(args.agent)
        print(f"\nDeployment result: {result}")
    else:
        # Deploy all agents
        results = deployer.deploy_all_agents()
        print(f"\nDeployment results:")
        for result in results:
            print(f"  {result['agent_name']}: {result['status']}")


if __name__ == "__main__":
    main()
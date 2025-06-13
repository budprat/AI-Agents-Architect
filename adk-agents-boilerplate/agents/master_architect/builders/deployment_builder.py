"""Deployment package builder."""

from agents.master_architect.models import AgentDesignSpec


class DeploymentBuilder:
    """Generates deployment packages and instructions."""
    
    def generate_instructions(self, spec: AgentDesignSpec) -> str:
        """Generate deployment instructions."""
        return f"""# Deployment Instructions for {spec.display_name}

## Prerequisites
- Python 3.10+
- Google ADK installed
- Required dependencies installed

## Deployment Steps

### 1. Local Testing
```bash
# Navigate to project root
cd /path/to/adk-agents-boilerplate

# Test the agent
python run_agent.py --agent {spec.name}

# Run unit tests
pytest tests/test_{spec.name}_agent.py -v
```

### 2. ADK Integration
```bash
# Verify ADK can discover the agent
adk list

# Run with ADK
adk agent {spec.name}
```

### 3. API Server Deployment
```bash
# Start the ADK API server
python scripts/run_adk_api_server.py

# The agent is now available at:
# http://localhost:5000/agents/{spec.name}
```

### 4. Cloud Deployment (Google Cloud)
```bash
# Configure gcloud
gcloud config set project YOUR_PROJECT_ID

# Deploy to Cloud Run
gcloud run deploy {spec.name}-agent \\
    --source . \\
    --region us-central1 \\
    --allow-unauthenticated
```

### 5. Configuration

Edit configuration in:
- `agents/{spec.name}/config.py` - Agent-specific settings
- `config/settings.py` - Global settings
- `.env` - Environment variables

### 6. Monitoring

Monitor your agent:
- Logs: Check `logs/{spec.name}_agent.log`
- Metrics: View in `GET /agents/{spec.name}/metrics`
- Health: Check `GET /agents/{spec.name}/health`

## Environment Variables

Set these environment variables:
```bash
export GOOGLE_API_KEY=your_api_key
export ANTHROPIC_API_KEY=your_api_key  # Optional
export OPENAI_API_KEY=your_api_key     # Optional
```

## Troubleshooting

### Agent not found
- Ensure `__init__.py` exists in agent directory
- Check that `root_agent` is exported in `agent.py`
- Restart the API server

### Import errors
- Run `pip install -r requirements.txt`
- Check Python path includes project root

### Performance issues
- Adjust `temperature` in config
- Enable caching if available
- Check model selection

## Next Steps

1. Monitor agent performance
2. Collect user feedback
3. Iterate on prompts and configuration
4. Add custom tools as needed
5. Scale based on usage patterns

For support, see documentation or create an issue.
"""
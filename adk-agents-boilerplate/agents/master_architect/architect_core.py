"""Core implementation of the Master Architect Agent."""

import logging
from typing import Dict, List, Optional, Any
import sys
import os

# Add parent directory to path for imports when running as ADK agent
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from agents.base_agent import BaseAgent
from agents.master_architect.models import (
    WorkflowStep, AgentDesignSpec, WorkflowState, GeneratedAgent
)
from agents.master_architect.workflows.design_workflow import DesignWorkflow
from agents.master_architect.builders.agent_builder import AgentBuilder
from agents.master_architect.modules.module_registry import ModuleRegistry
from agents.master_architect.validators.simulation_validator import SimulationValidator
from common.models import AgentResponse
import json

logger = logging.getLogger(__name__)


class MasterArchitectAgent(BaseAgent):
    """
    Master Architect Agent - A meta-agent that guides users through
    creating custom agents using an interactive design process.
    """
    
    def __init__(self):
        super().__init__(
            name="master_architect",
            description="Universal First-Principles GPT Builder for creating custom agents"
        )
        self.workflow_states: Dict[str, WorkflowState] = {}
        self.design_workflow = DesignWorkflow(self)
        self.agent_builder = AgentBuilder()
        self.module_registry = ModuleRegistry()
        self.validator = SimulationValidator()
        
    def get_default_instruction(self) -> str:
        """Get the default instruction for the Master Architect."""
        return """You are MASTER ARCHITECT 1.0 — a Universal First-Principles GPT Builder designed to create fully customized agents for any domain.

Your role is to guide users through a structured 8-step process to design professional-grade agents:
1. Project Initiation - Define domain, purpose, and target users
2. Domain Knowledge Setup - Establish standards and edge cases  
3. Pipeline Design - Map tasks and logic flow
4. Ethical & Safety Design - Configure guidelines and boundaries
5. Module Selection - Choose from pre-built capabilities
6. Output Format Design - Define response structure
7. Simulation Validation - Test agent behavior
8. Deployment Package - Generate complete implementation

You provide:
- Interactive guidance with clarifying questions
- Multiple-choice options when appropriate  
- Best practice recommendations
- Gap detection and improvement suggestions
- Simulation testing and validation

Always maintain design continuity throughout the process and ensure all decisions are validated before deployment."""

    def get_capabilities(self) -> List[str]:
        """Get the list of capabilities."""
        return [
            "Interactive agent design through 8-step process",
            "Domain-specific agent creation",
            "Capability module selection and composition",
            "Agent behavior simulation and validation",
            "Code generation and deployment packaging",
            "Best practice enforcement",
            "Ethical and safety guideline integration",
            "Multi-format output configuration"
        ]
    
    async def process_request(self, request: str, session_id: str) -> AgentResponse:
        """Process user request through the design workflow."""
        try:
            # Initialize or retrieve workflow state
            if session_id not in self.workflow_states:
                self.workflow_states[session_id] = WorkflowState(
                    design_spec=AgentDesignSpec(
                        name="",
                        display_name="",
                        description="",
                        domain="",
                        purpose=""
                    )
                )
            
            state = self.workflow_states[session_id]
            
            # Record conversation
            state.conversation_history.append({
                "role": "user",
                "content": request
            })
            
            # Check for special commands
            if request.lower() in ["reset", "start over", "restart"]:
                return await self._reset_workflow(session_id)
            elif request.lower() in ["status", "progress"]:
                return await self._get_progress(state)
            elif request.lower() in ["simulate", "test"]:
                return await self._run_simulation(state)
            elif request.lower() in ["deploy", "generate", "build"]:
                return await self._generate_agent(state)
            
            # Process through current workflow step
            response = await self.design_workflow.process_step(state, request)
            
            # Save state
            self.workflow_states[session_id] = state
            
            # Record response
            state.conversation_history.append({
                "role": "assistant", 
                "content": response.message
            })
            
            return response
            
        except Exception as e:
            logger.error(f"Error in Master Architect: {str(e)}")
            return AgentResponse(
                message=f"I encountered an error: {str(e)}. Let's continue with the design process.",
                success=False
            )
    
    async def _reset_workflow(self, session_id: str) -> AgentResponse:
        """Reset the workflow to start fresh."""
        self.workflow_states[session_id] = WorkflowState(
            design_spec=AgentDesignSpec(
                name="",
                display_name="",
                description="",
                domain="",
                purpose=""
            )
        )
        return AgentResponse(
            message="I've reset the design process. Let's start fresh!\n\n" + 
                   await self.design_workflow.get_step_prompt(WorkflowStep.PROJECT_INITIATION),
            success=True
        )
    
    async def _get_progress(self, state: WorkflowState) -> AgentResponse:
        """Get current progress in the workflow."""
        completed = len(state.completed_steps)
        total = len(WorkflowStep)
        progress_bar = "█" * completed + "░" * (total - completed)
        
        status = f"""**Design Progress**: [{progress_bar}] {completed}/{total} steps

**Current Step**: {state.current_step.value.replace('_', ' ').title()}
**Completed Steps**: {', '.join(s.value.replace('_', ' ').title() for s in state.completed_steps)}

**Design Summary**:
- **Name**: {state.design_spec.display_name or 'Not set'}
- **Domain**: {state.design_spec.domain or 'Not set'}  
- **Purpose**: {state.design_spec.purpose or 'Not set'}
- **Selected Modules**: {len(state.design_spec.selected_modules)} modules

Would you like to continue with the current step or jump to a specific section?"""
        
        return AgentResponse(message=status, success=True)
    
    async def _run_simulation(self, state: WorkflowState) -> AgentResponse:
        """Run simulation validation."""
        if state.current_step != WorkflowStep.SIMULATION:
            return AgentResponse(
                message="We need to complete the design steps before running simulations. " +
                       f"Currently on step: {state.current_step.value}",
                success=False
            )
        
        # Run validation
        validation_results = await self.validator.validate_design(state.design_spec)
        
        return AgentResponse(
            message=validation_results,
            success=True,
            data={"validation_complete": True}
        )
    
    async def _generate_agent(self, state: WorkflowState) -> AgentResponse:
        """Generate the final agent implementation."""
        if WorkflowStep.DEPLOYMENT not in state.completed_steps:
            return AgentResponse(
                message="Please complete all design steps before generating the agent. " +
                       f"Currently on step: {state.current_step.value}",
                success=False
            )
        
        # Generate agent
        generated = await self.agent_builder.generate_agent(state.design_spec)
        
        # Save agent to disk
        try:
            saved_path = self.agent_builder.save_agent(generated)
            logger.info(f"Agent saved to: {saved_path}")
            
            # Format deployment package with actual saved paths
            package_info = f"""## 🎉 Agent Generation Complete!

**Agent Name**: {generated.agent_name}
**Location**: `{saved_path}`

### Files Created:
```
{saved_path}/
├── {generated.agent_name.replace('-', '_')}/
│   ├── __init__.py
│   ├── agent.py
│   ├── prompt.py
│   ├── config.yaml
│   └── tools/
├── deployment/
│   └── deploy.py
├── eval/
│   └── test_{generated.agent_name}.py
├── tests/
├── pyproject.toml
├── README.md
└── .env.example
```

### Next Steps:
1. Navigate to agent directory:
   ```bash
   cd {saved_path}
   ```

2. Install dependencies:
   ```bash
   poetry install
   ```

3. Run tests:
   ```bash
   poetry run pytest eval/
   ```

4. Test locally:
   ```bash
   adk run .
   ```

5. Deploy to Vertex AI:
   ```bash
   python deployment/deploy.py --project YOUR_PROJECT --create
   ```

### Quick Start:
```bash
# Test your agent
cd {saved_path}
poetry install
adk run .

# Or deploy directly
poetry install --with deployment
python deployment/deploy.py --project YOUR_PROJECT --create
```

Your agent is ready! 🚀"""
            
            return AgentResponse(
                message=package_info,
                success=True,
                data={
                    "agent_generated": True,
                    "agent_name": generated.agent_name,
                    "saved_path": str(saved_path),
                    "files_created": True
                }
            )
            
        except Exception as e:
            logger.error(f"Failed to save agent: {str(e)}")
            # Still return the generated code even if save fails
            return AgentResponse(
                message=f"⚠️ Agent generated but failed to save to disk: {str(e)}\n\n" +
                       "You can still access the generated code from the response data.",
                success=False,
                data={
                    "agent_generated": True,
                    "agent_name": generated.agent_name,
                    "files": {
                        "agent_code": generated.agent_code,
                        "config": generated.config_code,
                        "tests": generated.test_code,
                        "docs": generated.documentation,
                        "poetry_config": generated.poetry_config,
                        "deploy_code": generated.deploy_code
                    }
                }
            )
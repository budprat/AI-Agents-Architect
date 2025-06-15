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
from agents.master_architect.workflows.state_graph_workflow import StateGraphWorkflow
from agents.master_architect.builders.agent_builder import AgentBuilder
from agents.master_architect.modules.module_registry import ModuleRegistry
from agents.master_architect.validators.simulation_validator import SimulationValidator
from agents.master_architect.requirements_mapper import RequirementsMapper
from common.models import AgentResponse
import json

logger = logging.getLogger(__name__)


class MasterArchitectAgent(BaseAgent):
    """
    Master Architect Agent - A meta-agent that guides users through
    creating custom agents using an interactive design process.
    """
    
    def __init__(self, use_state_graph: bool = True):
        super().__init__(
            name="master_architect",
            description="Universal First-Principles GPT Builder for creating custom agents"
        )
        self.workflow_states: Dict[str, WorkflowState] = {}
        self.design_workflow = DesignWorkflow(self)
        self.state_graph_workflow = StateGraphWorkflow(self) if use_state_graph else None
        self.agent_builder = AgentBuilder()
        self.module_registry = ModuleRegistry()
        self.validator = SimulationValidator()
        self.requirements_mapper = RequirementsMapper()
        self.use_state_graph = use_state_graph
        self.state_graph_states: Dict[str, Dict[str, Any]] = {}  # For StateGraph workflow
        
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
            # Check if we should use StateGraph workflow
            if self.use_state_graph and self.state_graph_workflow:
                return await self._process_with_state_graph(request, session_id)
            
            # Otherwise use traditional workflow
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
            elif request.lower().startswith("quick:") or request.lower().startswith("fast:"):
                return await self._quick_create_agent(session_id, request)
            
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
    
    async def _process_with_state_graph(self, request: str, session_id: str) -> AgentResponse:
        """Process request using the StateGraph workflow."""
        try:
            # Initialize state if needed
            if session_id not in self.state_graph_states:
                self.state_graph_states[session_id] = {
                    "session_id": session_id,
                    "messages": [],
                    "phase_status": {},
                    "design_decisions": [],
                    "user_approvals": {}
                }
            
            # Get current state
            current_state = self.state_graph_states[session_id]
            
            # Process through StateGraph workflow
            result = await self.state_graph_workflow.process_request(current_state, request)
            
            # Update saved state
            self.state_graph_states[session_id] = result
            
            # Extract response from messages
            response_message = ""
            if result.get("messages"):
                # Get the last assistant message
                for msg in reversed(result.get("messages", [])):
                    if msg.get("role") == "assistant":
                        response_message = msg.get("content", "")
                        break
            
            if not response_message:
                response_message = "Processing your request..."
            
            # Check if we've reached the end
            deployment_complete = result.get("phase_status", {}).get("deployment") == "complete"
            
            return AgentResponse(
                message=response_message,
                status="success",
                data={
                    "current_phase": result.get("current_phase", "initiation"),
                    "completed_phases": [
                        phase for phase, status in result.get("phase_status", {}).items()
                        if status == "complete"
                    ],
                    "locked_decisions": len(result.get("design_decisions", [])),
                    "deployment_complete": deployment_complete,
                    "sacred_continuity": True
                }
            )
            
        except Exception as e:
            logger.error(f"StateGraph workflow error: {str(e)}")
            return AgentResponse(
                message=f"Error in StateGraph workflow: {str(e)}",
                status="error",
                data={"error": str(e)}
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
    
    async def _quick_create_agent(self, session_id: str, request: str) -> AgentResponse:
        """Quick create an agent using natural language requirements mapping."""
        try:
            # Extract the natural language description
            description = request.split(":", 1)[1].strip() if ":" in request else request
            
            # Map requirements
            try:
                mapped_requirements = await self.requirements_mapper.map_requirements(
                    request=description,
                    context={"mode": "quick_create"}
                )
            except ValueError as e:
                # Handle clarification needs
                return AgentResponse(
                    message=f"I need some clarification to create your agent:\n\n{str(e)}\n\n" +
                           "Please provide more details or use the full workflow for a guided process.",
                    success=False
                )
            
            # Create design spec from mapped requirements
            state = self.workflow_states.get(session_id, WorkflowState(
                design_spec=AgentDesignSpec(
                    name="",
                    display_name="",
                    description="",
                    domain="",
                    purpose=""
                )
            ))
            
            # Extract agent name from description
            import re
            name_match = re.search(r'(?:create|build|make)\s+(?:a|an)\s+(\w+)', description.lower())
            agent_name = name_match.group(1) if name_match else "custom_agent"
            
            # Populate design spec
            state.design_spec.name = agent_name.lower().replace(" ", "_")
            state.design_spec.display_name = agent_name.title()
            state.design_spec.description = description
            state.design_spec.domain = mapped_requirements.intents[0] if mapped_requirements.intents else "general"
            state.design_spec.purpose = f"Agent created from: {description[:100]}..."
            
            # Set core tasks based on capabilities
            state.design_spec.core_tasks = mapped_requirements.capabilities
            
            # Set modules (as list of module IDs)
            state.design_spec.selected_modules = [
                f"{m.type}_{m.name}"
                for m in mapped_requirements.modules
            ]
            
            # Store module configurations separately
            state.design_spec.module_configs = {
                f"{m.type}_{m.name}": m.config
                for m in mapped_requirements.modules
            }
            
            # Apply constraints
            if "safety" in mapped_requirements.constraints:
                state.design_spec.ethical_guidelines.extend([
                    f"Safety constraint: {k}={v}" 
                    for k, v in mapped_requirements.constraints["safety"].items()
                ])
            
            if "performance" in mapped_requirements.constraints:
                # Store performance constraints in metadata
                state.design_spec.temperature = 0.5 if mapped_requirements.constraints["performance"].get("optimization_level") == "high" else 0.7
            
            # Mark all steps as completed for quick create
            state.completed_steps = list(WorkflowStep)
            state.current_step = WorkflowStep.DEPLOYMENT
            
            # Save state
            self.workflow_states[session_id] = state
            
            # Generate agent
            generated = await self.agent_builder.generate_agent(state.design_spec)
            
            # Prepare response
            validation_info = mapped_requirements.metadata.get("validation", {})
            
            response_message = f"""## 🚀 Quick Agent Created!

**Natural Language Request**: "{description}"

### Mapped Technical Requirements:
- **Intents**: {', '.join(mapped_requirements.intents)}
- **Capabilities**: {', '.join(mapped_requirements.capabilities[:5])}{'...' if len(mapped_requirements.capabilities) > 5 else ''}
- **Modules**: {len(mapped_requirements.modules)} modules selected
- **Constraints Applied**: {', '.join(mapped_requirements.constraints.keys())}

### Validation Status:
- **Valid**: {'✅ Yes' if validation_info.is_valid else '❌ No'}
{('- **Issues**: ' + ', '.join(validation_info.issues)) if hasattr(validation_info, 'issues') and validation_info.issues else ''}
{('- **Suggestions**: ' + ', '.join(validation_info.suggestions)) if hasattr(validation_info, 'suggestions') and validation_info.suggestions else ''}

### Generated Agent:
- **Name**: {generated.agent_name}
- **Domain**: {state.design_spec.domain}
- **Modules**: {', '.join(state.design_spec.selected_modules[:3])}{'...' if len(state.design_spec.selected_modules) > 3 else ''}

The agent has been generated! You can:
1. Type `deploy` to save the agent to disk
2. Type `simulate` to test the agent
3. Type `status` to see the full configuration
4. Continue refining with the normal workflow

Or start over with a new quick create: `quick: <your description>`"""
            
            return AgentResponse(
                message=response_message,
                success=True,
                data={
                    "quick_create": True,
                    "mapped_requirements": {
                        "intents": mapped_requirements.intents,
                        "capabilities": mapped_requirements.capabilities,
                        "modules": [m.name for m in mapped_requirements.modules],
                        "constraints": mapped_requirements.constraints
                    }
                }
            )
            
        except Exception as e:
            logger.error(f"Error in quick create: {str(e)}")
            return AgentResponse(
                message=f"Quick create failed: {str(e)}\n\n" +
                       "You can use the full workflow for a guided process instead.",
                success=False
            )
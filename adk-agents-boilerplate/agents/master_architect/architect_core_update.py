"""Updates to integrate enhanced user control workflow"""

# Add this to the imports section of architect_core.py:
from agents.master_architect.workflows.state_graph_workflow_v2 import EnhancedStateGraphWorkflow

# Update the __init__ method to support enhanced workflow:
def __init__(self, adk_config: ADKConfig, use_state_graph: bool = False, enhanced_workflow: bool = False):
    """
    Initialize Master Architect with optional enhanced workflow.
    
    Args:
        adk_config: ADK configuration
        use_state_graph: Whether to use StateGraph workflow
        enhanced_workflow: Whether to use enhanced workflow with user control
    """
    super().__init__(
        name="master_architect",
        adk_config=adk_config,
        model="gemini-2.0-flash-002",
        streaming=True
    )
    
    # Initialize components
    self.simulator = SimulationValidator()
    self.generator = BlueprintGenerator()
    self.meta_orchestrator = MetaAgentOrchestrator()
    self.requirements_mapper = RequirementsMapper()
    
    # Choose workflow type
    if enhanced_workflow:
        self.state_graph_workflow = EnhancedStateGraphWorkflow()
        self.use_state_graph = True
    elif use_state_graph:
        self.state_graph_workflow = StateGraphWorkflow(self)
        self.use_state_graph = False
    else:
        self.state_graph_workflow = None
        self.use_state_graph = False
    
    self.enhanced_workflow = enhanced_workflow
    self.state_graph_states = {}  # Store workflow states by session


# Add method to handle enhanced workflow mode:
async def process_with_enhanced_control(self, request: str, **kwargs) -> AgentResponse:
    """
    Process request using enhanced workflow with user control.
    
    This mode provides:
    - Auto-fill suggestions with full review capability
    - Choice between auto, manual, and hybrid modes
    - Edit any auto-filled values before proceeding
    - Visual feedback and explanations
    """
    session_id = kwargs.get("session_id", "default")
    
    try:
        # Initialize or get workflow state
        if session_id not in self.state_graph_states:
            self.state_graph_states[session_id] = {
                "messages": [],
                "current_phase": "initiation",
                "design_spec": None,
                "design_decisions": [],
                "user_approvals": {},
                "validation_errors": [],
                "workflow_complete": False,
                "sub_agent_results": {},
                "user_preferences": {},
                "auto_fill_proposals": {},
                "user_edits": {}
            }
        
        # Get current state
        current_state = self.state_graph_states[session_id]
        
        # Add user message
        current_state["messages"].append({
            "role": "user",
            "content": request
        })
        
        # Process through enhanced workflow
        # The workflow will handle all the auto-fill logic and user control
        result = await self.state_graph_workflow.graph.ainvoke(
            current_state,
            {"configurable": {"thread_id": session_id}}
        )
        
        # Update saved state
        self.state_graph_states[session_id] = result
        
        # Extract response
        response_message = ""
        if result.get("messages"):
            for msg in reversed(result.get("messages")):
                if msg.get("role") == "assistant":
                    response_message = msg.get("content", "")
                    break
        
        # Prepare response data
        response_data = {
            "current_phase": result.get("current_phase"),
            "auto_fill_mode": result.get("user_preferences", {}).get("auto_fill_mode"),
            "has_proposals": bool(result.get("auto_fill_proposals")),
            "can_edit": True,
            "workflow_complete": result.get("workflow_complete", False)
        }
        
        # Add phase-specific data
        if result.get("current_phase") in ["domain_review", "pipeline_review", "ethics_review", "module_review"]:
            response_data["reviewing"] = True
            response_data["proposals"] = result.get("auto_fill_proposals", {})
        
        return AgentResponse(
            message=response_message,
            status="success",
            data=response_data
        )
        
    except Exception as e:
        logger.error(f"Enhanced workflow error: {str(e)}")
        return AgentResponse(
            message="An error occurred. You can continue from where you left off.",
            status="error",
            data={"error": str(e), "session_id": session_id}
        )


# Update process method to route to enhanced workflow:
async def process(self, request: str, **kwargs) -> AgentResponse:
    """Process request through Master Architect."""
    
    # Check for enhanced workflow flag
    if self.enhanced_workflow or "enhanced" in request.lower():
        return await self.process_with_enhanced_control(request, **kwargs)
    
    # Check for quick create mode
    if request.lower().startswith("quick:"):
        return await self._quick_create_agent(request, **kwargs)
    
    # Check if we should use StateGraph workflow
    if self.use_state_graph or "workflow" in request.lower():
        return await self._process_with_state_graph(request, **kwargs)
    
    # Original process flow...
    # [rest of the original process method]
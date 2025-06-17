"""Data models for Master Architect Agent."""

from typing import List, Dict, Optional, Literal, Any
from pydantic import BaseModel, Field
from enum import Enum


class WorkflowStep(str, Enum):
    """Enumeration of workflow steps in agent design process."""
    PROJECT_INITIATION = "project_initiation"
    DOMAIN_KNOWLEDGE = "domain_knowledge"
    PIPELINE_DESIGN = "pipeline_design"
    ETHICAL_SAFETY = "ethical_safety"
    MODULE_SELECTION = "module_selection"
    OUTPUT_FORMAT = "output_format"
    SIMULATION = "simulation"
    DEPLOYMENT = "deployment"


class AgentDesignSpec(BaseModel):
    """Complete specification for a new agent."""
    # Basic Information
    name: str = Field(description="Agent name")
    display_name: str = Field(description="Human-readable agent name")
    description: str = Field(description="Agent description")
    domain: str = Field(description="Primary domain of the agent")
    purpose: str = Field(description="Core purpose of the agent")
    target_users: List[str] = Field(default_factory=list, description="Target user groups")
    
    # Domain Knowledge
    regulations: List[str] = Field(default_factory=list, description="Relevant regulations")
    standards: List[str] = Field(default_factory=list, description="Industry standards")
    knowledge_bases: List[str] = Field(default_factory=list, description="Required knowledge bases")
    edge_cases: List[str] = Field(default_factory=list, description="Edge cases to handle")
    
    # Pipeline Design
    core_tasks: List[str] = Field(default_factory=list, description="Core tasks the agent handles")
    input_types: List[str] = Field(default_factory=list, description="Types of inputs processed")
    decision_rules: Dict[str, str] = Field(default_factory=dict, description="Decision rules")
    logic_flow: str = Field(default="", description="Processing logic flow")
    
    # Ethical & Safety
    ethical_guidelines: List[str] = Field(default_factory=list, description="Ethical guidelines")
    bias_detection: bool = Field(default=True, description="Enable bias detection")
    emotional_tone: Literal["empathetic", "professional", "neutral", "reserved", "encouraging", "philosophical", "custom"] = Field(default="professional")
    safety_boundaries: List[str] = Field(default_factory=list, description="Safety boundaries")
    
    # Modules & Capabilities
    selected_modules: List[str] = Field(default_factory=list, description="Selected capability modules")
    custom_tools: List[str] = Field(default_factory=list, description="Custom tools required")
    
    # Output Configuration
    output_format: Literal["bullet_points", "paragraphs", "dialogue", "json", "markdown", "custom"] = Field(default="paragraphs")
    output_schema: Optional[Dict[str, Any]] = Field(default=None, description="Structured output schema")
    
    # Additional Settings
    model_preference: str = Field(default="gemini-1.5-flash", description="Preferred LLM model")
    temperature: float = Field(default=0.7, description="Model temperature")
    max_tokens: Optional[int] = Field(default=None, description="Maximum tokens per response")
    
    # Pattern-based Design Fields
    agent_type: str = Field(default="LlmAgent", description="ADK agent type (LlmAgent, SequentialAgent, etc.)")
    base_pattern: Optional[str] = Field(default=None, description="Base pattern used for design")
    sub_agents: List[Dict[str, Any]] = Field(default_factory=list, description="Sub-agent specifications")
    workflow_stages: List[str] = Field(default_factory=list, description="Workflow stages for sequential/parallel agents")
    tools_required: List[str] = Field(default_factory=list, description="Required tools for the agent")
    
    # Tool Configuration Fields
    tool_config: Dict[str, Any] = Field(default_factory=dict, description="Tool-specific configuration")
    mcp_servers: List[Dict[str, Any]] = Field(default_factory=list, description="MCP server configurations")
    
    # Module Configuration Fields
    module_configs: Dict[str, Any] = Field(default_factory=dict, description="Module-specific configurations")
    
    # Validation Results
    simulation_passed: bool = Field(default=False, description="Whether simulation validation passed")
    validation_feedback: List[str] = Field(default_factory=list, description="Validation feedback")


class ModuleConfig(BaseModel):
    """Configuration for a module used in requirements mapping."""
    type: str = Field(description="Module type (core, specialized, domain, tool)")
    name: str = Field(description="Module name")
    config: Dict[str, Any] = Field(default_factory=dict, description="Module-specific configuration")
    priority: Optional[int] = Field(default=1, description="Module priority for selection")


class CapabilityModule(BaseModel):
    """Definition of a capability module."""
    id: str = Field(description="Unique module identifier")
    name: str = Field(description="Module name")
    description: str = Field(description="Module description")
    category: str = Field(description="Module category")
    dependencies: List[str] = Field(default_factory=list, description="Required dependencies")
    implementation: str = Field(description="Module implementation code")
    configuration: Dict[str, Any] = Field(default_factory=dict, description="Module configuration")
    compatible_domains: List[str] = Field(default_factory=list, description="Compatible domains")


class WorkflowState(BaseModel):
    """State tracking for the design workflow."""
    current_step: WorkflowStep = Field(default=WorkflowStep.PROJECT_INITIATION)
    completed_steps: List[WorkflowStep] = Field(default_factory=list)
    design_spec: AgentDesignSpec
    conversation_history: List[Dict[str, str]] = Field(default_factory=list)
    pending_questions: List[str] = Field(default_factory=list)
    user_responses: Dict[str, Any] = Field(default_factory=dict)


class GeneratedAgent(BaseModel):
    """Result of agent generation process."""
    agent_name: str
    agent_code: str
    config_code: str
    tool_definitions: List[str] = Field(default_factory=list)
    test_code: str
    documentation: str
    deployment_instructions: str
    estimated_cost: Optional[float] = None


class CoreTask(str, Enum):
    """Core tasks that an agent can perform."""
    QUESTION_ANSWERING = "question_answering"
    DATA_ANALYSIS = "data_analysis"
    CONTENT_GENERATION = "content_generation"
    DECISION_MAKING = "decision_making"
    PROCESS_AUTOMATION = "process_automation"
    MONITORING = "monitoring"
    RESEARCH = "research"
    COORDINATION = "coordination"


class InteractionStyle(str, Enum):
    """Interaction styles for agent personality."""
    PROFESSIONAL = "professional"
    FRIENDLY = "friendly"
    CONCISE = "concise"
    DETAILED = "detailed"
    EDUCATIONAL = "educational"
    SUPPORTIVE = "supportive"
    ANALYTICAL = "analytical"
    CREATIVE = "creative"


class ValidationResult(BaseModel):
    """Result of validation operations."""
    is_valid: bool
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    # New fields for complete project
    init_code: str = Field(default="", description="__init__.py content")
    poetry_config: str = Field(default="", description="pyproject.toml content")
    env_template: str = Field(default="", description=".env.example content")
    deploy_code: str = Field(default="", description="deployment/deploy.py content")
    prompt_code: str = Field(default="", description="prompt.py content")
    tool_files: Dict[str, str] = Field(default_factory=dict, description="Tool implementation files")


class MasterArchitectResponse(BaseModel):
    """Response from Master Architect to user."""
    message: str = Field(description="Response message to display")
    needs_input: bool = Field(default=True, description="Whether input is needed from user")
    workflow_step: Optional[str] = Field(default=None, description="Current workflow step")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional response metadata")
    suggestions: List[str] = Field(default_factory=list, description="Suggested actions or inputs")
    validation_errors: List[str] = Field(default_factory=list, description="Validation errors if any")
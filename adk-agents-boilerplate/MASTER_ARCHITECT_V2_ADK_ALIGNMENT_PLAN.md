# Master Architect V2.0 - ADK Alignment Plan

## Executive Summary

This plan details the step-by-step process to align our 24 universal agents implementation with Google ADK standards based on official documentation analysis.

**Status**: READY FOR IMPLEMENTATION  
**Priority**: HIGH  
**Estimated Time**: 2-3 days

---

## 🔍 Key Issues Identified

1. **Framework Metadata**: Our agents have `frameworks` field that ADK doesn't use
2. **Complex Factory Pattern**: Over-engineered compared to ADK's simple constructors
3. **Mock Imports**: Using mock classes instead of actual ADK imports
4. **Tool Complexity**: Complex Tool wrappers instead of simple functions
5. **Model References**: Need to align with ADK model naming conventions

---

## 📋 Implementation Plan

### Phase 1: Fix Imports and Dependencies (Day 1 Morning)

#### Step 1.1: Update requirements.txt
```txt
# Add official ADK dependencies
google-genai>=0.1.0
google-adk>=0.1.0
vertexai>=1.0.0
```

#### Step 1.2: Create proper ADK imports module
- Create `adk_imports.py` with fallback patterns
- Import actual ADK classes when available
- Provide development mocks when not available

#### Step 1.3: Update existing imports
- Replace all mock imports with proper ADK imports
- Update import statements across all files

### Phase 2: Simplify Agent Definitions (Day 1 Afternoon)

#### Step 2.1: Remove framework metadata
- Remove `frameworks` field from AgentDefinition
- Remove framework-related helper functions
- Update AgentCategory to match ADK patterns

#### Step 2.2: Align agent types
- Change `adk_type` to only support: "Agent", "SequentialAgent", "ParallelAgent", "LoopAgent"
- Update all 24 agent definitions accordingly

#### Step 2.3: Simplify agent creation patterns
- Remove unnecessary complexity from agent definitions
- Align with ADK's simple pattern

### Phase 3: Refactor Agent Factory (Day 2 Morning)

#### Step 3.1: Simplify ADKAgentFactory
- Remove DSPy optimization hooks (not part of ADK)
- Use direct ADK constructors
- Remove unnecessary abstraction layers

#### Step 3.2: Update agent creation methods
- Use ADK's native Agent() constructor
- Properly handle sub_agents parameter
- Remove complex configuration merging

### Phase 4: Simplify Tool System (Day 2 Afternoon)

#### Step 4.1: Convert tools to simple functions
- Remove Tool wrapper class
- Convert all tools to simple async/sync functions
- Follow ADK tool signature patterns

#### Step 4.2: Update tool registry
- Simplify to dictionary of functions
- Remove complex tool creation logic
- Align with ADK's tool passing pattern

### Phase 5: Update Model References (Day 3 Morning)

#### Step 5.1: Create model constants
- Define ADK-compatible model names
- Update all model references
- Add LiteLlm wrapper for non-Gemini models

#### Step 5.2: Update agent configurations
- Ensure all agents use proper model references
- Add model configuration support

### Phase 6: Testing and Validation (Day 3 Afternoon)

#### Step 6.1: Create ADK compatibility tests
- Test agent creation with actual ADK
- Validate tool execution
- Check sub-agent delegation

#### Step 6.2: Update documentation
- Remove references to other frameworks
- Update usage examples
- Create ADK-specific guides

---

## 📁 Files to Modify

### Priority 1 (Core Files)
1. `/agents/master_architect/routing/agent_definitions.py`
2. `/agents/master_architect/adk_integration/agent_factory.py`
3. `/agents/master_architect/adk_integration/tool_mappings.py`

### Priority 2 (Supporting Files)
4. `/agents/master_architect/routing/__init__.py`
5. `/agents/master_architect/adk_integration/__init__.py`
6. `/agents/master_architect/adk_integration/workflow_builder.py`

### Priority 3 (New Files)
7. `/agents/master_architect/adk_integration/adk_imports.py` (NEW)
8. `/agents/master_architect/adk_integration/model_constants.py` (NEW)
9. `/agents/master_architect/tests/test_adk_compatibility.py` (NEW)

---

## 🔧 Detailed Implementation Steps

### Step 1: Create ADK Imports Module

```python
# adk_integration/adk_imports.py
"""Centralized ADK imports with fallback support."""

try:
    # Official ADK imports
    from google.adk.agents import Agent, LlmAgent, BaseAgent
    from google.adk.agents import SequentialAgent, ParallelAgent, LoopAgent
    from google.adk.tools import Tool, AgentTool
    from google.adk.runners import Runner, InMemoryRunner
    from google.adk.sessions import InMemorySessionService
    from google.adk.models.lite_llm import LiteLlm
    ADK_AVAILABLE = True
except ImportError:
    # Development fallbacks
    ADK_AVAILABLE = False
    # ... mock implementations
```

### Step 2: Simplify Agent Definitions

```python
# Updated AgentDefinition without frameworks
class AgentDefinition(BaseModel):
    id: int
    name: str
    agent_type: Literal["Agent", "SequentialAgent", "ParallelAgent", "LoopAgent"]
    keywords: List[str]
    complexity_weight: float
    instruction: str  # ADK uses 'instruction' not 'system_prompt'
    description: str
    tools: List[str]  # Tool function names
    sub_agents: List[int] = []  # IDs of sub-agents
    model: str = "gemini-2.0-flash-latest"
```

### Step 3: Simplify Agent Factory

```python
# Simplified factory using ADK patterns
async def create_agent(self, agent_def: AgentDefinition) -> Agent:
    """Create ADK agent from definition."""
    
    # Get tools as functions
    tools = [self.tool_registry.get_function(name) for name in agent_def.tools]
    
    # Handle sub-agents
    sub_agents = []
    if agent_def.sub_agents:
        for sub_id in agent_def.sub_agents:
            sub_agent = await self.create_agent(UNIVERSAL_24_AGENTS[sub_id])
            sub_agents.append(sub_agent)
    
    # Create agent based on type
    if agent_def.agent_type == "Agent":
        return Agent(
            name=agent_def.name.lower().replace(" ", "_"),
            model=agent_def.model,
            instruction=agent_def.instruction,
            description=agent_def.description,
            tools=tools,
            sub_agents=sub_agents if sub_agents else None
        )
    elif agent_def.agent_type == "SequentialAgent":
        return SequentialAgent(
            name=agent_def.name.lower().replace(" ", "_"),
            sub_agents=sub_agents
        )
    # ... other agent types
```

### Step 4: Simplify Tools

```python
# Convert complex Tool class to simple functions
async def decompose_goal(goal: str, max_depth: int = 3) -> Dict[str, Any]:
    """Decompose a high-level goal into actionable tasks."""
    # Simple implementation
    return {
        'goal': goal,
        'tasks': [
            {'name': f'Task 1 for {goal}', 'priority': 'high'},
            {'name': f'Task 2 for {goal}', 'priority': 'medium'},
            {'name': f'Task 3 for {goal}', 'priority': 'low'}
        ]
    }

# Tool registry becomes simple dict
TOOL_FUNCTIONS = {
    'decompose_goal': decompose_goal,
    'create_timeline': create_timeline,
    # ... other tools
}
```

### Step 5: Model Constants

```python
# adk_integration/model_constants.py
"""ADK-compatible model constants."""

# Gemini models (direct strings)
MODEL_GEMINI_2_FLASH = "gemini-2.0-flash-latest"
MODEL_GEMINI_1_5_PRO = "gemini-1.5-pro-latest"

# Other models (need LiteLlm wrapper)
MODEL_GPT_4 = LiteLlm(model="gpt-4")
MODEL_CLAUDE_3 = LiteLlm(model="claude-3-sonnet")
```

---

## 🧪 Validation Checklist

- [ ] All imports use actual ADK classes
- [ ] Agent definitions align with ADK patterns
- [ ] Tools are simple functions
- [ ] Model references are ADK-compatible
- [ ] Sub-agent delegation works properly
- [ ] No references to external frameworks
- [ ] Documentation updated
- [ ] Tests pass with actual ADK

---

## 📊 Success Metrics

1. **Code Simplification**: 50% reduction in factory complexity
2. **ADK Compliance**: 100% alignment with official patterns
3. **Import Success**: No mock classes in production
4. **Tool Simplicity**: All tools as simple functions
5. **Documentation**: Clear ADK-only examples

---

## 🚀 Implementation Order

1. **Day 1 Morning**: Fix imports (Steps 1.1-1.3)
2. **Day 1 Afternoon**: Update agent definitions (Steps 2.1-2.3)
3. **Day 2 Morning**: Refactor factory (Steps 3.1-3.2)
4. **Day 2 Afternoon**: Simplify tools (Steps 4.1-4.2)
5. **Day 3 Morning**: Update models (Steps 5.1-5.2)
6. **Day 3 Afternoon**: Test and validate (Steps 6.1-6.2)

---

## ⚠️ Breaking Changes

1. **Agent Definitions**: Removal of `frameworks` field
2. **Tool System**: Change from Tool objects to functions
3. **Factory API**: Simplified creation methods
4. **Import Paths**: New centralized import module

---

## 🔄 Migration Guide

For existing code using our agents:

```python
# OLD WAY
agent_def = AgentDefinition(
    frameworks=["AutoGen", "LangGraph"],  # REMOVED
    adk_type="LlmAgent",  # CHANGED
    system_prompt="...",  # RENAMED
    ...
)

# NEW WAY
agent_def = AgentDefinition(
    agent_type="Agent",  # Simplified
    instruction="...",   # ADK naming
    ...
)
```

---

**This plan is ready for implementation. Each step is concrete and actionable.**
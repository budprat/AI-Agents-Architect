# Master Architect Agent

## Overview

The Master Architect Agent is a sophisticated meta-agent that guides users through creating custom agents using an interactive 8-step design process. It implements patterns similar to OpenAI's GPT Builder but is tailored specifically for your agent framework.

## 🚀 What's New in V2.0

Master Architect V2.0 introduces groundbreaking enhancements that transform agent creation:

- **🧠 First-Principles Discovery**: Builds agents from deep understanding, not templates
- **🎮 Full User Control**: Review and modify every auto-filled decision
- **🔄 StateGraph Workflow**: Sophisticated orchestration with LangGraph
- **🔒 Sacred Continuity**: Locked decisions prevent design drift
- **📊 Enhanced Tracing**: Langfuse and OpenTelemetry integration

[**→ Read the complete V2.0 Architecture Guide**](docs/v2_architecture.md)

## Features

### Core Features
- **Interactive 8-Step Design Process**: Guides users through comprehensive agent design
- **Dynamic Code Generation**: Generates complete agent implementations from specifications
- **Modular Capability System**: Pre-built modules for common agent capabilities
- **Simulation Validation**: Tests agent designs before deployment
- **ADK Compatible**: Fully integrated with Google ADK
- **Best Practices Enforcement**: Ensures generated agents follow framework patterns

### V2.0 Enhanced Features
- **First-Principles Mode**: Discovers requirements from use case analysis
- **User Control System**: Choose auto-fill preferences and review checkpoints
- **StateGraph Orchestration**: Resumable workflows with conditional routing
- **Sacred Continuity**: Immutable design decisions for consistency
- **Advanced Tracing**: Debug and optimize with Langfuse/OpenTelemetry
- **DSPy Optimization**: Automatic prompt refinement

## Design Process Steps

1. **Project Initiation**: Define domain, purpose, and target users
2. **Domain Knowledge Setup**: Establish standards and edge cases
3. **Pipeline Design**: Map tasks and logic flow
4. **Ethical & Safety Design**: Configure guidelines and boundaries
5. **Module Selection**: Choose from pre-built capabilities
6. **Output Format Design**: Define response structure
7. **Simulation Validation**: Test agent behavior
8. **Deployment Package**: Generate complete implementation

## Available Modules

- **Emotional Tone Engine**: Manages conversational tone and empathy
- **Bias Detection Filter**: Identifies and mitigates biased responses
- **Dialogue Tone Manager**: Maintains consistent voice
- **Data Validation Module**: Validates input/output data
- **Memory Module**: Long-term context management
- **Analytics Module**: Usage tracking and metrics
- **Security Module**: Authentication and data security
- **Workflow Orchestration**: Multi-step process automation

## Usage

### Basic Usage

```python
# Using with ADK
adk agent master_architect

# Or directly
from agents.master_architect import MasterArchitectAgent

architect = MasterArchitectAgent()
response = await architect.process_request(
    "I want to build a customer service agent",
    "session_123"
)
```

### V2.0 Quick Start

```python
# Enable V2.0 features
architect = MasterArchitectAgent(
    use_state_graph=True,      # Enable StateGraph workflow
    use_first_principles=True   # Enable first-principles discovery
)

# Create agent with first-principles discovery
response = await architect.create_agent(
    request="Build a medication reminder system for elderly patients",
    mode="first_principles",
    auto_fill_preference="review_each",  # Review all auto-filled decisions
    analysis_depth="standard"            # 15-minute discovery process
)

# Quick mode with discovery
response = await architect.create_agent(
    request="quick: Build a customer FAQ bot",
    analysis_depth="quick"  # 5-minute discovery
)
```

### Example Conversation

```
User: I want to build a customer service agent for technical support
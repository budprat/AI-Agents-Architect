# Code Tutor Agent

## Overview
An AI tutor that can execute code examples safely

**Domain**: programming education  
**Purpose**: Help users learn programming through interactive code execution

## Capabilities
- Execute code examples
- Debug user code
- Demonstrate programming concepts
- Provide interactive coding exercises

## Configuration
- **Model**: gemini-1.5-flash
- **Temperature**: 0.7
- **Output Format**: markdown
- **Emotional Tone**: encouraging

## Modules
- Code Execution Module
- Memory Module

## Usage

### Basic Usage
```python
from agents.code-tutor import root_agent

# Use with ADK
response = await root_agent.run("Your request here")
```

### Advanced Usage
```python
from agents.code-tutor.code_tutor import CodeTutorAgent

agent = CodeTutorAgent()
response = await agent.process_request("Your request", "session_id")
```

## Safety & Ethics
- Never execute malicious code
- Validate all inputs

## API Reference
See the generated code documentation for detailed API reference.

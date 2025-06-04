# CLAUDE.md - ADK API Server Testing Rules

## ADK API Server Query Format

When testing agents via the ADK API server, follow these exact formats and rules:

### 1. Create Session First

Before sending any messages, create a session:

```bash
curl -X POST http://localhost:8000/apps/{AGENT_NAME}/users/{USER_ID}/sessions \
  -H "Content-Type: application/json" \
  -d '{"session_id": "any-custom-id"}'
```

**Important**: The server returns a UUID session ID that you MUST use, not your custom ID.

### 2. Send Messages Using /run Endpoint

Use the `/run` endpoint with this exact format:

```bash
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "{AGENT_NAME}",
    "userId": "{USER_ID}",
    "sessionId": "{UUID_FROM_SESSION_CREATION}",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Your message here"}]
    }
  }'
```

### 3. Field Naming Rules

- Use **camelCase** for all fields: `appName`, `userId`, `sessionId`, `newMessage`
- Do NOT use snake_case: ~~app_name~~, ~~user_id~~, ~~session_id~~, ~~new_message~~

### 4. Message Format Rules

The `newMessage` field MUST follow this structure:
```json
{
  "role": "user",
  "parts": [{"text": "Your actual message"}]
}
```

**Common mistakes to avoid:**
- ❌ `"newMessage": "string message"`
- ❌ `"newMessage": {"role": "user", "content": "message"}`
- ✅ `"newMessage": {"role": "user", "parts": [{"text": "message"}]}`

### 5. Available Agents

The following agents are available for testing:
- `calculator` - Mathematical calculations
- `data_analysis` - Data analysis and statistics
- `translator` - Language translation
- `weather` - Weather information
- `web_research` - Web search and research
- `router` - Route requests to other agents
- `vision` - Image analysis
- `coordinator` - Coordinate multiple agents

### 6. Example Test Sequence

```bash
# Step 1: Create session
SESSION_RESPONSE=$(curl -s -X POST http://localhost:8000/apps/calculator/users/test-user/sessions \
  -H "Content-Type: application/json" \
  -d '{"session_id": "my-test"}')

# Step 2: Extract the UUID session ID
SESSION_ID=$(echo $SESSION_RESPONSE | grep -o '"id":"[^"]*' | grep -o '[^"]*$')

# Step 3: Send message
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "appName": "calculator",
    "userId": "test-user",
    "sessionId": "'$SESSION_ID'",
    "newMessage": {
      "role": "user",
      "parts": [{"text": "Calculate 2+2"}]
    }
  }'
```

### 7. Linting and Type Checking

Before committing changes, always run:
```bash
# Python linting
ruff check .

# Python type checking (if available)
mypy .

# JavaScript/TypeScript (if applicable)
npm run lint
npm run typecheck
```

### 8. Response Format

The API returns an array of message objects. The agent's response is typically in the last item:
```json
[
  {
    "content": {
      "parts": [{"functionCall": {...}}],
      "role": "model"
    }
  },
  {
    "content": {
      "parts": [{"functionResponse": {...}}],
      "role": "user"
    }
  },
  {
    "content": {
      "parts": [{"text": "The actual response text"}],
      "role": "model"
    }
  }
]
```

To extract just the final response text:
```bash
curl ... | jq -r '.[-1].content.parts[0].text'
```

### 9. Common Errors and Solutions

| Error | Cause | Solution |
|-------|-------|----------|
| "Not Found" | Wrong endpoint | Use `/run` endpoint |
| "Field required" | Missing required fields | Include all: appName, userId, sessionId, newMessage |
| "Extra inputs are not permitted" | Wrong message format | Use `parts: [{text: "..."}]` format |
| "Session not found" | Invalid session ID | Create session first and use returned UUID |
| "Input should be a valid dictionary" | Wrong newMessage type | Ensure newMessage is an object, not a string |

### 10. Testing All Agents Script

A comprehensive test script is available at:
```bash
./test_all_agents.sh
```

This script tests all agents with appropriate sample queries following these rules.

## MCP Agent Development Rules

### Overview of MCP Schema Validation Issues

When creating agents that use MCP (Model Context Protocol) servers with Google ADK, you may encounter schema validation errors. These are common when MCP servers use standard OpenAPI 3.0 schema patterns that conflict with Google ADK's schema conversion logic.

### Common MCP Schema Validation Error

**Error Pattern:**
```
pydantic_core._pydantic_core.ValidationError: 1 validation error for Schema
defs
  Input should be a valid dictionary [type=dict_type, input_value=Schema(additional_propert...<Type.OBJECT: 'OBJECT'>), input_type=Schema]
```

**Root Cause:**
Google ADK's `to_gemini_schema()` function in `rest_api_tool.py` incorrectly processes OpenAPI schemas containing:
```json
{
  "$defs": {"type": "object"},
  "type": "object",
  "properties": {...}
}
```

The function recursively converts `{"type": "object"}` into a `Schema` object, but ADK expects `defs` to be a `Dict[str, Schema]`.

### Solution Approaches (Use in Order of Preference)

#### Approach 1: Function-Based Agent (Recommended)

Create agents using simple Python functions instead of MCP toolsets:

```python
#!/usr/bin/env python3
"""
Minimal Agent with Function Tools
"""

import os
from typing import Optional
from google.adk.agents import Agent

def _create_agent_tools():
    """Create agent tools as simple functions"""
    
    def agent_search(query: str, filter_type: Optional[str] = None, page_size: int = 10) -> str:
        """Search functionality"""
        try:
            api_key = os.getenv("API_KEY")
            if not api_key:
                return f"Searched for '{query}'. Note: Set API_KEY environment variable for actual results."
            
            # Implement actual API calls here
            result = f"Searched for '{query}'"
            if filter_type:
                result += f" (filtered by: {filter_type})"
            return result
            
        except Exception as e:
            return f"Error searching: {str(e)}"
    
    def agent_help() -> str:
        """Get help with available operations"""
        return """Available operations:
        
1. Search: agent_search(query, filter_type=None, page_size=10)
   - Search for content
   
2. Help: agent_help()
   - Show this help message

Note: Set API_KEY environment variable for full functionality."""
    
    return [agent_search, agent_help]

def create_minimal_agent():
    """Create agent using simple function tools"""
    try:
        agent_tools = _create_agent_tools()
        
        agent = Agent(
            model="gemini-2.0-flash",
            name="Agent_Minimal",
            instruction="Your agent instructions here...",
            tools=agent_tools,
        )
        
        return agent
        
    except Exception as e:
        # Fallback to basic agent
        return Agent(
            model="gemini-2.0-flash",
            name="Agent_Basic",
            instruction="Basic agent without tools.",
            tools=[],
        )

# Expose root_agent for ADK
root_agent = create_minimal_agent()
```

**Key Rules for Function-Based Agents:**
- Use `Optional[str]` instead of `str = None` for optional parameters
- Always provide fallback error handling
- Follow the same pattern as working agents (e.g., calculator agent)
- Include helpful error messages when API keys are missing

#### Approach 2: Schema Preprocessing Fix

If you must use MCP toolsets, preprocess schemas to remove problematic patterns:

```python
def preprocess_mcp_schema(schema_dict: Dict[str, Any]) -> Dict[str, Any]:
    """Remove problematic schema patterns before conversion"""
    if isinstance(schema_dict, dict):
        cleaned = schema_dict.copy()
        
        # Remove simple $defs that only contain type info
        if "$defs" in cleaned:
            defs = cleaned["$defs"]
            if isinstance(defs, dict) and "type" in defs and len(defs) == 1:
                # This is the problematic pattern: {"$defs": {"type": "object"}}
                del cleaned["$defs"]
        
        # Recursively clean nested objects
        for key, value in cleaned.items():
            if isinstance(value, dict):
                cleaned[key] = preprocess_mcp_schema(value)
            elif isinstance(value, list):
                cleaned[key] = [
                    preprocess_mcp_schema(item) 
                    if isinstance(item, dict) else item 
                    for item in value
                ]
        
        return cleaned
    
    return schema_dict
```

#### Approach 3: Multi-Layer Fallback System

Always implement multiple fallback approaches:

```python
# Import alternative implementations
try:
    from .agent_minimal import create_minimal_agent
    print("✅ Using minimal agent (function-based tools)")
    root_agent = create_minimal_agent()
except Exception as e:
    print(f"❌ Minimal agent failed: {e}")
    try:
        from .agent_fixed import create_fixed_mcp_agent
        print("✅ Using fixed MCP agent (schema preprocessing)")
        root_agent = create_fixed_mcp_agent()
    except Exception as e2:
        print(f"❌ Fixed MCP agent also failed: {e2}")
        # Final fallback
        root_agent = Agent(
            model="gemini-2.0-flash",
            name="Agent_Basic",
            instruction="Basic agent without tools.",
            tools=[],
        )
```

### MCP Agent Development Checklist

**Before Starting:**
- [ ] Check if the MCP server uses `$defs` patterns in its OpenAPI schema
- [ ] Test the MCP server connection independently
- [ ] Verify API keys and environment variables are set

**During Development:**
- [ ] Start with function-based approach (Approach 1)
- [ ] Use proper type annotations (`Optional[T]` not `T = None`)
- [ ] Implement comprehensive error handling
- [ ] Include helpful error messages for missing API keys
- [ ] Test schema conversion with sample data

**Testing:**
- [ ] Test agent loading without errors
- [ ] Test session creation via ADK API server
- [ ] Test message processing and tool calling
- [ ] Test error handling when API keys are missing
- [ ] Verify all tools work as expected

### Common MCP Servers with Known Issues

**Notion MCP Server:**
- Issue: Uses `{"$defs": {"type": "object"}}` pattern
- Solution: Use function-based approach (agents/notion/agent_minimal.py)

**Other MCP Servers:**
- Check schema patterns before implementation
- Apply preprocessing fix for similar `$defs` issues
- Always provide function-based fallback

### Environment Variable Best Practices

**Required Variables:**
```bash
# Core ADK functionality
GOOGLE_API_KEY=your_google_api_key_here

# Service-specific keys
NOTION_API_KEY=your_notion_api_key_here
OPENWEATHERMAP_API_KEY=your_weather_api_key_here
```

**Error Messages:**
Always inform users about missing API keys:
```python
if not api_key:
    return f"Operation simulated. Set {API_KEY_NAME} environment variable for actual functionality."
```

### Debugging MCP Schema Issues

**Check Schema Patterns:**
```python
# Test problematic schema conversion
test_schema = {"$defs": {"type": "object"}, "type": "object", "properties": {}}
try:
    from google.adk.tools.openapi_tool.openapi_spec_parser.rest_api_tool import to_gemini_schema
    result = to_gemini_schema(test_schema)
    print("✅ Schema conversion works")
except Exception as e:
    print(f"❌ Schema conversion fails: {e}")
```

**Server Logs:**
Monitor ADK server logs for:
- Agent loading messages
- Schema validation errors
- Function parameter warnings
- MCP connection issues

### Performance Considerations

**Function-Based vs MCP:**
- Function-based agents load faster
- MCP agents provide richer tool integration
- Function-based agents are more reliable
- Use function-based for production stability

**Memory Usage:**
- Function-based agents use less memory
- MCP toolsets maintain persistent connections
- Consider resource constraints when choosing approach

### Version Compatibility

**Tested Versions:**
- google-adk: 1.1.1
- google-genai: 1.18.0
- mcp: 1.9.2
- pydantic: 2.11.5

**Compatibility Notes:**
- Schema validation behavior may change between ADK versions
- Always test with your specific version combination
- Monitor ADK release notes for MCP-related fixes
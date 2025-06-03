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
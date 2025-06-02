# A2A Protocol Documentation

## Overview

The Agent-to-Agent (A2A) protocol provides a standardized way for AI agents to communicate with each other. This document describes the **official A2A protocol specification** implementation in this boilerplate.

## Official A2A Protocol Specification

The A2A protocol follows JSON-RPC 2.0 specification and defines specific endpoints for agent communication.

### Core Endpoints

#### 1. Message Send
- **URL**: `POST /message/send`
- **Purpose**: Send a message to initiate or continue an interaction
- **Protocol**: JSON-RPC 2.0
- **Request Body**:
```json
{
  "jsonrpc": "2.0",
  "id": "unique-request-id",
  "method": "message/send",
  "params": {
    "message": {
      "parts": [
        {
          "contentType": "text",
          "content": "Task description"
        }
      ],
      "metadata": {}
    },
    "session_id": "optional-session-id"
  }
}
```
- **Response**:
```json
{
  "jsonrpc": "2.0",
  "id": "unique-request-id",
  "result": {
    "task": {
      "id": "task-uuid",
      "status": "pending|running|completed|failed",
      "message": {...},
      "response": {...},
      "artifacts": [],
      "created_at": "ISO 8601",
      "updated_at": "ISO 8601",
      "metadata": {}
    },
    "message": {
      "parts": [...],
      "metadata": {}
    }
  }
}
```

#### 2. Message Stream
- **URL**: `POST /message/stream`
- **Purpose**: Send a message and subscribe to real-time updates via Server-Sent Events
- **Protocol**: JSON-RPC 2.0 + SSE
- **Requirements**: Server must have `streaming: true` capability
- **Request**: Same as `/message/send`
- **Response**: Server-Sent Events stream with incremental updates

#### 3. Task Get
- **URL**: `GET /tasks/get?task_id={id}`
- **Purpose**: Retrieve current state of a previously initiated task
- **Response**:
```json
{
  "jsonrpc": "2.0",
  "id": "request-id",
  "result": {
    "task": {
      "id": "task-uuid",
      "status": "completed",
      "message": {...},
      "response": {...},
      "artifacts": [],
      "created_at": "ISO 8601",
      "updated_at": "ISO 8601"
    }
  }
}
```

#### 4. Task Cancel
- **URL**: `POST /tasks/cancel`
- **Purpose**: Cancel an ongoing task
- **Request Body**:
```json
{
  "task_id": "task-uuid"
}
```

#### 5. Health Check
- **URL**: `GET /health`
- **Purpose**: Check agent health status
- **Response**:
```json
{
  "status": "healthy",
  "agent": "agent_name"
}
```

#### 6. Agent Metadata
- **URL**: `GET /.well-known/agent.json`
- **Purpose**: Discover agent capabilities
- **Response**:
```json
{
  "name": "string",
  "description": "string",
  "version": "string",
  "capabilities": ["capability1", "capability2"],
  "streaming": true,
  "endpoints": {
    "message_send": "/message/send",
    "message_stream": "/message/stream",
    "tasks_get": "/tasks/get",
    "tasks_cancel": "/tasks/cancel",
    "health": "/health",
    "metadata": "/.well-known/agent.json"
  },
  "tags": ["tag1", "tag2"],
  "protocol": "A2A",
  "created_at": "ISO 8601"
}
```

#### 7. Push Notification Configuration
- **URL**: `POST /tasks/pushNotificationConfig/set`
- **Purpose**: Configure webhook notifications for task events
- **Request Body**:
```json
{
  "task_id": "task-uuid",
  "webhook_url": "https://your-webhook.com/notify",
  "auth_token": "bearer-token",
  "auth_type": "bearer",
  "enabled": true,
  "events": ["task.completed", "task.failed", "task.progress"],
  "retry_config": {
    "max_retries": 3,
    "retry_delay": 1000,
    "backoff_multiplier": 2.0
  }
}
```

#### 8. Get Push Notification Configuration
- **URL**: `GET /tasks/pushNotificationConfig/get?task_id={id}`
- **Purpose**: Retrieve push notification configuration
- **Response**: Push notification configuration object

#### 9. Task Resubscription
- **URL**: `POST /tasks/resubscribe`
- **Purpose**: Reconnect to an interrupted task stream
- **Request Body**:
```json
{
  "task_id": "task-uuid"
}
```
- **Response**: Streaming response if task is active, or final state

#### 10. Authenticated Extended Card
- **URL**: `GET /agent/authenticatedExtendedCard`
- **Purpose**: Get detailed agent information with authentication
- **Response**:
```json
{
  "name": "string",
  "description": "string",
  "version": "string",
  "capabilities": ["capability1", "capability2"],
  "streaming": true,
  "endpoints": {...},
  "authentication": {
    "supported_schemes": ["bearer", "api_key"],
    "token_endpoint": "/auth/token"
  },
  "rate_limits": {
    "message_send": {"requests_per_minute": 60}
  },
  "extended_info": {
    "active_tasks": 5,
    "total_tasks": 100,
    "uptime_seconds": 3600
  }
}
```

#### 11. Authentication Endpoints (Optional)
- **URL**: `POST /auth/token` - OAuth 2.0 token endpoint
- **URL**: `POST /auth/validate-key` - API key validation
- **URL**: `GET /auth/key-info` - Get authentication info
- **URL**: `GET /auth/jwks` - JSON Web Key Set

## Implementation Details

### Server Implementation

The A2A server is implemented using FastAPI with full protocol compliance:

```python
from common.a2a_server import A2AServer

# Create server
server = A2AServer(
    name="my_agent",
    description="My agent description",
    capabilities=["capability1", "capability2"]
)

# Register handler
async def handle_request(request):
    # Process request
    return response

server.register_handler(handle_request)

# Get FastAPI app
app = server.get_app()
```

### Client Implementation

The A2A client provides easy agent communication:

```python
from common.a2a_client import A2AClient

async with A2AClient("http://localhost:8001") as client:
    # Get metadata
    metadata = await client.get_metadata()
    
    # Check health
    is_healthy = await client.health_check()
    
    # Run agent
    response = await client.run(
        message="Calculate 2+2",
        context={"previous_result": 4},
        session_id="abc123"
    )
```

## Session Management

Sessions provide stateful conversations:

1. **Session Creation**: Automatic on first request without session_id
2. **Session Storage**: In-memory with configurable timeout
3. **Context Persistence**: Maintained across requests in same session

## Error Handling

The protocol includes standardized error handling:

- **HTTP Errors**: Converted to error responses
- **Agent Errors**: Captured in errors array
- **Status Codes**: Reflect operation success/failure

## Best Practices

1. **Always include meaningful error messages**
2. **Use appropriate status codes**
3. **Maintain backward compatibility**
4. **Document custom metadata fields**
5. **Implement proper timeout handling**

## Extension Points

The protocol can be extended with:

- Custom metadata fields
- Additional endpoints
- Authentication mechanisms
- Rate limiting
- Caching strategies
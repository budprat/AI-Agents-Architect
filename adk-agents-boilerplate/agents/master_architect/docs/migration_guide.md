# Master Architect V2.0 - Migration Guide

## Overview

This guide helps you migrate from Master Architect V1 to V2.0, which introduces first-principles discovery, user control, and StateGraph workflow orchestration.

## Quick Migration

### Minimal Changes (Keep V1 Behavior)

```python
# V1 code continues to work
architect = MasterArchitectAgent()
response = await architect.process_request(
    "Build a chatbot",
    session_id
)
```

### Enable V2.0 Features

```python
# Enable all V2.0 enhancements
architect = MasterArchitectAgent(
    use_state_graph=True,      # StateGraph workflow
    use_first_principles=True,  # Discovery mode
    enable_continuity=True      # Sacred continuity
)

# Use new API
response = await architect.create_agent(
    request="Build a chatbot",
    mode="first_principles",
    auto_fill_preference="review_each"
)
```

## Feature Comparison

| Feature | V1 | V2.0 |
|---------|-----|------|
| **Workflow Engine** | Sequential | StateGraph with routing |
| **Domain Selection** | Template matching | First-principles discovery |
| **User Control** | Limited | Full review & modify |
| **Decision Tracking** | Basic | Sacred continuity |
| **Resumability** | No | Full state persistence |
| **Auto-fill** | Always on | User preference |
| **Explanations** | Minimal | Detailed reasoning |

## Detailed Migration Steps

### 1. Update Initialization

**V1 Style:**
```python
architect = MasterArchitectAgent()
```

**V2.0 Style:**
```python
architect = MasterArchitectAgent(
    # Workflow features
    use_state_graph=True,
    enable_continuity=True,
    
    # Discovery features  
    use_first_principles=True,
    template_fallback=False,  # Disable templates
    
    # User control
    default_auto_fill="review_each",
    require_approvals=True,
    
    # Tracing
    enable_langfuse=True,
    enable_otel=True
)
```

### 2. Update API Calls

**V1 Style:**
```python
response = await architect.process_request(
    user_input="I need a customer service bot",
    session_id="123"
)
```

**V2.0 Style:**
```python
response = await architect.create_agent(
    request="I need a customer service bot",
    session_id="123",
    mode="first_principles",
    auto_fill_preference="review_each",
    analysis_depth="standard"
)
```

### 3. Handle New Response Format

**V1 Response:**
```python
{
    "content": "Agent created successfully",
    "design_spec": {...},
    "code": "..."
}
```

**V2.0 Response:**
```python
{
    "content": "Agent created successfully",
    "design_spec": {...},
    "code": "...",
    "metadata": {
        "workflow_state": {...},
        "decisions": [...],
        "explanations": {...},
        "traceability": {...}
    }
}
```

### 4. Implement Review Handling

**V1 Style:**
```python
# Limited interaction
response = await architect.process_request(input)
# Accept or restart
```

**V2.0 Style:**
```python
# Rich interaction
response = await architect.create_agent(request)

# Handle review points
while response.requires_review:
    review_data = response.review_data
    
    # Present to user
    user_decision = await get_user_decision(review_data)
    
    # Continue workflow
    response = await architect.continue_workflow(
        session_id=response.session_id,
        user_decision=user_decision
    )
```

## Configuration Migration

### V1 Configuration
```python
# config.py
MASTER_ARCHITECT_CONFIG = {
    "model": "claude-3-sonnet",
    "temperature": 0.7,
    "max_steps": 8
}
```

### V2.0 Configuration
```python
# config.py
MASTER_ARCHITECT_CONFIG = {
    # V1 settings (still supported)
    "model": "claude-3-sonnet",
    "temperature": 0.7,
    "max_steps": 8,
    
    # V2.0 workflow settings
    "workflow": {
        "engine": "state_graph",
        "enable_continuity": True,
        "checkpoint_storage": "memory",  # or "redis"
        "max_rollbacks": 3
    },
    
    # V2.0 discovery settings
    "discovery": {
        "mode": "first_principles",
        "default_depth": "standard",
        "question_timeout": 300,
        "cache_ttl": 3600
    },
    
    # V2.0 user control
    "user_control": {
        "default_auto_fill": "review_each",
        "require_approvals": True,
        "show_alternatives": True,
        "modification_tracking": True
    },
    
    # V2.0 tracing
    "tracing": {
        "langfuse_enabled": True,
        "otel_enabled": True,
        "trace_decisions": True
    }
}
```

## Backward Compatibility

### Template Mode (V1 Behavior)

```python
# Force V1 template behavior
architect = MasterArchitectAgent(
    use_first_principles=False,  # Use templates
    use_state_graph=False        # Use sequential flow
)

# Behaves like V1
response = await architect.process_request(input)
```

### Mixed Mode

```python
# Use V2 workflow with V1 templates
architect = MasterArchitectAgent(
    use_state_graph=True,       # V2 workflow
    use_first_principles=False  # V1 templates
)
```

### Legacy Response Format

```python
# Get V1-style response from V2
architect = MasterArchitectAgent(
    legacy_format=True  # Return V1 response format
)
```

## Common Migration Issues

### Issue 1: Workflow State Not Persisting

**Problem:** Workflow doesn't resume properly

**Solution:**
```python
architect = MasterArchitectAgent(
    checkpoint_storage="redis",  # Use persistent storage
    redis_url="redis://localhost:6379"
)
```

### Issue 2: Auto-fill Overwhelming

**Problem:** Too many auto-fill reviews

**Solution:**
```python
# Start with full auto
response = await architect.create_agent(
    request=input,
    auto_fill_preference="full_auto"  # Review only at checkpoints
)
```

### Issue 3: Discovery Taking Too Long

**Problem:** Deep analysis is slow

**Solution:**
```python
# Use quick mode for prototypes
response = await architect.create_agent(
    request="quick: " + input,
    analysis_depth="quick"  # 5-minute discovery
)
```

### Issue 4: Continuity Violations

**Problem:** Changes conflict with locked decisions

**Solution:**
```python
# Check locked decisions before modifications
locked = architect.get_locked_decisions(session_id)
# Plan modifications that don't conflict
```

## Testing Your Migration

### 1. Comparison Test

```python
# Test V1 vs V2 behavior
v1_architect = MasterArchitectAgent(use_first_principles=False)
v2_architect = MasterArchitectAgent(use_first_principles=True)

v1_result = await v1_architect.process_request(test_input)
v2_result = await v2_architect.create_agent(request=test_input)

# Compare results
assert v2_result.design_spec.domain == v1_result.design_spec.domain
assert len(v2_result.metadata.decisions) > 0  # V2 tracks decisions
```

### 2. Feature Flag Testing

```python
# Gradually enable features
features = {
    "use_state_graph": True,     # Week 1
    "use_first_principles": False, # Week 2
    "enable_continuity": False     # Week 3
}

architect = MasterArchitectAgent(**features)
```

### 3. A/B Testing

```python
# A/B test V1 vs V2
if user_id % 2 == 0:
    architect = MasterArchitectAgent()  # V1
else:
    architect = MasterArchitectAgent(   # V2
        use_state_graph=True,
        use_first_principles=True
    )
```

## Migration Checklist

- [ ] Update MasterArchitectAgent initialization
- [ ] Switch to `create_agent()` API
- [ ] Implement review handling logic
- [ ] Update response processing for new format
- [ ] Configure persistence if using resumability
- [ ] Set appropriate auto-fill preferences
- [ ] Test with both template and first-principles modes
- [ ] Update any custom phases or validators
- [ ] Configure tracing/monitoring
- [ ] Train team on new review workflow

## Rollback Plan

If you need to rollback to V1:

```python
# Emergency rollback
architect = MasterArchitectAgent(
    force_v1_mode=True  # Disables all V2 features
)
```

Or via environment variable:
```bash
export MASTER_ARCHITECT_VERSION=1
```

## Getting Help

- **Documentation**: See [V2 Architecture Guide](v2_architecture.md)
- **Examples**: Check `/examples/v2_migration/`
- **Support**: Open issue with `v2-migration` tag

## Timeline Recommendations

### Week 1-2: Passive Migration
- Enable StateGraph workflow only
- Monitor performance and stability
- Keep template mode

### Week 3-4: Active Features
- Enable user control features
- Train team on review workflow
- Start using "review_each" mode

### Week 5-6: Full Migration
- Enable first-principles discovery
- Disable template fallback
- Monitor quality improvements

### Week 7-8: Optimization
- Fine-tune analysis depth
- Optimize auto-fill preferences
- Implement custom review handlers
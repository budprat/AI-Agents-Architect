# Master Architect V2.0 - Workflow Overview

## StateGraph Workflow Architecture

```mermaid
graph TB
    Start([User Input]) --> FPA[First-Principles Analysis]
    
    FPA --> |Discovery Questions| UC[Use Case Discovery]
    UC --> |Decomposition| PU[Problem Understanding]
    PU --> |Analysis Complete| PI[Project Initiation]
    
    PI --> |Auto-fill Check| AFC{Auto-fill<br/>Preference?}
    AFC -->|Full Auto| DS[Domain Setup]
    AFC -->|Review Each| DSR[Domain Setup<br/>+ Review]
    AFC -->|Manual| DSM[Domain Setup<br/>Manual]
    
    DS --> RC1[Review Checkpoint]
    DSR --> RC1
    DSM --> RC1
    
    RC1 --> |Approved| CC1[Continuity Check]
    RC1 --> |Modify| DS
    
    CC1 --> |Valid| PD[Pipeline Design]
    CC1 --> |Violation| ERR[Error: Continuity<br/>Violation]
    
    PD --> RC2[Review Checkpoint]
    RC2 --> |Approved| CC2[Continuity Check]
    RC2 --> |Modify| PD
    
    CC2 --> |Valid| ES[Ethics & Safety]
    
    ES --> RC3[Review Checkpoint]
    RC3 --> CC3[Continuity Check]
    
    CC3 --> MS[Module Selection]
    MS --> RC4[Review Checkpoint]
    
    RC4 --> OD[Output Design]
    OD --> RC5[Review Checkpoint]
    
    RC5 --> VT[Validation Testing]
    VT --> RC6[Review Checkpoint]
    
    RC6 --> DP[Deployment Package]
    DP --> End([Generated Agent])
    
    style FPA fill:#e1f5fe
    style UC fill:#e1f5fe
    style PU fill:#e1f5fe
    style AFC fill:#fff3e0
    style RC1 fill:#f3e5f5
    style RC2 fill:#f3e5f5
    style RC3 fill:#f3e5f5
    style RC4 fill:#f3e5f5
    style RC5 fill:#f3e5f5
    style RC6 fill:#f3e5f5
    style CC1 fill:#ffebee
    style CC2 fill:#ffebee
    style CC3 fill:#ffebee
    style ERR fill:#ff5252,color:#fff
```

## Key Workflow Components

### 1. First-Principles Discovery Phase
- **Use Case Discovery**: Multi-phase questioning to understand the problem
- **Problem Understanding**: Deep analysis of requirements
- **Decomposition**: Breaking down into inputs, transformations, decisions, outputs

### 2. Auto-fill Control Points
- **Before Each Phase**: User selects auto-fill preference
- **After Auto-fill**: Review and modification opportunity
- **Alternative Options**: Presented for user consideration

### 3. Review Checkpoints
- **Purpose**: User approval before proceeding
- **Options**: Approve, Modify, Request Alternatives
- **Rollback**: Can return to previous phases

### 4. Continuity Checks
- **Sacred Continuity**: Ensures locked decisions aren't violated
- **Conflict Detection**: Prevents incompatible choices
- **Immutable Elements**: Core decisions that can't change

### 5. Conditional Routing
```python
# Example routing logic
if state.auto_fill_mode == "review_each":
    next_node = "review_checkpoint"
elif state.continuity_violation:
    next_node = "error_handler"
else:
    next_node = determine_next_phase(state.current_phase)
```

## State Flow

```
WorkflowState {
    // Core Flow
    current_phase: str
    messages: List[Message]
    design_spec: AgentDesignSpec
    
    // User Control
    auto_fill_mode: "full_auto" | "review_each" | "manual"
    user_approvals: Dict[phase, bool]
    modification_requests: List[Request]
    
    // First-Principles
    use_case_analysis: UseCaseAnalysis
    domain_discoveries: DomainDiscoveries
    logical_pipeline: LogicalPipeline
    
    // Continuity
    locked_decisions: List[LockedDecision]
    continuity_hash: str
}
```

## Phase Transitions

| From Phase | Condition | To Phase |
|------------|-----------|----------|
| Any Phase | Review Required | Review Checkpoint |
| Review Checkpoint | Approved | Continuity Check |
| Review Checkpoint | Modify | Previous Phase |
| Continuity Check | Valid | Next Phase |
| Continuity Check | Violation | Error Handler |
| Error Handler | Resolved | Previous Valid State |

## Resumability

The workflow supports full resumability:

1. **State Persistence**: All state saved after each transition
2. **Session Recovery**: Can resume from any checkpoint
3. **Partial Progress**: Completed phases remain locked
4. **Modification History**: All changes tracked

```python
# Resume workflow
resumed_state = await architect.resume_workflow(
    session_id="xxx-yyy-zzz",
    user_input="Continue with manual module selection"
)
```
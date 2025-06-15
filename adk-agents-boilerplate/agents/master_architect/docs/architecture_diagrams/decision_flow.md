# Master Architect V2.0 - Decision Flow

## Decision Points and User Control

```mermaid
graph TB
    subgraph "Initial Analysis"
        Start([User Request]) --> ADA{Analysis<br/>Depth?}
        ADA -->|Quick 5min| QA[Quick Analysis]
        ADA -->|Standard 15min| SA[Standard Analysis]
        ADA -->|Deep 30min| DA[Deep Analysis]
    end
    
    subgraph "Discovery Phase"
        QA --> DQ1[Essential Questions Only]
        SA --> DQ2[Balanced Discovery]
        DA --> DQ3[Comprehensive Discovery]
        
        DQ1 --> UC[Use Case Analysis]
        DQ2 --> UC
        DQ3 --> UC
    end
    
    subgraph "Auto-fill Decision"
        UC --> AFD{Auto-fill<br/>Preference?}
        AFD -->|Full Auto| FA[Apply All Discoveries]
        AFD -->|Review Each| RE[Present Each Discovery]
        AFD -->|Manual| MA[User Provides All]
    end
    
    subgraph "Review Process"
        FA --> RCP1[Review Checkpoint]
        RE --> IRP[Item Review Process]
        MA --> MIP[Manual Input Process]
        
        IRP --> RD{Review<br/>Decision?}
        RD -->|Accept| ACC[Lock Decision]
        RD -->|Modify| MOD[User Modification]
        RD -->|Alternative| ALT[Show Alternatives]
        
        MOD --> ACC
        ALT --> SEL[User Selection]
        SEL --> ACC
    end
    
    subgraph "Continuity Validation"
        ACC --> CV{Continuity<br/>Valid?}
        CV -->|Yes| NP[Next Phase]
        CV -->|No| CR[Conflict Resolution]
        CR --> RES[User Resolves]
        RES --> ACC
    end
    
    style ADA fill:#fff3e0
    style AFD fill:#fff3e0
    style RD fill:#fff3e0
    style CV fill:#ffebee
    style ACC fill:#c8e6c9
```

## Decision Types

### 1. Framework Decisions (User-Controlled)

```mermaid
graph LR
    subgraph "User Chooses"
        AD[Analysis Depth]
        AFP[Auto-fill Preference]
        RM[Review Mode]
    end
    
    subgraph "Options"
        AD --> Q[Quick/Standard/Deep]
        AFP --> FAR[Full/Review/Manual]
        RM --> AMA[Approve/Modify/Alternative]
    end
```

### 2. Discovery Decisions (System-Derived, User-Reviewed)

```mermaid
graph TB
    subgraph "System Discovers"
        UC[Use Case Analysis] --> DD{Domain<br/>Discovery}
        DD --> REG[Regulations]
        DD --> STD[Standards]
        DD --> EDG[Edge Cases]
    end
    
    subgraph "User Reviews"
        REG --> UR1{User<br/>Review}
        STD --> UR2{User<br/>Review}
        EDG --> UR3{User<br/>Review}
        
        UR1 -->|Modify| MREG[Modified Regulations]
        UR2 -->|Modify| MSTD[Modified Standards]
        UR3 -->|Modify| MEDG[Modified Edge Cases]
    end
```

### 3. Locked Decisions (Immutable)

```mermaid
graph TB
    subgraph "Phase 1 Locks"
        DOM[Domain] --> L1[🔒 Locked]
        PUR[Purpose] --> L2[🔒 Locked]
        USR[Target Users] --> L3[🔒 Locked]
    end
    
    subgraph "Phase 2 Locks"
        CREG[Core Regulations] --> L4[🔒 Locked]
        CSTD[Core Standards] --> L5[🔒 Locked]
    end
    
    subgraph "Phase 3 Locks"
        ARCH[Architecture Pattern] --> L6[🔒 Locked]
        FLOW[Data Flow] --> L7[🔒 Locked]
    end
    
    L1 --> SC[Sacred Continuity]
    L2 --> SC
    L3 --> SC
    L4 --> SC
    L5 --> SC
    L6 --> SC
    L7 --> SC
```

## Decision Flow Examples

### Example 1: Healthcare Agent with Full Review

```
1. User: "Build a patient monitoring system"
   → Choice: analysis_depth = "deep"
   → Choice: auto_fill_preference = "review_each"

2. System: Discovers HIPAA requirement
   → Presents: "HIPAA applies because you handle patient health data"
   → User: Reviews and accepts

3. System: Discovers real-time monitoring standard
   → Presents: "HL7 FHIR for health data exchange"
   → User: Modifies to "Custom REST API with HL7 mapping"

4. System: Derives edge case "sensor failure"
   → Presents: "What if monitoring device loses connection?"
   → User: Accepts and adds "Also handle battery low"
```

### Example 2: Financial Agent with Quick Mode

```
1. User: "quick: Build a expense tracker"
   → Auto: analysis_depth = "quick"
   → Choice: auto_fill_preference = "full_auto"

2. System: Rapid discovery (5 minutes)
   → Discovers: Basic financial data handling
   → Applies: PCI-DSS lite, SOX basics
   → User: Reviews complete package at checkpoint

3. User: Approves with minor modification
   → Removes: SOX (not needed for personal use)
   → Proceeds: To pipeline design
```

## Review Checkpoint Details

### Information Presented at Each Checkpoint

```python
review_data = {
    "phase": "domain_setup",
    "auto_filled": {
        "regulations": [
            {
                "name": "HIPAA",
                "reason": "Handles patient health information",
                "requirements": [...],
                "confidence": 0.95
            }
        ],
        "standards": [...],
        "edge_cases": [...]
    },
    "alternatives": {
        "regulations": ["GDPR", "State privacy laws"],
        "standards": ["Custom API", "DICOM"],
    },
    "explanation": "Based on your use case analysis...",
    "impact": "These choices will affect..."
}
```

### User Actions at Checkpoints

```mermaid
graph TB
    RC[Review Checkpoint] --> A{Action?}
    
    A -->|Approve All| AA[Continue to Next Phase]
    A -->|Modify Selected| MS[Modification Interface]
    A -->|Request Alternatives| RA[Show Other Options]
    A -->|Add Custom| AC[Custom Input]
    A -->|Rollback| RB[Return to Previous]
    
    MS --> VAL[Validate Changes]
    RA --> SEL[Select Alternative]
    AC --> VAL
    
    VAL --> CON{Continuity<br/>Check}
    CON -->|Pass| AA
    CON -->|Fail| ERR[Show Conflict]
```

## Modification Flow

### Granular Modification Interface

```
Current: HIPAA, HITECH, State Privacy Laws

Actions:
[✓] HIPAA - Required for patient data
[✓] HITECH - Required for electronic records
[×] State Privacy Laws - Remove (operating federally)
[+] Add Custom Regulation

Explanation for changes: Operating as federal telehealth provider
```

### Conflict Resolution

```
⚠️ Continuity Conflict Detected

Locked Decision (Phase 1): Healthcare domain with patient data
Attempted Change: Remove HIPAA requirement

This conflicts because:
- Healthcare domain requires health data protections
- Patient data was identified as core input

Options:
1. Keep HIPAA requirement (Recommended)
2. Change domain classification (Requires Phase 1 revision)
3. Provide justification for exception
```

## Decision Traceability

### Every Decision Records

```python
decision_record = {
    "id": "decision_001",
    "phase": "domain_setup",
    "type": "regulation_selection",
    "value": "HIPAA",
    "source": "discovered",  # discovered/user/auto-filled
    "rationale": "Handles PHI as identified in use case",
    "alternatives_considered": ["GDPR", "None"],
    "user_action": "approved",  # approved/modified/replaced
    "timestamp": "2024-01-15T10:30:00Z",
    "locked": True,
    "traceable_to": {
        "use_case_element": "patient health records",
        "analysis_finding": "PHI data type detected"
    }
}
```

### Decision Audit Trail

```
Phase 1: Project Initiation
├── Domain: Healthcare [USER INPUT] [LOCKED]
├── Purpose: Patient monitoring [USER INPUT] [LOCKED]
└── Users: Healthcare providers [USER MODIFIED] [LOCKED]

Phase 2: Domain Setup  
├── HIPAA [DISCOVERED] [APPROVED] [LOCKED]
├── HL7 FHIR [DISCOVERED] [MODIFIED to REST+HL7] [LOCKED]
└── Edge Case: Sensor failure [DISCOVERED] [APPROVED]

Phase 3: Pipeline Design
├── Pattern: Event-driven [DERIVED] [APPROVED] [LOCKED]
├── Real-time processing [DERIVED] [APPROVED] [LOCKED]
└── Redundancy: Active-passive [USER ADDED] [LOCKED]
```

## Best Practices for Decision Making

### 1. When to Use Each Auto-fill Mode

- **Full Auto**: 
  - Simple, well-understood domains
  - Proof of concepts
  - When you trust the system's judgment

- **Review Each**:
  - Production systems
  - Regulated industries  
  - When you need full control

- **Manual**:
  - Highly specialized domains
  - When you have specific requirements
  - Learning the system

### 2. Effective Review Strategies

```python
# Review high-impact decisions carefully
if decision.impact == "high":
    # Take time to understand implications
    # Consider alternatives
    # Document reasoning for modifications

# Batch similar decisions
if decision.type in ["edge_cases", "error_handling"]:
    # Review as a group
    # Ensure consistency
    # Look for patterns
```

### 3. Modification Guidelines

- **Be Specific**: Explain why modifications are needed
- **Consider Impact**: Understand downstream effects
- **Maintain Consistency**: Ensure modifications align with locked decisions
- **Document Rationale**: Future you will thank present you
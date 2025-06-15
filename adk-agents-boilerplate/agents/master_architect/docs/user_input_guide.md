# Master Architect V2.0 - User Input Guide

## Overview

Master Architect V2.0 supports multiple ways for users to create agents, from quick one-line commands to detailed interactive workflows.

## Input Methods

### 1. Quick Create Mode (Fastest)

Create an agent with a single natural language command:

```
quick: create a customer service chatbot for handling returns

quick: build a medical diagnosis assistant with HIPAA compliance

quick: make a financial advisor bot for portfolio management
```

**What happens:**
- Natural language is processed by RequirementsMapper
- Intents, capabilities, and constraints are extracted
- Appropriate modules are selected automatically
- Agent is generated immediately
- You can review and modify after

### 2. Enhanced Workflow Mode (Most Control)

Start an interactive session with auto-fill assistance:

```
enhanced: create a healthcare appointment system

workflow: build an e-commerce recommendation engine
```

**What happens:**
1. Choose auto-fill preference (auto/manual/hybrid)
2. Review and edit AI suggestions at each phase
3. Full control over every decision
4. Visual feedback and explanations

### 3. Standard Workflow Mode

Traditional step-by-step creation:

```
create agent

I want to build a data analysis assistant
```

**What happens:**
- 8-phase workflow with approval gates
- AI assistance at each step
- Can revise any phase before finalizing

## Input Examples by Phase

### Phase 1: Project Initiation

**Natural Language:**
```
"I need an AI assistant for my medical clinic that helps schedule appointments, 
answer patient questions, and manage prescriptions while being HIPAA compliant"
```

**Structured Input:**
```
Domain: Healthcare
Purpose: Patient management and support
Users: Doctors, nurses, patients
Scale: Medium (100-1000 users/day)
```

### Phase 2: Domain Configuration

**Auto-fill Review Response:**
```
Accept all                    # Use all AI suggestions
Edit regulations - add GDPR   # Add specific item
Remove edge case 3           # Remove specific item
Replace all with my list     # Provide own values
```

**Manual Mode Input:**
```
Regulations: HIPAA, HITECH, State Medical Board Rules
Standards: HL7 FHIR, ICD-10
Edge Cases: Emergency overrides, System downtime, Insurance denials
Success Metrics: 99.9% uptime, <2s response time
```

### Phase 3: Pipeline Design

**Pattern Selection:**
```
"Use event-driven architecture"
"Sequential pipeline with error handling"
"Parallel processing for high throughput"
```

**Visual Diagram Request:**
```
"Show me a diagram"
"Visualize the pipeline"
```

### Phase 4: Ethics & Safety

**Configuration Options:**
```
Tone: empathetic              # For healthcare/support
Safety: strict                 # For regulated domains
Bias detection: enabled        # Quantitative analysis
Compliance: HIPAA, GDPR       # Specific requirements
```

### Phase 5: Module Selection

**Auto-Selected Review:**
```
Accept modules
Add emotional_intelligence
Remove rag_module
Show alternatives
```

**Manual Selection:**
```
Core: streaming, mcp_integration
Specialized: medical_triage, bias_detector
Domain: healthcare_knowledge
Tools: appointment_scheduler
```

### Phase 6: Output Configuration

**Format Preferences:**
```
Format: conversational with empathy
Density: detailed for professionals
Features: citations, confidence scores
Examples: show me examples
```

### Phase 7: Validation & Testing

**Test Scenarios:**
```
"Test with: Patient asking about symptoms"
"Validate: Emergency appointment request"
"Check bias: Use diverse patient names"
```

### Phase 8: Deployment

**Final Actions:**
```
Deploy                        # Generate full package
Edit ethics                   # Go back to modify
Save draft                    # Save for later
Export config                 # Get configuration only
```

## Advanced Input Features

### 1. Constraints Specification

**Performance Constraints:**
```
"Must respond in under 100ms"
"Support 10,000 concurrent users"
"Use less than 256MB memory"
```

**Safety Constraints:**
```
"Never provide medical diagnoses"
"Always require authentication"
"Log all sensitive data access"
```

### 2. Module Configuration

**With Parameters:**
```
"Use RAG with medical knowledge base"
"Enable streaming with 50ms chunks"
"Bias detection with 0.1 threshold"
```

### 3. Integration Requirements

**External Systems:**
```
"Integrate with Epic EHR"
"Connect to Stripe payments"
"Use OpenAI GPT-4"
```

### 4. Compliance Specifications

**Regulatory Requirements:**
```
"HIPAA compliant with BAA"
"GDPR with right to deletion"
"SOC 2 Type II certified"
```

## Navigation Commands

During workflow, you can:

```
back                          # Go to previous phase
edit domain                   # Jump to specific phase
status                        # See current configuration
help                          # Get assistance
abort                         # Cancel and start over
save draft                    # Save progress
```

## Tips for Best Results

1. **Be Specific**: "Healthcare chatbot" → "HIPAA-compliant medical triage bot for emergency departments"

2. **Include Constraints**: "Must respond in <2 seconds and handle 1000 users"

3. **Mention Integrations**: "Integrate with Epic EHR and Twilio SMS"

4. **Specify Users**: "For doctors and nurses in hospital settings"

5. **State Requirements**: "Need audit logs and encryption"

## Examples by Industry

### Healthcare
```
quick: create a HIPAA-compliant patient intake assistant that integrates with Epic EHR, 
handles insurance verification, and provides appointment scheduling with <2s response time
```

### Finance
```
enhanced: build a financial advisor bot for high-net-worth clients that provides 
portfolio analysis, tax optimization suggestions, and integrates with Charles Schwab API 
while maintaining SEC compliance
```

### Education
```
workflow: design an AI tutor for K-12 mathematics that adapts to learning styles, 
provides visual explanations, tracks progress, and complies with FERPA and COPPA
```

### E-commerce
```
quick: make a product recommendation engine that analyzes purchase history, 
handles real-time inventory, supports 50k concurrent users, and integrates with Shopify
```

## Output Formats

Master Architect V2.0 generates:

1. **Complete Agent Package**
   - Source code (Python)
   - Configuration files
   - Tests
   - Documentation
   - Deployment scripts

2. **Visual Artifacts**
   - Architecture diagrams
   - Pipeline flowcharts
   - Module dependency graphs

3. **Validation Reports**
   - Bias analysis scores
   - Performance estimates
   - Compliance checklist
   - Test results

## Conclusion

Master Architect V2.0 transforms natural language requirements into production-ready agents. Whether you prefer quick commands or detailed control, the system adapts to your working style while ensuring best practices, safety, and compliance.
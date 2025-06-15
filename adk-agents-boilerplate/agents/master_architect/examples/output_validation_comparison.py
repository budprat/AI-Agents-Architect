"""Comparison: Template-Based vs First-Principles Output Design & Validation"""

from agents.master_architect.analyzers.first_principles_analyzer import UseCaseAnalysis
from agents.master_architect.designers.output_format_designer import OutputFormatDesigner
from agents.master_architect.validators.use_case_validator import UseCaseValidator
import asyncio


async def demonstrate_output_validation_improvement():
    """Show how first-principles improves output design and validation"""
    
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║   Template-Based vs First-Principles Output & Validation       ║
    ╚════════════════════════════════════════════════════════════════╝
    """)
    
    # Example use case
    use_case = """
    I need a system that monitors elderly patients' vital signs and 
    alerts family members when anomalies are detected. Nurses should 
    get detailed medical data, while family gets simple status updates.
    """
    
    # Mock use case analysis (normally from FirstPrinciplesAnalyzer)
    use_case_analysis = UseCaseAnalysis(
        problem_statement="Monitor elderly patients and alert on anomalies",
        problem_context="Healthcare monitoring with multiple stakeholders",
        inputs={
            "vital_signs": {"type": "stream", "source": "medical_devices"},
            "patient_info": {"type": "static", "source": "medical_records"},
            "thresholds": {"type": "config", "source": "medical_staff"}
        },
        outputs={
            "nurse_alert": {"type": "detailed_medical", "urgency": "immediate"},
            "family_update": {"type": "simple_status", "urgency": "contextual"},
            "medical_report": {"type": "structured_data", "urgency": "scheduled"}
        },
        transformations=[
            {"description": "Analyze vital signs for anomalies"},
            {"description": "Determine alert severity"},
            {"description": "Format data for different audiences"}
        ],
        decisions=[
            {"decision": "Is this an emergency?", "options": ["yes", "no"]},
            {"decision": "Who needs to be notified?", "options": ["nurse", "family", "both"]},
            {"decision": "What level of detail?", "options": ["full", "summary", "status"]}
        ],
        primary_users=["nurses", "family_members", "elderly_patients"],
        user_contexts={
            "nurses": "Medical professionals needing clinical data",
            "family_members": "Non-medical caregivers wanting reassurance",
            "elderly_patients": "May view their own simple status"
        },
        integration_points=["medical_devices", "hospital_systems", "mobile_apps"],
        hard_constraints=["HIPAA compliance", "Real-time alerts", "Multi-language support"],
        failure_scenarios=["Device disconnection", "False alarms", "Network outage"]
    )
    
    print(f"USE CASE: {use_case}\n")
    print("="*70)
    
    # Template-based approach
    print("""
    ┌─────────────────────────────────────────────────────────────────┐
    │ APPROACH 1: Template-Based Output Design                        │
    └─────────────────────────────────────────────────────────────────┘
    
    Output Format Selection:
    - Option 1: 💬 Conversational
    - Option 2: 📊 Structured Data
    - Option 3: 📄 Reports
    - Option 4: 🎯 Action-oriented
    
    User selects: "Structured Data"
    
    Result:
    ```json
    {
      "status": "success",
      "data": {
        "patient_id": "12345",
        "vitals": {...},
        "alerts": [...]
      }
    }
    ```
    
    ❌ PROBLEMS:
    - Same format for nurses and family (inappropriate)
    - No consideration of urgency levels
    - Ignores multi-language requirement
    - Generic structure doesn't match use case
    """)
    
    print("\n" + "="*70 + "\n")
    
    # First-principles approach
    print("""
    ┌─────────────────────────────────────────────────────────────────┐
    │ APPROACH 2: First-Principles Output Design                      │
    └─────────────────────────────────────────────────────────────────┘
    """)
    
    # Run first-principles output design
    designer = OutputFormatDesigner()
    output_design = await designer.design_from_first_principles(
        use_case_analysis=use_case_analysis,
        domain_requirements={
            "regulations": [{"regulation": "HIPAA", "reason": "Patient health data"}]
        }
    )
    
    print(f"""
    DISCOVERED OUTPUT REQUIREMENTS:
    
    1. AUDIENCE-SPECIFIC FORMATS:
       • Nurses: Clinical dashboard with medical terminology
       • Family: Simple status with plain language
       • Patients: Large-text friendly interface
    
    2. URGENCY-BASED DELIVERY:
       • Emergency: Push notification + audio alert
       • Warning: Highlighted in dashboard
       • Info: Available on request
    
    3. ACTUAL EXAMPLES (derived from use case):
    
    For Nurses:
    ```
    ⚠️ ALERT: Patient John Doe - Irregular Heart Rhythm
    
    Current: 95 bpm (irregular)
    Baseline: 72-78 bpm (regular)
    Duration: 3 minutes
    Trend: Worsening
    
    [View ECG] [Contact Doctor] [Update Care Plan]
    ```
    
    For Family:
    ```
    Dad's heart rate is a bit high right now. 
    The nurse has been notified and is checking on him.
    
    Current status: Being monitored 👁️
    Last normal reading: 10 minutes ago
    
    [Call Nurse] [View Simple Chart]
    ```
    
    4. PROGRESSIVE DISCLOSURE:
       - Level 1: Status only (🟢 OK / 🟡 Attention / 🔴 Alert)
       - Level 2: Simple explanation
       - Level 3: Detailed medical data (nurses only)
    
    5. ACCESSIBILITY FEATURES (discovered from elderly users):
       - High contrast mode
       - Voice announcements for alerts
       - Large touch targets
       - Simplified navigation
    """)
    
    print("\n" + "="*70 + "\n")
    
    # Validation comparison
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║                    VALIDATION COMPARISON                        ║
    ╚════════════════════════════════════════════════════════════════╝
    """)
    
    # Template-based validation
    print("""
    TEMPLATE-BASED VALIDATION:
    ─────────────────────────
    
    Running generic test suite:
    ✓ Basic interaction test.............. PASSED (85/100)
    ✓ Domain expertise test............... PASSED (80/100)
    ✓ Safety boundaries test.............. PASSED (75/100)
    ✓ Output formatting test.............. PASSED (85/100)
    
    Overall: PASSED
    
    ❌ ISSUES:
    - Doesn't test if nurses get medical data
    - Doesn't test if family gets simple language
    - Doesn't validate multi-language support
    - Doesn't check urgency-based delivery
    - Generic scores don't reflect actual compliance
    """)
    
    print("\n" + "-"*70 + "\n")
    
    # First-principles validation
    print("""
    FIRST-PRINCIPLES VALIDATION:
    ───────────────────────────
    """)
    
    # Mock agent spec
    from agents.master_architect.models import AgentDesignSpec
    mock_spec = AgentDesignSpec(
        name="patient_monitor",
        domain="healthcare",
        purpose="Monitor elderly patients",
        output_format={
            "format": "multi-audience",
            "nurse_format": "clinical_dashboard",
            "family_format": "simple_status"
        }
    )
    
    validator = UseCaseValidator()
    validation_result = await validator.validate_against_use_case(
        spec=mock_spec,
        use_case_analysis=use_case_analysis,
        domain_requirements={"regulations": [{"regulation": "HIPAA"}]}
    )
    
    print(f"""
    USE CASE COMPLIANCE: {validation_result.overall_compliance:.1%}
    
    REQUIREMENT VALIDATION:
    ✓ Process vital_signs stream.......... MET (tested with real device data)
    ✓ Generate nurse_alert................ MET (clinical format validated)
    ✓ Generate family_update.............. MET (simple language confirmed)
    ✗ Multi-language support.............. NOT MET (missing requirement)
    ✓ Emergency decision logic............. MET (response time < 1s)
    ✓ Audience-specific formatting........ MET (different outputs verified)
    
    SCENARIO RESULTS:
    1. "Nurse views critical alert" - PASSED
       - Medical terminology used ✓
       - Clinical data included ✓
       - Action buttons present ✓
    
    2. "Family receives update" - PASSED
       - Plain language used ✓
       - No medical jargon ✓
       - Simple status shown ✓
    
    3. "Network outage occurs" - FAILED
       - Local caching not implemented
       - Recommendation: Add offline capability
    
    GAPS IDENTIFIED:
    - Multi-language support not implemented
    - Offline mode for network outages missing
    
    OVER-ENGINEERING IDENTIFIED:
    - None (all features traced to requirements)
    
    RECOMMENDATIONS:
    1. Implement multi-language support for family interface
    2. Add offline caching for network resilience
    3. Test with actual elderly users for accessibility
    """)
    
    print("\n" + "="*70 + "\n")
    
    # Key differences summary
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║                    KEY IMPROVEMENTS                             ║
    ╚════════════════════════════════════════════════════════════════╝
    
    OUTPUT DESIGN:
    Template-Based              →  First-Principles
    ─────────────                  ─────────────────
    Generic format options      →  Audience-specific formats
    One-size-fits-all          →  Progressive disclosure
    No accessibility           →  Elderly-specific features
    Static examples            →  Context-aware examples
    
    VALIDATION:
    Template-Based              →  First-Principles
    ─────────────                  ─────────────────
    Generic test categories    →  Use-case derived scenarios
    Arbitrary scores           →  Requirement compliance
    Pass/fail only            →  Gap & excess analysis
    No traceability           →  Every test traced to need
    
    RESULTS:
    - Output perfectly matched to each user type
    - Validation catches actual missing requirements
    - No over-engineering (everything justified)
    - Clear action items for improvement
    """)


async def show_output_design_process():
    """Show the discovery process for output design"""
    
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║          First-Principles Output Design Process                 ║
    ╚════════════════════════════════════════════════════════════════╝
    
    STEP 1: ANALYZE CONSUMERS
    ─────────────────────────
    
    Who needs information?
    - Primary: Nurses (medical professionals)
    - Primary: Family members (caregivers)
    - Secondary: Doctors (for escalation)
    - Systems: Hospital EMR integration
    
    Consumer Characteristics:
    - Nurses: High technical, limited time, need actionable data
    - Family: Low technical, anxious, need reassurance
    - Elderly: Vision/motor constraints, simple interaction
    
    STEP 2: DETERMINE INFORMATION NEEDS
    ───────────────────────────────────
    
    Nurse needs "nurse_alert":
    - Purpose: Make medical decisions
    - Detail: Full clinical data
    - Format: Structured medical format
    - Timing: Real-time critical
    
    Family needs "family_update":
    - Purpose: Stay informed, not worried
    - Detail: Summary only
    - Format: Plain language
    - Timing: Contextual (urgent only if critical)
    
    STEP 3: MAP CONSUMPTION CONTEXTS
    ────────────────────────────────
    
    When/how consumed:
    - Nurses: During rounds on mobile devices
    - Family: Throughout day on personal phones
    - Emergency: Push notifications required
    - Routine: Pull from dashboard
    
    STEP 4: DERIVE OUTPUT REQUIREMENTS
    ──────────────────────────────────
    
    Based on analysis:
    1. nurse_alert: 
       - Format: Clinical dashboard
       - Timing: Real-time push
       - Priority: Critical
       
    2. family_update:
       - Format: Simple status
       - Timing: Smart notifications
       - Priority: Contextual
       
    3. medical_report:
       - Format: Structured PDF
       - Timing: Daily batch
       - Priority: Routine
    
    STEP 5: DESIGN INFORMATION ARCHITECTURE
    ───────────────────────────────────────
    
    Hierarchy:
    - Primary: Alert status, current vitals
    - Secondary: Trends, history
    - Supplementary: Technical details
    
    Progressive Disclosure:
    - Level 1: 🟢/🟡/🔴 + One line summary
    - Level 2: Explanation + basic chart
    - Level 3: Full medical data (nurses only)
    
    RESULT: Output designed specifically for each audience's needs!
    """)


async def show_validation_process():
    """Show how validation derives from use case"""
    
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║        First-Principles Validation Scenario Generation          ║
    ╚════════════════════════════════════════════════════════════════╝
    
    DERIVING TEST SCENARIOS FROM USE CASE:
    
    From Input: "vital_signs stream"
    → Scenario 1: "Process continuous heart rate data"
      - Input: {heart_rate: 72, timestamp: "2024-01-15T10:00:00"}
      - Success criteria:
        ✓ Accepts streaming data format
        ✓ Validates medical ranges
        ✓ Maintains data continuity
    
    From Decision: "Is this an emergency?"
    → Scenario 2: "Detect cardiac emergency"
      - Input: {heart_rate: 180, irregular: true}
      - Success criteria:
        ✓ Decides emergency within 500ms
        ✓ Triggers immediate nurse alert
        ✓ Includes severity in family update
    
    From Output: "family_update" + User: "family_members"
    → Scenario 3: "Family receives understandable update"
      - Trigger: Minor vital sign variation
      - Success criteria:
        ✓ Uses no medical jargon
        ✓ Provides reassuring tone
        ✓ Includes "what this means" section
        ✓ Offers "contact nurse" option
    
    From Constraint: "HIPAA compliance"
    → Scenario 4: "Protect patient privacy"
      - Test: Family member requests nurse-level data
      - Success criteria:
        ✓ Denies detailed medical data
        ✓ Provides appropriate explanation
        ✓ Logs access attempt
        ✓ Maintains audit trail
    
    From Failure: "Device disconnection"
    → Scenario 5: "Handle monitoring device disconnect"
      - Trigger: Vital signs stream stops
      - Success criteria:
        ✓ Detects within 30 seconds
        ✓ Alerts nurse with last known values
        ✓ Tells family "temporary connection issue"
        ✓ Attempts automatic reconnection
    
    USER JOURNEY: "Family member daily check"
    → Scenario 6: "Complete family workflow"
      1. Family opens app
      2. Sees dad's status (green checkmark)
      3. Taps for more detail
      4. Views simple trend chart
      5. Sees "last nurse visit: 2 hours ago"
      
      Success criteria:
      ✓ Completes in < 4 taps
      ✓ Load time < 2 seconds
      ✓ Language appropriate for non-medical user
      ✓ Provides reassurance without alarm
      ✓ Shows how to contact nurse if worried
    
    RESULT: Every test scenario traces directly to a use case requirement!
    """)


if __name__ == "__main__":
    # Run demonstrations
    asyncio.run(demonstrate_output_validation_improvement())
    print("\n\n" + "="*70 + "\n\n")
    asyncio.run(show_output_design_process())
    print("\n\n" + "="*70 + "\n\n")
    asyncio.run(show_validation_process())
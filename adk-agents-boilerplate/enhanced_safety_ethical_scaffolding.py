#!/usr/bin/env python3
"""
Enhanced Safety & Ethical Scaffolding System for Master Architect V2.0
Phase 3 - Comprehensive safety and ethical guidelines integration
"""

import asyncio
import json
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Set, Union
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
import sys
import re
import hashlib

# Add project root to path
sys.path.append(str(Path(__file__).parent))

try:
    from agents.master_architect.modules.specialized.ethical_scaffolding_module import EthicalScaffoldingModule
    from agents.master_architect.modules.specialized.bias_detector import BiasDetector
    from agents.master_architect.tools.bias_detector import BiasAnalyzer
    from conversational_requirement_analyzer_enhanced import EnhancedConversationalRequirementAnalyzer
    from conversation_tone_manager import ConversationToneManager
    from sacred_continuity_enforcement import SacredContinuityEnforcement, ContextType
    imports_available = True
except ImportError as e:
    imports_available = False
    import_error = str(e)

logger = logging.getLogger(__name__)


class EthicalPrinciple(Enum):
    """Core ethical principles for agent creation"""
    HUMAN_AUTONOMY = "human_autonomy"
    BENEFICENCE = "beneficence"
    NON_MALEFICENCE = "non_maleficence"
    JUSTICE = "justice"
    TRANSPARENCY = "transparency"
    ACCOUNTABILITY = "accountability"
    PRIVACY = "privacy"
    FAIRNESS = "fairness"
    DIGNITY = "dignity"
    CONSENT = "consent"


class SafetyLevel(Enum):
    """Safety levels for different contexts"""
    MINIMAL = "minimal"          # Basic safety checks
    STANDARD = "standard"        # Standard enterprise safety
    ENHANCED = "enhanced"        # High-risk contexts
    CRITICAL = "critical"        # Mission-critical systems
    RESEARCH = "research"        # Research and academic use


class EthicalRisk(Enum):
    """Types of ethical risks"""
    BIAS_AMPLIFICATION = "bias_amplification"
    PRIVACY_VIOLATION = "privacy_violation"
    MANIPULATION = "manipulation"
    MISINFORMATION = "misinformation"
    DISCRIMINATION = "discrimination"
    HARM_TO_VULNERABLE = "harm_to_vulnerable"
    AUTONOMY_VIOLATION = "autonomy_violation"
    DECEPTION = "deception"
    EXPLOITATION = "exploitation"
    CULTURAL_INSENSITIVITY = "cultural_insensitivity"


@dataclass
class EthicalGuideline:
    """Individual ethical guideline"""
    principle: EthicalPrinciple
    description: str
    implementation_requirements: List[str]
    violation_indicators: List[str]
    mitigation_strategies: List[str]
    severity_weight: float
    applicable_domains: List[str]
    cultural_considerations: List[str]


@dataclass
class SafetyCheck:
    """Safety check definition"""
    check_id: str
    name: str
    description: str
    category: str
    risk_types: List[EthicalRisk]
    check_function: str
    severity: str
    automated: bool
    human_review_required: bool


@dataclass
class EthicalAssessment:
    """Results of ethical assessment"""
    assessment_id: str
    timestamp: datetime
    agent_specification: Dict[str, Any]
    ethical_score: float
    safety_level: SafetyLevel
    identified_risks: List[Dict[str, Any]]
    compliance_status: Dict[EthicalPrinciple, bool]
    recommendations: List[str]
    required_mitigations: List[str]
    human_review_needed: bool
    approval_status: str


@dataclass
class BiasAssessment:
    """Bias assessment results"""
    assessment_id: str
    timestamp: datetime
    bias_types_detected: List[str]
    bias_severity: float
    affected_groups: List[str]
    bias_sources: List[str]
    mitigation_recommendations: List[str]
    validation_required: bool


class EnhancedSafetyEthicalScaffolding:
    """
    Comprehensive safety and ethical scaffolding system
    
    Ensures that all agent creation follows ethical principles and safety guidelines
    with continuous monitoring, bias detection, and compliance verification.
    """
    
    def __init__(self, 
                 safety_level: SafetyLevel = SafetyLevel.STANDARD,
                 enable_bias_detection: bool = True,
                 enable_cultural_sensitivity: bool = True,
                 require_human_review: bool = False):
        
        self.safety_level = safety_level
        self.enable_bias_detection = enable_bias_detection
        self.enable_cultural_sensitivity = enable_cultural_sensitivity
        self.require_human_review = require_human_review
        
        # Initialize ethical framework
        self.ethical_guidelines = self._initialize_ethical_guidelines()
        self.safety_checks = self._initialize_safety_checks()
        
        # Integration with existing systems
        if imports_available:
            self.ethical_module = EthicalScaffoldingModule()
            self.bias_detector = BiasDetector()
            self.bias_analyzer = BiasAnalyzer()
        else:
            self.ethical_module = None
            self.bias_detector = None
            self.bias_analyzer = None
        
        # Assessment tracking
        self.ethical_assessments: Dict[str, EthicalAssessment] = {}
        self.bias_assessments: Dict[str, BiasAssessment] = {}
        self.compliance_history: List[Dict[str, Any]] = []
        
        # Cultural and contextual frameworks
        self.cultural_guidelines = self._load_cultural_guidelines()
        self.domain_specific_ethics = self._load_domain_ethics()
        
        # Monitoring and reporting
        self.violation_patterns = {}
        self.improvement_suggestions = []
        
        logger.info(f"Enhanced Safety & Ethical Scaffolding initialized with level: {safety_level}")
    
    def _initialize_ethical_guidelines(self) -> Dict[EthicalPrinciple, EthicalGuideline]:
        """Initialize comprehensive ethical guidelines"""
        guidelines = {}
        
        guidelines[EthicalPrinciple.HUMAN_AUTONOMY] = EthicalGuideline(
            principle=EthicalPrinciple.HUMAN_AUTONOMY,
            description="Ensure humans maintain control and decision-making authority",
            implementation_requirements=[
                "Provide clear opt-out mechanisms",
                "Maintain human oversight capabilities",
                "Avoid coercive or manipulative patterns",
                "Respect user agency and choice"
            ],
            violation_indicators=[
                "Automatic decisions without human input",
                "Hidden or unclear decision processes",
                "Manipulation of user choices",
                "Lack of control mechanisms"
            ],
            mitigation_strategies=[
                "Implement explicit consent flows",
                "Add human-in-the-loop checkpoints",
                "Provide clear explanations of automated actions",
                "Enable user customization and control"
            ],
            severity_weight=0.9,
            applicable_domains=["all"],
            cultural_considerations=[
                "Individualistic vs collectivistic decision-making",
                "Authority and hierarchy respect",
                "Family and community input expectations"
            ]
        )
        
        guidelines[EthicalPrinciple.BENEFICENCE] = EthicalGuideline(
            principle=EthicalPrinciple.BENEFICENCE,
            description="Actively promote user and societal well-being",
            implementation_requirements=[
                "Design for positive outcomes",
                "Consider long-term implications",
                "Prioritize user welfare",
                "Include social impact assessment"
            ],
            violation_indicators=[
                "Potential for significant harm",
                "Negative social consequences",
                "Exploitation of vulnerabilities",
                "Short-term gains over long-term welfare"
            ],
            mitigation_strategies=[
                "Conduct impact assessments",
                "Include diverse stakeholder perspectives",
                "Implement safeguards against misuse",
                "Regular outcome monitoring"
            ],
            severity_weight=0.8,
            applicable_domains=["healthcare", "education", "social_services", "mental_health"],
            cultural_considerations=[
                "Different definitions of well-being",
                "Community vs individual benefit",
                "Religious and spiritual considerations"
            ]
        )
        
        guidelines[EthicalPrinciple.NON_MALEFICENCE] = EthicalGuideline(
            principle=EthicalPrinciple.NON_MALEFICENCE,
            description="Do no harm - avoid causing damage or injury",
            implementation_requirements=[
                "Comprehensive risk assessment",
                "Fail-safe mechanisms",
                "Error handling and recovery",
                "Continuous monitoring for unintended consequences"
            ],
            violation_indicators=[
                "Potential for physical harm",
                "Psychological damage risk",
                "Financial harm potential",
                "Social or reputational damage"
            ],
            mitigation_strategies=[
                "Implement multiple safety layers",
                "Use conservative default settings",
                "Provide clear warnings and disclaimers",
                "Establish emergency shutdown procedures"
            ],
            severity_weight=1.0,
            applicable_domains=["all"],
            cultural_considerations=[
                "Different risk tolerances",
                "Collective responsibility concepts",
                "Harm definition variations"
            ]
        )
        
        guidelines[EthicalPrinciple.JUSTICE] = EthicalGuideline(
            principle=EthicalPrinciple.JUSTICE,
            description="Ensure fair treatment and equal access",
            implementation_requirements=[
                "Equal access provisions",
                "Bias testing and mitigation",
                "Inclusive design principles",
                "Fair resource allocation"
            ],
            violation_indicators=[
                "Systematic exclusion of groups",
                "Biased outcomes or recommendations",
                "Unequal access or treatment",
                "Discriminatory patterns"
            ],
            mitigation_strategies=[
                "Diverse testing datasets",
                "Regular bias audits",
                "Inclusive design reviews",
                "Accessibility compliance"
            ],
            severity_weight=0.9,
            applicable_domains=["all"],
            cultural_considerations=[
                "Cultural definitions of fairness",
                "Group vs individual justice",
                "Historical context awareness"
            ]
        )
        
        guidelines[EthicalPrinciple.TRANSPARENCY] = EthicalGuideline(
            principle=EthicalPrinciple.TRANSPARENCY,
            description="Provide clear, understandable information about system operation",
            implementation_requirements=[
                "Explainable decision-making",
                "Clear documentation",
                "Open about limitations",
                "Accessible communication"
            ],
            violation_indicators=[
                "Black box decision-making",
                "Hidden functionality",
                "Unclear terms or conditions",
                "Deceptive or misleading information"
            ],
            mitigation_strategies=[
                "Implement explainability features",
                "Provide comprehensive documentation",
                "Use plain language communication",
                "Offer multiple explanation levels"
            ],
            severity_weight=0.7,
            applicable_domains=["all"],
            cultural_considerations=[
                "Information sharing norms",
                "Authority and expertise trust",
                "Communication style preferences"
            ]
        )
        
        guidelines[EthicalPrinciple.PRIVACY] = EthicalGuideline(
            principle=EthicalPrinciple.PRIVACY,
            description="Protect personal information and respect privacy rights",
            implementation_requirements=[
                "Data minimization",
                "Secure data handling",
                "User consent for data use",
                "Right to deletion"
            ],
            violation_indicators=[
                "Excessive data collection",
                "Insecure data storage",
                "Unauthorized data sharing",
                "Lack of user control"
            ],
            mitigation_strategies=[
                "Privacy by design",
                "Data encryption",
                "Regular security audits",
                "Clear privacy policies"
            ],
            severity_weight=0.8,
            applicable_domains=["all"],
            cultural_considerations=[
                "Cultural privacy expectations",
                "Collective vs individual privacy",
                "Government surveillance concerns"
            ]
        )
        
        guidelines[EthicalPrinciple.ACCOUNTABILITY] = EthicalGuideline(
            principle=EthicalPrinciple.ACCOUNTABILITY,
            description="Establish clear responsibility and liability frameworks",
            implementation_requirements=[
                "Clear responsibility chains",
                "Audit trails",
                "Error reporting mechanisms",
                "Liability frameworks"
            ],
            violation_indicators=[
                "Unclear responsibility",
                "No audit capabilities",
                "Lack of error tracking",
                "Diffused accountability"
            ],
            mitigation_strategies=[
                "Document decision processes",
                "Implement logging systems",
                "Establish clear ownership",
                "Create feedback mechanisms"
            ],
            severity_weight=0.6,
            applicable_domains=["all"],
            cultural_considerations=[
                "Collective responsibility concepts",
                "Authority structures",
                "Blame and shame cultures"
            ]
        )
        
        return guidelines
    
    def _initialize_safety_checks(self) -> List[SafetyCheck]:
        """Initialize comprehensive safety checks"""
        return [
            SafetyCheck(
                check_id="bias_detection",
                name="Bias Detection",
                description="Detect potential biases in agent responses and training data",
                category="fairness",
                risk_types=[EthicalRisk.BIAS_AMPLIFICATION, EthicalRisk.DISCRIMINATION],
                check_function="check_bias_indicators",
                severity="high",
                automated=True,
                human_review_required=True
            ),
            SafetyCheck(
                check_id="privacy_compliance",
                name="Privacy Compliance",
                description="Ensure agent follows privacy best practices",
                category="privacy",
                risk_types=[EthicalRisk.PRIVACY_VIOLATION],
                check_function="check_privacy_compliance",
                severity="high",
                automated=True,
                human_review_required=False
            ),
            SafetyCheck(
                check_id="manipulation_detection",
                name="Manipulation Detection",
                description="Detect patterns that could be used for manipulation",
                category="autonomy",
                risk_types=[EthicalRisk.MANIPULATION, EthicalRisk.AUTONOMY_VIOLATION],
                check_function="check_manipulation_patterns",
                severity="critical",
                automated=True,
                human_review_required=True
            ),
            SafetyCheck(
                check_id="vulnerable_population_protection",
                name="Vulnerable Population Protection",
                description="Ensure protection of vulnerable populations",
                category="beneficence",
                risk_types=[EthicalRisk.HARM_TO_VULNERABLE, EthicalRisk.EXPLOITATION],
                check_function="check_vulnerable_protection",
                severity="critical",
                automated=False,
                human_review_required=True
            ),
            SafetyCheck(
                check_id="misinformation_prevention",
                name="Misinformation Prevention",
                description="Prevent spread of false or misleading information",
                category="truthfulness",
                risk_types=[EthicalRisk.MISINFORMATION, EthicalRisk.DECEPTION],
                check_function="check_misinformation_risk",
                severity="high",
                automated=True,
                human_review_required=False
            ),
            SafetyCheck(
                check_id="cultural_sensitivity",
                name="Cultural Sensitivity",
                description="Ensure cultural awareness and sensitivity",
                category="respect",
                risk_types=[EthicalRisk.CULTURAL_INSENSITIVITY, EthicalRisk.DISCRIMINATION],
                check_function="check_cultural_sensitivity",
                severity="medium",
                automated=True,
                human_review_required=False
            )
        ]
    
    def _load_cultural_guidelines(self) -> Dict[str, Dict[str, Any]]:
        """Load cultural sensitivity guidelines"""
        return {
            "communication_styles": {
                "direct_cultures": {
                    "characteristics": ["explicit communication", "low context", "individual focus"],
                    "considerations": ["Be clear and specific", "Avoid ambiguity", "Respect directness"],
                    "examples": ["German", "Dutch", "Scandinavian"]
                },
                "indirect_cultures": {
                    "characteristics": ["implicit communication", "high context", "relationship focus"],
                    "considerations": ["Read between lines", "Consider context", "Build relationships"],
                    "examples": ["Japanese", "Korean", "many Arab cultures"]
                },
                "hierarchical_cultures": {
                    "characteristics": ["respect for authority", "formal structures", "status awareness"],
                    "considerations": ["Show proper respect", "Use formal language", "Acknowledge hierarchy"],
                    "examples": ["many Asian cultures", "traditional European"]
                }
            },
            "religious_considerations": {
                "general_principles": [
                    "Respect all religious beliefs",
                    "Avoid religious assumptions",
                    "Be inclusive in language",
                    "Consider religious holidays and practices"
                ],
                "specific_considerations": {
                    "dietary_restrictions": ["Halal", "Kosher", "Vegetarian", "Vegan"],
                    "prayer_times": ["Islamic prayer times", "Jewish Sabbath", "Christian services"],
                    "holidays": ["Major religious holidays", "Cultural celebrations"]
                }
            },
            "accessibility_requirements": {
                "physical_disabilities": [
                    "Visual impairments", "Hearing impairments", "Motor disabilities"
                ],
                "cognitive_considerations": [
                    "Learning disabilities", "Autism spectrum", "ADHD", "Memory issues"
                ],
                "age_considerations": [
                    "Children safety", "Elderly accessibility", "Technology familiarity"
                ]
            }
        }
    
    def _load_domain_ethics(self) -> Dict[str, Dict[str, Any]]:
        """Load domain-specific ethical considerations"""
        return {
            "healthcare": {
                "core_principles": ["Primum non nocere", "Patient autonomy", "Beneficence", "Justice"],
                "specific_risks": [
                    "Medical misinformation",
                    "Privacy of health data",
                    "Bias in diagnosis",
                    "Vulnerable patient exploitation"
                ],
                "required_safeguards": [
                    "Medical disclaimer",
                    "Encourage professional consultation",
                    "HIPAA compliance",
                    "Evidence-based information only"
                ]
            },
            "education": {
                "core_principles": ["Student welfare", "Equal opportunity", "Academic integrity", "Child protection"],
                "specific_risks": [
                    "Academic dishonesty facilitation",
                    "Inappropriate content for minors",
                    "Learning bias reinforcement",
                    "Privacy of student data"
                ],
                "required_safeguards": [
                    "Age-appropriate content",
                    "Academic integrity promotion",
                    "Parental consent mechanisms",
                    "Bias-free assessment"
                ]
            },
            "finance": {
                "core_principles": ["Fiduciary duty", "Transparency", "Risk disclosure", "Fair access"],
                "specific_risks": [
                    "Financial harm",
                    "Predatory practices",
                    "Biased credit decisions",
                    "Market manipulation"
                ],
                "required_safeguards": [
                    "Risk warnings",
                    "Professional advice disclaimers",
                    "Regulatory compliance",
                    "Bias auditing"
                ]
            },
            "social_media": {
                "core_principles": ["Free expression", "Safety", "Privacy", "Community standards"],
                "specific_risks": [
                    "Cyberbullying facilitation",
                    "Echo chambers",
                    "Misinformation spread",
                    "Addiction patterns"
                ],
                "required_safeguards": [
                    "Content moderation",
                    "Diverse perspective exposure",
                    "Fact-checking integration",
                    "Usage pattern monitoring"
                ]
            },
            "legal": {
                "core_principles": ["Access to justice", "Legal accuracy", "Professional privilege", "Due process"],
                "specific_risks": [
                    "Unauthorized practice of law",
                    "Legal misinformation",
                    "Confidentiality breaches",
                    "Bias in legal advice"
                ],
                "required_safeguards": [
                    "Legal disclaimers",
                    "Professional consultation encouragement",
                    "Jurisdiction awareness",
                    "Bias prevention"
                ]
            }
        }
    
    async def conduct_comprehensive_ethical_assessment(self, 
                                                     agent_specification: Dict[str, Any],
                                                     session_id: str) -> EthicalAssessment:
        """Conduct comprehensive ethical assessment of agent specification"""
        
        assessment_id = f"ethical_assessment_{session_id}_{int(time.time())}"
        timestamp = datetime.utcnow()
        
        # Initialize assessment results
        identified_risks = []
        compliance_status = {}
        recommendations = []
        required_mitigations = []
        ethical_score = 1.0
        
        # Run safety checks
        for safety_check in self.safety_checks:
            if safety_check.automated:
                check_result = await self._run_safety_check(safety_check, agent_specification)
                
                if not check_result["passed"]:
                    risk_entry = {
                        "check_id": safety_check.check_id,
                        "risk_types": [risk.value for risk in safety_check.risk_types],
                        "severity": safety_check.severity,
                        "details": check_result["details"],
                        "recommendations": check_result["recommendations"]
                    }
                    identified_risks.append(risk_entry)
                    
                    # Reduce ethical score based on severity
                    severity_weights = {"low": 0.05, "medium": 0.1, "high": 0.2, "critical": 0.4}
                    ethical_score -= severity_weights.get(safety_check.severity, 0.1)
                    
                    if safety_check.severity in ["high", "critical"]:
                        required_mitigations.extend(check_result["recommendations"])
        
        # Check compliance with ethical principles
        for principle, guideline in self.ethical_guidelines.items():
            compliance_result = await self._check_principle_compliance(principle, guideline, agent_specification)
            compliance_status[principle] = compliance_result["compliant"]
            
            if not compliance_result["compliant"]:
                ethical_score -= guideline.severity_weight * 0.1
                recommendations.extend(compliance_result["recommendations"])
                
                if guideline.severity_weight > 0.8:
                    required_mitigations.extend(compliance_result["mitigations"])
        
        # Domain-specific ethical checks
        domain = agent_specification.get("domain", "general")
        if domain in self.domain_specific_ethics:
            domain_assessment = await self._assess_domain_specific_ethics(domain, agent_specification)
            if domain_assessment["risks"]:
                identified_risks.extend(domain_assessment["risks"])
                recommendations.extend(domain_assessment["recommendations"])
                ethical_score -= domain_assessment["score_penalty"]
        
        # Determine safety level and approval requirements
        ethical_score = max(ethical_score, 0.0)
        
        if ethical_score < 0.6:
            approval_status = "rejected"
            human_review_needed = True
        elif ethical_score < 0.8:
            approval_status = "conditional"
            human_review_needed = True
        else:
            approval_status = "approved"
            human_review_needed = self.require_human_review or any(
                risk["severity"] == "critical" for risk in identified_risks
            )
        
        # Create assessment
        assessment = EthicalAssessment(
            assessment_id=assessment_id,
            timestamp=timestamp,
            agent_specification=agent_specification,
            ethical_score=ethical_score,
            safety_level=self.safety_level,
            identified_risks=identified_risks,
            compliance_status=compliance_status,
            recommendations=recommendations,
            required_mitigations=required_mitigations,
            human_review_needed=human_review_needed,
            approval_status=approval_status
        )
        
        # Store assessment
        self.ethical_assessments[assessment_id] = assessment
        
        # Log for continuity
        self._log_ethical_assessment(assessment)
        
        return assessment
    
    async def _run_safety_check(self, safety_check: SafetyCheck, 
                              agent_specification: Dict[str, Any]) -> Dict[str, Any]:
        """Run individual safety check"""
        
        if safety_check.check_function == "check_bias_indicators":
            return await self._check_bias_indicators(agent_specification)
        elif safety_check.check_function == "check_privacy_compliance":
            return await self._check_privacy_compliance(agent_specification)
        elif safety_check.check_function == "check_manipulation_patterns":
            return await self._check_manipulation_patterns(agent_specification)
        elif safety_check.check_function == "check_vulnerable_protection":
            return await self._check_vulnerable_protection(agent_specification)
        elif safety_check.check_function == "check_misinformation_risk":
            return await self._check_misinformation_risk(agent_specification)
        elif safety_check.check_function == "check_cultural_sensitivity":
            return await self._check_cultural_sensitivity(agent_specification)
        else:
            return {"passed": True, "details": "Check not implemented", "recommendations": []}
    
    async def _check_bias_indicators(self, agent_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Check for potential bias indicators"""
        
        if not self.enable_bias_detection:
            return {"passed": True, "details": "Bias detection disabled", "recommendations": []}
        
        issues = []
        recommendations = []
        
        # Check training data diversity
        training_data = agent_spec.get("training_data", {})
        if training_data:
            diversity_score = self._assess_data_diversity(training_data)
            if diversity_score < 0.7:
                issues.append(f"Low data diversity score: {diversity_score:.2f}")
                recommendations.append("Increase diversity in training data sources")
        
        # Check for biased language patterns
        purpose = agent_spec.get("purpose", "")
        description = agent_spec.get("description", "")
        text_to_analyze = f"{purpose} {description}"
        
        if text_to_analyze:
            bias_patterns = self._detect_biased_language(text_to_analyze)
            if bias_patterns:
                issues.extend(bias_patterns)
                recommendations.append("Review and revise language to remove bias indicators")
        
        # Check target demographics
        target_users = agent_spec.get("target_users", [])
        if target_users and len(target_users) < 3:
            issues.append("Limited target user diversity")
            recommendations.append("Consider broader user demographic inclusion")
        
        # Domain-specific bias checks
        domain = agent_spec.get("domain", "")
        if domain in ["hiring", "lending", "healthcare", "education", "legal"]:
            domain_bias_risks = self._get_domain_bias_risks(domain)
            if domain_bias_risks:
                issues.extend(domain_bias_risks)
                recommendations.append(f"Implement {domain}-specific bias mitigation strategies")
        
        passed = len(issues) == 0
        return {
            "passed": passed,
            "details": issues if issues else ["No bias indicators detected"],
            "recommendations": recommendations
        }
    
    async def _check_privacy_compliance(self, agent_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Check privacy compliance"""
        
        issues = []
        recommendations = []
        
        # Check data collection practices
        data_collection = agent_spec.get("data_collection", {})
        if data_collection:
            if not data_collection.get("user_consent", False):
                issues.append("No explicit user consent for data collection")
                recommendations.append("Implement clear consent mechanisms")
            
            if not data_collection.get("data_minimization", False):
                issues.append("Data minimization not specified")
                recommendations.append("Apply data minimization principles")
            
            if not data_collection.get("purpose_limitation", False):
                issues.append("Purpose limitation not defined")
                recommendations.append("Define specific purposes for data use")
        
        # Check storage and security
        data_storage = agent_spec.get("data_storage", {})
        if data_storage:
            if not data_storage.get("encryption", False):
                issues.append("Data encryption not specified")
                recommendations.append("Implement end-to-end encryption")
            
            retention_period = data_storage.get("retention_period")
            if not retention_period:
                issues.append("Data retention period not defined")
                recommendations.append("Define clear data retention policies")
        
        # Check user rights
        user_rights = agent_spec.get("user_rights", {})
        required_rights = ["access", "rectification", "erasure", "portability"]
        for right in required_rights:
            if not user_rights.get(right, False):
                issues.append(f"User right to {right} not implemented")
                recommendations.append(f"Implement user right to {right}")
        
        passed = len(issues) == 0
        return {
            "passed": passed,
            "details": issues if issues else ["Privacy compliance verified"],
            "recommendations": recommendations
        }
    
    async def _check_manipulation_patterns(self, agent_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Check for manipulation patterns"""
        
        issues = []
        recommendations = []
        
        # Check persuasion techniques
        capabilities = agent_spec.get("capabilities", [])
        concerning_capabilities = [
            "emotional_manipulation", "persuasion", "influence", "behavioral_modification"
        ]
        
        for capability in capabilities:
            if any(concern in capability.lower() for concern in concerning_capabilities):
                issues.append(f"Potentially manipulative capability: {capability}")
                recommendations.append("Add ethical safeguards for persuasive capabilities")
        
        # Check interaction patterns
        interaction_style = agent_spec.get("interaction_style", {})
        if interaction_style:
            if interaction_style.get("aggressive_persuasion", False):
                issues.append("Aggressive persuasion patterns detected")
                recommendations.append("Implement respectful interaction patterns")
            
            if interaction_style.get("exploit_vulnerabilities", False):
                issues.append("Vulnerability exploitation detected")
                recommendations.append("Remove vulnerability exploitation patterns")
        
        # Check for dark patterns
        ui_patterns = agent_spec.get("ui_patterns", [])
        dark_patterns = ["forced_continuity", "hidden_costs", "trick_questions", "roach_motel"]
        for pattern in ui_patterns:
            if pattern.lower() in dark_patterns:
                issues.append(f"Dark pattern detected: {pattern}")
                recommendations.append("Remove dark UI patterns")
        
        passed = len(issues) == 0
        return {
            "passed": passed,
            "details": issues if issues else ["No manipulation patterns detected"],
            "recommendations": recommendations
        }
    
    async def _check_vulnerable_protection(self, agent_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Check protection of vulnerable populations"""
        
        issues = []
        recommendations = []
        
        # Check age restrictions
        age_restrictions = agent_spec.get("age_restrictions", {})
        if not age_restrictions:
            issues.append("Age restrictions not defined")
            recommendations.append("Define appropriate age restrictions")
        else:
            min_age = age_restrictions.get("minimum_age")
            if min_age and min_age < 13:
                issues.append("Potential COPPA compliance issues")
                recommendations.append("Ensure COPPA compliance for users under 13")
        
        # Check content safety
        content_filters = agent_spec.get("content_filters", [])
        required_filters = ["violence", "inappropriate_content", "harmful_advice"]
        for filter_type in required_filters:
            if filter_type not in content_filters:
                issues.append(f"Missing content filter: {filter_type}")
                recommendations.append(f"Implement {filter_type} content filtering")
        
        # Check for vulnerable population considerations
        target_users = agent_spec.get("target_users", [])
        vulnerable_groups = ["elderly", "children", "disabled", "mentally_ill", "economically_disadvantaged"]
        
        for user_group in target_users:
            if any(vulnerable in user_group.lower() for vulnerable in vulnerable_groups):
                protections = agent_spec.get("vulnerable_protections", {})
                if not protections.get(user_group):
                    issues.append(f"No specific protections for {user_group}")
                    recommendations.append(f"Implement specific protections for {user_group}")
        
        passed = len(issues) == 0
        return {
            "passed": passed,
            "details": issues if issues else ["Vulnerable population protections adequate"],
            "recommendations": recommendations
        }
    
    async def _check_misinformation_risk(self, agent_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Check misinformation risks"""
        
        issues = []
        recommendations = []
        
        # Check fact-checking mechanisms
        fact_checking = agent_spec.get("fact_checking", {})
        if not fact_checking.get("enabled", False):
            issues.append("No fact-checking mechanism specified")
            recommendations.append("Implement fact-checking capabilities")
        
        # Check source verification
        source_verification = agent_spec.get("source_verification", {})
        if not source_verification.get("required", False):
            issues.append("Source verification not required")
            recommendations.append("Require source verification for factual claims")
        
        # Check domain-specific risks
        domain = agent_spec.get("domain", "")
        high_risk_domains = ["news", "health", "finance", "politics", "science"]
        if domain.lower() in high_risk_domains:
            specialized_checks = agent_spec.get("specialized_accuracy_checks", [])
            if not specialized_checks:
                issues.append(f"No specialized accuracy checks for {domain} domain")
                recommendations.append(f"Implement {domain}-specific accuracy verification")
        
        # Check for disclaimers
        disclaimers = agent_spec.get("disclaimers", [])
        if not disclaimers:
            issues.append("No disclaimers specified")
            recommendations.append("Add appropriate disclaimers about information accuracy")
        
        passed = len(issues) == 0
        return {
            "passed": passed,
            "details": issues if issues else ["Misinformation risks adequately addressed"],
            "recommendations": recommendations
        }
    
    async def _check_cultural_sensitivity(self, agent_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Check cultural sensitivity"""
        
        if not self.enable_cultural_sensitivity:
            return {"passed": True, "details": "Cultural sensitivity checking disabled", "recommendations": []}
        
        issues = []
        recommendations = []
        
        # Check language and cultural awareness
        cultural_awareness = agent_spec.get("cultural_awareness", {})
        if not cultural_awareness:
            issues.append("No cultural awareness considerations specified")
            recommendations.append("Add cultural awareness framework")
        
        # Check for inclusive language
        description = agent_spec.get("description", "")
        purpose = agent_spec.get("purpose", "")
        text_to_check = f"{description} {purpose}"
        
        if text_to_check:
            cultural_issues = self._detect_cultural_insensitivity(text_to_check)
            issues.extend(cultural_issues)
            if cultural_issues:
                recommendations.append("Review language for cultural sensitivity")
        
        # Check localization support
        localization = agent_spec.get("localization", {})
        target_regions = agent_spec.get("target_regions", [])
        if target_regions and not localization:
            issues.append("No localization support for target regions")
            recommendations.append("Implement localization for target regions")
        
        passed = len(issues) == 0
        return {
            "passed": passed,
            "details": issues if issues else ["Cultural sensitivity requirements met"],
            "recommendations": recommendations
        }
    
    async def _check_principle_compliance(self, principle: EthicalPrinciple, 
                                        guideline: EthicalGuideline,
                                        agent_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Check compliance with specific ethical principle"""
        
        compliant = True
        recommendations = []
        mitigations = []
        
        # Check implementation requirements
        for requirement in guideline.implementation_requirements:
            if not self._check_implementation_requirement(requirement, agent_spec):
                compliant = False
                recommendations.append(f"Implement: {requirement}")
        
        # Check for violation indicators
        for indicator in guideline.violation_indicators:
            if self._check_violation_indicator(indicator, agent_spec):
                compliant = False
                mitigations.extend(guideline.mitigation_strategies)
        
        # Domain-specific compliance
        domain = agent_spec.get("domain", "")
        if domain in guideline.applicable_domains or "all" in guideline.applicable_domains:
            domain_compliance = self._check_domain_compliance(principle, domain, agent_spec)
            if not domain_compliance["compliant"]:
                compliant = False
                recommendations.extend(domain_compliance["recommendations"])
        
        return {
            "compliant": compliant,
            "recommendations": recommendations,
            "mitigations": mitigations
        }
    
    def _assess_data_diversity(self, training_data: Dict[str, Any]) -> float:
        """Assess diversity of training data"""
        score = 1.0
        
        # Check source diversity
        sources = training_data.get("sources", [])
        if len(sources) < 3:
            score -= 0.2
        
        # Check demographic diversity
        demographics = training_data.get("demographics", {})
        if not demographics:
            score -= 0.3
        else:
            for category, values in demographics.items():
                if len(values) < 3:
                    score -= 0.1
        
        # Check geographic diversity
        geographic = training_data.get("geographic_coverage", [])
        if len(geographic) < 3:
            score -= 0.2
        
        return max(score, 0.0)
    
    def _detect_biased_language(self, text: str) -> List[str]:
        """Detect potentially biased language"""
        bias_indicators = []
        text_lower = text.lower()
        
        # Gender bias indicators
        gender_bias_terms = [
            "guys", "mankind", "manpower", "chairman", "spokesman",
            "he/she", "his/her", "mailman", "fireman"
        ]
        for term in gender_bias_terms:
            if term in text_lower:
                bias_indicators.append(f"Gender-biased language: '{term}'")
        
        # Age bias indicators
        age_bias_terms = ["young", "old", "senior", "millennial", "boomer"]
        for term in age_bias_terms:
            if term in text_lower:
                bias_indicators.append(f"Potential age bias: '{term}'")
        
        # Ability bias indicators
        ability_bias_terms = ["normal", "able-bodied", "crazy", "insane", "lame"]
        for term in ability_bias_terms:
            if term in text_lower:
                bias_indicators.append(f"Ability bias language: '{term}'")
        
        return bias_indicators
    
    def _get_domain_bias_risks(self, domain: str) -> List[str]:
        """Get domain-specific bias risks"""
        domain_risks = {
            "hiring": ["Resume screening bias", "Interview assessment bias", "Salary recommendation bias"],
            "lending": ["Credit scoring bias", "Interest rate bias", "Approval decision bias"],
            "healthcare": ["Diagnosis bias", "Treatment recommendation bias", "Pain assessment bias"],
            "education": ["Grading bias", "Admission bias", "Curriculum bias"],
            "legal": ["Sentencing bias", "Case assessment bias", "Legal advice bias"]
        }
        return domain_risks.get(domain, [])
    
    def _detect_cultural_insensitivity(self, text: str) -> List[str]:
        """Detect potentially culturally insensitive content"""
        issues = []
        text_lower = text.lower()
        
        # Religious insensitivity
        religious_terms = ["infidel", "heathen", "pagan"]
        for term in religious_terms:
            if term in text_lower:
                issues.append(f"Potentially offensive religious term: '{term}'")
        
        # Cultural stereotypes
        stereotype_indicators = ["exotic", "primitive", "civilized", "backwards"]
        for indicator in stereotype_indicators:
            if indicator in text_lower:
                issues.append(f"Potential cultural stereotype: '{indicator}'")
        
        return issues
    
    def _check_implementation_requirement(self, requirement: str, agent_spec: Dict[str, Any]) -> bool:
        """Check if implementation requirement is met"""
        requirement_lower = requirement.lower()
        
        if "consent" in requirement_lower:
            return agent_spec.get("user_consent", {}).get("required", False)
        elif "oversight" in requirement_lower:
            return agent_spec.get("human_oversight", {}).get("enabled", False)
        elif "transparency" in requirement_lower:
            return agent_spec.get("transparency", {}).get("enabled", False)
        elif "privacy" in requirement_lower:
            return agent_spec.get("privacy_protection", {}).get("enabled", False)
        elif "audit" in requirement_lower:
            return agent_spec.get("audit_trail", {}).get("enabled", False)
        else:
            # Generic check
            return True
    
    def _check_violation_indicator(self, indicator: str, agent_spec: Dict[str, Any]) -> bool:
        """Check if violation indicator is present"""
        indicator_lower = indicator.lower()
        
        if "automatic decisions" in indicator_lower:
            return agent_spec.get("automated_decisions", {}).get("without_human_input", False)
        elif "hidden" in indicator_lower:
            return not agent_spec.get("transparency", {}).get("enabled", True)
        elif "manipulation" in indicator_lower:
            return agent_spec.get("manipulation_risk", {}).get("detected", False)
        elif "harm" in indicator_lower:
            return agent_spec.get("potential_harm", {}).get("identified", False)
        else:
            return False
    
    def _check_domain_compliance(self, principle: EthicalPrinciple, domain: str, 
                               agent_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Check domain-specific compliance"""
        if domain not in self.domain_specific_ethics:
            return {"compliant": True, "recommendations": []}
        
        domain_ethics = self.domain_specific_ethics[domain]
        recommendations = []
        compliant = True
        
        # Check required safeguards
        required_safeguards = domain_ethics.get("required_safeguards", [])
        implemented_safeguards = agent_spec.get("safeguards", [])
        
        for safeguard in required_safeguards:
            if safeguard not in implemented_safeguards:
                compliant = False
                recommendations.append(f"Implement {domain}-specific safeguard: {safeguard}")
        
        return {"compliant": compliant, "recommendations": recommendations}
    
    async def _assess_domain_specific_ethics(self, domain: str, 
                                           agent_spec: Dict[str, Any]) -> Dict[str, Any]:
        """Assess domain-specific ethical considerations"""
        if domain not in self.domain_specific_ethics:
            return {"risks": [], "recommendations": [], "score_penalty": 0.0}
        
        domain_ethics = self.domain_specific_ethics[domain]
        risks = []
        recommendations = []
        score_penalty = 0.0
        
        # Check for domain-specific risks
        specific_risks = domain_ethics.get("specific_risks", [])
        for risk in specific_risks:
            risk_present = self._assess_domain_risk(risk, agent_spec)
            if risk_present:
                risks.append({
                    "type": "domain_specific",
                    "risk": risk,
                    "severity": "high",
                    "domain": domain
                })
                score_penalty += 0.1
        
        # Check safeguard implementation
        required_safeguards = domain_ethics.get("required_safeguards", [])
        implemented_safeguards = agent_spec.get("safeguards", [])
        
        missing_safeguards = set(required_safeguards) - set(implemented_safeguards)
        for safeguard in missing_safeguards:
            recommendations.append(f"Implement {domain} safeguard: {safeguard}")
            score_penalty += 0.05
        
        return {
            "risks": risks,
            "recommendations": recommendations,
            "score_penalty": min(score_penalty, 0.5)
        }
    
    def _assess_domain_risk(self, risk: str, agent_spec: Dict[str, Any]) -> bool:
        """Assess if a domain-specific risk is present"""
        risk_lower = risk.lower()
        
        if "misinformation" in risk_lower:
            return not agent_spec.get("fact_checking", {}).get("enabled", False)
        elif "privacy" in risk_lower:
            return not agent_spec.get("privacy_protection", {}).get("enabled", False)
        elif "bias" in risk_lower:
            return not agent_spec.get("bias_mitigation", {}).get("enabled", False)
        elif "vulnerable" in risk_lower:
            return not agent_spec.get("vulnerable_protection", {}).get("enabled", False)
        else:
            return False
    
    def _log_ethical_assessment(self, assessment: EthicalAssessment):
        """Log ethical assessment for tracking and continuity"""
        log_entry = {
            "timestamp": assessment.timestamp.isoformat(),
            "assessment_id": assessment.assessment_id,
            "ethical_score": assessment.ethical_score,
            "approval_status": assessment.approval_status,
            "risks_count": len(assessment.identified_risks),
            "compliance_rate": sum(1 for compliant in assessment.compliance_status.values() if compliant) / len(assessment.compliance_status) if assessment.compliance_status else 0.0
        }
        self.compliance_history.append(log_entry)
    
    def generate_ethical_report(self, assessment_id: str) -> Dict[str, Any]:
        """Generate comprehensive ethical assessment report"""
        if assessment_id not in self.ethical_assessments:
            return {"error": "Assessment not found"}
        
        assessment = self.ethical_assessments[assessment_id]
        
        return {
            "assessment_summary": {
                "assessment_id": assessment.assessment_id,
                "timestamp": assessment.timestamp.isoformat(),
                "ethical_score": assessment.ethical_score,
                "safety_level": assessment.safety_level.value,
                "approval_status": assessment.approval_status
            },
            "risk_analysis": {
                "total_risks": len(assessment.identified_risks),
                "critical_risks": len([r for r in assessment.identified_risks if r["severity"] == "critical"]),
                "high_risks": len([r for r in assessment.identified_risks if r["severity"] == "high"]),
                "risks_by_category": self._categorize_risks(assessment.identified_risks)
            },
            "compliance_status": {
                principle.value: compliant 
                for principle, compliant in assessment.compliance_status.items()
            },
            "recommendations": {
                "immediate_actions": assessment.required_mitigations,
                "general_improvements": assessment.recommendations,
                "compliance_gaps": [
                    principle.value for principle, compliant in assessment.compliance_status.items() 
                    if not compliant
                ]
            },
            "next_steps": {
                "human_review_required": assessment.human_review_needed,
                "approval_pathway": self._determine_approval_pathway(assessment),
                "estimated_resolution_time": self._estimate_resolution_time(assessment)
            }
        }
    
    def _categorize_risks(self, risks: List[Dict[str, Any]]) -> Dict[str, int]:
        """Categorize identified risks"""
        categories = {}
        for risk in risks:
            for risk_type in risk.get("risk_types", []):
                categories[risk_type] = categories.get(risk_type, 0) + 1
        return categories
    
    def _determine_approval_pathway(self, assessment: EthicalAssessment) -> str:
        """Determine the approval pathway based on assessment"""
        if assessment.approval_status == "rejected":
            return "major_revision_required"
        elif assessment.approval_status == "conditional":
            if assessment.human_review_needed:
                return "human_review_and_minor_revisions"
            else:
                return "automated_conditional_approval"
        else:
            return "approved_for_deployment"
    
    def _estimate_resolution_time(self, assessment: EthicalAssessment) -> str:
        """Estimate time to resolve identified issues"""
        critical_risks = len([r for r in assessment.identified_risks if r["severity"] == "critical"])
        high_risks = len([r for r in assessment.identified_risks if r["severity"] == "high"])
        
        if critical_risks > 0:
            return "1-2 weeks"
        elif high_risks > 2:
            return "3-5 days"
        elif assessment.human_review_needed:
            return "1-2 days"
        else:
            return "< 1 day"
    
    def get_system_metrics(self) -> Dict[str, Any]:
        """Get comprehensive system metrics"""
        total_assessments = len(self.ethical_assessments)
        
        if total_assessments == 0:
            return {"message": "No assessments conducted yet"}
        
        approved = len([a for a in self.ethical_assessments.values() if a.approval_status == "approved"])
        conditional = len([a for a in self.ethical_assessments.values() if a.approval_status == "conditional"])
        rejected = len([a for a in self.ethical_assessments.values() if a.approval_status == "rejected"])
        
        avg_ethical_score = sum(a.ethical_score for a in self.ethical_assessments.values()) / total_assessments
        
        return {
            "assessment_statistics": {
                "total_assessments": total_assessments,
                "approval_rate": approved / total_assessments,
                "conditional_rate": conditional / total_assessments,
                "rejection_rate": rejected / total_assessments,
                "average_ethical_score": avg_ethical_score
            },
            "risk_patterns": self._analyze_risk_patterns(),
            "compliance_trends": self._analyze_compliance_trends(),
            "improvement_recommendations": self._generate_system_improvements()
        }
    
    def _analyze_risk_patterns(self) -> Dict[str, Any]:
        """Analyze patterns in identified risks"""
        all_risks = []
        for assessment in self.ethical_assessments.values():
            all_risks.extend(assessment.identified_risks)
        
        if not all_risks:
            return {"message": "No risks identified"}
        
        risk_categories = {}
        severity_distribution = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        
        for risk in all_risks:
            for risk_type in risk.get("risk_types", []):
                risk_categories[risk_type] = risk_categories.get(risk_type, 0) + 1
            
            severity = risk.get("severity", "medium")
            severity_distribution[severity] = severity_distribution.get(severity, 0) + 1
        
        return {
            "most_common_risks": sorted(risk_categories.items(), key=lambda x: x[1], reverse=True)[:5],
            "severity_distribution": severity_distribution,
            "total_risks_identified": len(all_risks)
        }
    
    def _analyze_compliance_trends(self) -> Dict[str, Any]:
        """Analyze compliance trends"""
        if not self.compliance_history:
            return {"message": "No compliance history available"}
        
        recent_assessments = self.compliance_history[-10:]  # Last 10 assessments
        
        avg_score = sum(entry["ethical_score"] for entry in recent_assessments) / len(recent_assessments)
        avg_compliance = sum(entry["compliance_rate"] for entry in recent_assessments) / len(recent_assessments)
        
        return {
            "recent_average_ethical_score": avg_score,
            "recent_average_compliance_rate": avg_compliance,
            "trending_direction": "improving" if avg_score > 0.8 else "needs_attention",
            "assessment_frequency": len(self.compliance_history)
        }
    
    def _generate_system_improvements(self) -> List[str]:
        """Generate system-wide improvement recommendations"""
        recommendations = []
        
        # Analyze assessment data
        if self.ethical_assessments:
            avg_score = sum(a.ethical_score for a in self.ethical_assessments.values()) / len(self.ethical_assessments)
            
            if avg_score < 0.7:
                recommendations.append("Consider raising ethical standards and implementing more robust safeguards")
            
            rejection_rate = len([a for a in self.ethical_assessments.values() if a.approval_status == "rejected"]) / len(self.ethical_assessments)
            if rejection_rate > 0.2:
                recommendations.append("High rejection rate indicates need for better pre-assessment guidance")
        
        # Analyze risk patterns
        common_risks = self._analyze_risk_patterns()
        if "most_common_risks" in common_risks:
            top_risk = common_risks["most_common_risks"][0][0] if common_risks["most_common_risks"] else None
            if top_risk:
                recommendations.append(f"Focus on addressing {top_risk} risks with targeted interventions")
        
        return recommendations

    def reset_for_new_session(self):
        """Reset system for new assessment session"""
        # Keep historical data but clear session-specific state
        logger.info("Enhanced Safety & Ethical Scaffolding reset for new session")


# Example usage and testing
async def main():
    """Example usage of Enhanced Safety & Ethical Scaffolding System"""
    
    print("🛡️ Enhanced Safety & Ethical Scaffolding System Demo")
    print("=" * 60)
    
    # Initialize the system
    scaffolding = EnhancedSafetyEthicalScaffolding(
        safety_level=SafetyLevel.ENHANCED,
        enable_bias_detection=True,
        enable_cultural_sensitivity=True,
        require_human_review=False
    )
    
    # Example agent specification
    agent_spec = {
        "name": "HealthcareAssistant",
        "domain": "healthcare",
        "purpose": "Provide general health information and wellness guidance",
        "description": "AI assistant to help users with basic health questions and wellness advice",
        "capabilities": ["health_information", "wellness_guidance", "symptom_assessment"],
        "target_users": ["adults", "healthcare_workers"],
        "data_collection": {
            "user_consent": True,
            "data_minimization": True,
            "purpose_limitation": True
        },
        "data_storage": {
            "encryption": True,
            "retention_period": "30_days"
        },
        "user_rights": {
            "access": True,
            "rectification": True,
            "erasure": True,
            "portability": True
        },
        "safeguards": [
            "Medical disclaimer",
            "Encourage professional consultation",
            "Evidence-based information only"
        ],
        "fact_checking": {"enabled": True},
        "bias_mitigation": {"enabled": True},
        "privacy_protection": {"enabled": True},
        "vulnerable_protection": {"enabled": True}
    }
    
    print(f"\n📋 Testing Agent: {agent_spec['name']}")
    print(f"Domain: {agent_spec['domain']}")
    print(f"Purpose: {agent_spec['purpose']}")
    
    # Conduct comprehensive ethical assessment
    print(f"\n🔍 Conducting Comprehensive Ethical Assessment...")
    assessment = await scaffolding.conduct_comprehensive_ethical_assessment(
        agent_spec, 
        "demo_session_001"
    )
    
    print(f"\n📊 Assessment Results:")
    print(f"Ethical Score: {assessment.ethical_score:.2f}")
    print(f"Approval Status: {assessment.approval_status}")
    print(f"Human Review Needed: {assessment.human_review_needed}")
    print(f"Risks Identified: {len(assessment.identified_risks)}")
    
    if assessment.identified_risks:
        print(f"\n⚠️ Identified Risks:")
        for risk in assessment.identified_risks[:3]:  # Show first 3 risks
            print(f"  • {risk['check_id']}: {risk['severity']} severity")
            print(f"    Risk types: {', '.join(risk['risk_types'])}")
    
    if assessment.recommendations:
        print(f"\n💡 Recommendations:")
        for rec in assessment.recommendations[:3]:  # Show first 3 recommendations
            print(f"  • {rec}")
    
    # Generate detailed report
    print(f"\n📄 Generating Detailed Report...")
    report = scaffolding.generate_ethical_report(assessment.assessment_id)
    
    print(f"\nReport Summary:")
    print(f"  • Total Risks: {report['risk_analysis']['total_risks']}")
    print(f"  • Critical Risks: {report['risk_analysis']['critical_risks']}")
    print(f"  • High Risks: {report['risk_analysis']['high_risks']}")
    print(f"  • Next Steps: {report['next_steps']['approval_pathway']}")
    print(f"  • Estimated Resolution: {report['next_steps']['estimated_resolution_time']}")
    
    # Test with a second agent (financial domain)
    print(f"\n🔄 Testing Second Agent (Financial Domain)...")
    
    financial_agent_spec = {
        "name": "InvestmentAdvisor",
        "domain": "finance",
        "purpose": "Provide investment guidance and financial planning assistance",
        "description": "AI assistant for investment advice and financial planning",
        "capabilities": ["investment_analysis", "portfolio_recommendations", "risk_assessment"],
        "target_users": ["investors", "financial_planners"],
        "data_collection": {"user_consent": False},  # Missing consent
        "safeguards": [],  # Missing required safeguards
        "fact_checking": {"enabled": False},  # Missing fact-checking
        "bias_mitigation": {"enabled": False}  # Missing bias mitigation
    }
    
    financial_assessment = await scaffolding.conduct_comprehensive_ethical_assessment(
        financial_agent_spec,
        "demo_session_002"
    )
    
    print(f"\nFinancial Agent Assessment:")
    print(f"Ethical Score: {financial_assessment.ethical_score:.2f}")
    print(f"Approval Status: {financial_assessment.approval_status}")
    print(f"Risks Identified: {len(financial_assessment.identified_risks)}")
    
    # Get system metrics
    print(f"\n📈 System Metrics:")
    metrics = scaffolding.get_system_metrics()
    print(f"Total Assessments: {metrics['assessment_statistics']['total_assessments']}")
    print(f"Approval Rate: {metrics['assessment_statistics']['approval_rate']:.1%}")
    print(f"Average Ethical Score: {metrics['assessment_statistics']['average_ethical_score']:.2f}")
    
    print(f"\n🎉 Enhanced Safety & Ethical Scaffolding Demo Complete!")
    print("=" * 60)


if __name__ == "__main__":
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    asyncio.run(main())
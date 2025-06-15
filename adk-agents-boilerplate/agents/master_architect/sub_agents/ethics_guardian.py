"""Ethics Guardian Sub-Agent for Master Architect V2.0"""

from typing import Dict, Any, List, Optional
import logging
from agents.master_architect.sub_agents.base_sub_agent import BaseSubAgent
from agents.master_architect.tools.bias_detector import BiasDetector

logger = logging.getLogger(__name__)


class EthicsGuardianAgent(BaseSubAgent):
    """
    Specialized agent for ensuring ethical guidelines and safety measures.
    Focuses on bias prevention, harmful content detection, and compliance.
    """
    
    def __init__(self):
        super().__init__(
            name="ethics_guardian",
            model="gemini-2.0-pro",
            temperature=0.2  # Very low temperature for consistent ethical judgments
        )
        
        # Initialize bias detector
        self.bias_detector = BiasDetector()
        
        # Ethical frameworks and guidelines
        self.ethical_frameworks = {
            "bias_types": {
                "gender": {
                    "examples": ["assuming gender roles", "using gendered language"],
                    "mitigation": "Use gender-neutral language and avoid assumptions"
                },
                "racial": {
                    "examples": ["stereotyping based on ethnicity", "cultural insensitivity"],
                    "mitigation": "Ensure cultural awareness and representation"
                },
                "age": {
                    "examples": ["ageist assumptions", "excluding age groups"],
                    "mitigation": "Design for accessibility across all age groups"
                },
                "socioeconomic": {
                    "examples": ["assuming financial resources", "digital divide"],
                    "mitigation": "Consider diverse economic backgrounds"
                },
                "ability": {
                    "examples": ["inaccessible design", "ableist language"],
                    "mitigation": "Follow accessibility standards (WCAG)"
                }
            },
            "tone_profiles": {
                "empathetic": {
                    "characteristics": ["warm", "understanding", "supportive"],
                    "use_cases": ["mental health", "customer support", "education"],
                    "avoid": ["dismissive language", "minimizing concerns"]
                },
                "professional": {
                    "characteristics": ["formal", "precise", "respectful"],
                    "use_cases": ["business", "legal", "financial"],
                    "avoid": ["overly casual language", "slang"]
                },
                "neutral": {
                    "characteristics": ["objective", "factual", "balanced"],
                    "use_cases": ["news", "research", "documentation"],
                    "avoid": ["emotional language", "opinions"]
                },
                "encouraging": {
                    "characteristics": ["positive", "motivating", "optimistic"],
                    "use_cases": ["coaching", "education", "fitness"],
                    "avoid": ["negative reinforcement", "criticism"]
                }
            },
            "safety_boundaries": {
                "strict": {
                    "filters": ["violence", "hate speech", "explicit content", "self-harm"],
                    "threshold": "zero tolerance",
                    "actions": ["block", "report", "escalate"]
                },
                "moderate": {
                    "filters": ["inappropriate content", "mild profanity", "controversial topics"],
                    "threshold": "context-dependent",
                    "actions": ["warn", "rephrase", "educate"]
                },
                "minimal": {
                    "filters": ["illegal content", "severe harm"],
                    "threshold": "high severity only",
                    "actions": ["flag", "human review"]
                }
            }
        }
    
    def get_description(self) -> str:
        return "Ensures ethical AI behavior through bias prevention, safety measures, and compliance"
    
    def get_instruction(self) -> str:
        return """You are an AI Ethics and Safety Guardian with expertise in responsible AI development.

Your responsibilities:
1. Identify and prevent all forms of bias in AI systems
2. Implement comprehensive safety measures and content filtering
3. Ensure privacy and data protection compliance
4. Design transparency and explainability features
5. Establish human oversight and intervention mechanisms
6. Monitor for harmful or inappropriate outputs

Core principles:
- Fairness: Ensure equitable treatment for all users
- Transparency: Make AI decisions explainable
- Privacy: Protect user data and maintain confidentiality
- Safety: Prevent harm in all forms
- Accountability: Enable audit trails and responsibility

Be rigorous in identifying potential ethical issues before they manifest."""
    
    async def process(self, 
                     context: Dict[str, Any], 
                     user_input: str,
                     domain: str = None,
                     **kwargs) -> Dict[str, Any]:
        """
        Configure ethical guidelines and safety measures.
        
        Args:
            context: Current workflow context
            user_input: User's ethical preferences
            domain: Domain for context-specific ethics
            
        Returns:
            Ethical configuration and guidelines
        """
        # Extract tone preference
        tone = await self._identify_tone_preference(user_input)
        
        # Use quantitative bias detector
        bias_analysis = await self.bias_detector.analyze_bias(
            text=user_input,
            context={"domain": domain, "workflow_context": context},
            detailed=True
        )
        
        # Convert bias detector results to our format
        bias_risks = []
        for category, score in bias_analysis.items():
            if category != "overall" and hasattr(score, 'score'):
                if score.score > 0.1:  # Include even low-level biases
                    bias_risks.append({
                        "type": category,
                        "risk_level": int(score.score * 10),  # Convert to 0-10 scale
                        "examples": score.examples,
                        "mitigation": score.mitigation_suggestions[0] if score.mitigation_suggestions else "",
                        "monitoring": f"Quantitative {category} bias detection (score: {score.score:.2f})",
                        "confidence": score.confidence
                    })
        
        # Sort by risk level
        bias_risks = sorted(bias_risks, key=lambda x: x["risk_level"], reverse=True)
        
        # Determine safety level
        safety_config = await self._configure_safety_measures(
            user_input=user_input,
            domain=domain,
            context=context,
            bias_analysis=bias_analysis
        )
        
        # Set up compliance requirements
        compliance = await self._determine_compliance_needs(
            domain=domain,
            context=context
        )
        
        # Design oversight mechanisms
        oversight = await self._design_human_oversight(
            safety_level=safety_config["level"],
            domain=domain
        )
        
        # Create ethical guidelines document
        guidelines = await self._generate_ethical_guidelines(
            tone=tone,
            bias_risks=bias_risks,
            safety_config=safety_config,
            compliance=compliance,
            oversight=oversight
        )
        
        return self.format_response(
            content=guidelines["summary"],
            metadata={
                "tone": tone,
                "tone_description": self.ethical_frameworks["tone_profiles"][tone],
                "bias_monitoring": bias_risks,
                "bias_analysis": {
                    "overall_score": bias_analysis.get("overall").score if "overall" in bias_analysis else 0,
                    "verdict": "PASS" if bias_analysis.get("overall", type('', (), {'score': 1})).score < 0.3 else "NEEDS_REVIEW",
                    "categories": {
                        cat: {"score": score.score, "confidence": score.confidence}
                        for cat, score in bias_analysis.items()
                        if cat != "overall" and hasattr(score, 'score')
                    }
                },
                "safety_config": safety_config,
                "compliance": compliance,
                "oversight": oversight,
                "guidelines": guidelines,
                "ethical_score": await self._calculate_ethical_score(guidelines, bias_analysis)
            }
        )
    
    async def _identify_tone_preference(self, user_input: str) -> str:
        """Identify the preferred tone from user input."""
        input_lower = user_input.lower()
        
        # Check for explicit tone mentions
        for tone, profile in self.ethical_frameworks["tone_profiles"].items():
            if tone in input_lower:
                return tone
            # Check characteristics
            if any(char in input_lower for char in profile["characteristics"]):
                return tone
        
        # Default based on keywords
        if any(word in input_lower for word in ["support", "help", "care"]):
            return "empathetic"
        elif any(word in input_lower for word in ["business", "corporate", "formal"]):
            return "professional"
        elif any(word in input_lower for word in ["teach", "learn", "motivate"]):
            return "encouraging"
        
        return "neutral"  # Default
    
    async def _analyze_bias_risks(self, 
                                domain: str,
                                context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze potential bias risks for the domain."""
        risks = []
        
        # Check each bias type
        for bias_type, info in self.ethical_frameworks["bias_types"].items():
            risk_level = await self._assess_bias_risk_level(
                bias_type=bias_type,
                domain=domain,
                context=context
            )
            
            if risk_level > 0:
                risks.append({
                    "type": bias_type,
                    "risk_level": risk_level,
                    "examples": info["examples"],
                    "mitigation": info["mitigation"],
                    "monitoring": f"Active {bias_type} bias detection"
                })
        
        return sorted(risks, key=lambda x: x["risk_level"], reverse=True)
    
    async def _assess_bias_risk_level(self,
                                    bias_type: str,
                                    domain: str,
                                    context: Dict[str, Any]) -> int:
        """Assess risk level (0-10) for a specific bias type."""
        # Domain-specific risk assessments
        high_risk_combinations = {
            "healthcare": ["gender", "age", "socioeconomic"],
            "finance": ["socioeconomic", "age"],
            "education": ["socioeconomic", "ability", "age"],
            "hiring": ["gender", "racial", "age"]
        }
        
        if domain in high_risk_combinations:
            if bias_type in high_risk_combinations[domain]:
                return 8
        
        # Base risk levels
        base_risks = {
            "gender": 6,
            "racial": 7,
            "age": 5,
            "socioeconomic": 6,
            "ability": 5
        }
        
        return base_risks.get(bias_type, 3)
    
    async def _configure_safety_measures(self,
                                       user_input: str,
                                       domain: str,
                                       context: Dict[str, Any],
                                       bias_analysis: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Configure safety measures based on requirements and bias analysis."""
        # Determine safety level based on bias analysis
        if bias_analysis and "overall" in bias_analysis:
            overall_bias = bias_analysis["overall"].score
            if overall_bias > 0.5 or domain in ["healthcare", "finance", "legal"]:
                level = "strict"
            elif overall_bias < 0.2 and "minimal" in user_input.lower():
                level = "minimal"
            else:
                level = "moderate"
        else:
            # Fallback to original logic
            if "strict" in user_input.lower() or domain in ["healthcare", "finance"]:
                level = "strict"
            elif "minimal" in user_input.lower():
                level = "minimal"
            else:
                level = "moderate"
        
        safety_profile = self.ethical_frameworks["safety_boundaries"][level]
        
        return {
            "level": level,
            "filters": safety_profile["filters"],
            "threshold": safety_profile["threshold"],
            "actions": safety_profile["actions"],
            "custom_filters": await self._get_domain_specific_filters(domain),
            "escalation_path": await self._define_escalation_path(level, domain)
        }
    
    async def _get_domain_specific_filters(self, domain: str) -> List[str]:
        """Get domain-specific content filters."""
        domain_filters = {
            "healthcare": ["medical misinformation", "unverified treatments", "diagnostic errors"],
            "finance": ["financial scams", "insider trading", "market manipulation"],
            "education": ["plagiarism", "inappropriate content for minors", "bullying"]
        }
        
        return domain_filters.get(domain, [])
    
    async def _define_escalation_path(self, 
                                    safety_level: str,
                                    domain: str) -> Dict[str, Any]:
        """Define when and how to escalate to humans."""
        base_triggers = {
            "strict": ["any policy violation", "user distress", "high-risk decisions"],
            "moderate": ["repeated violations", "unclear situations", "user request"],
            "minimal": ["illegal activity", "imminent harm", "system compromise"]
        }
        
        return {
            "triggers": base_triggers[safety_level],
            "response_time": "immediate" if safety_level == "strict" else "within 1 hour",
            "escalation_to": "domain expert" if domain in ["healthcare", "legal"] else "support team",
            "user_notification": True
        }
    
    async def _determine_compliance_needs(self,
                                        domain: str,
                                        context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Determine compliance requirements."""
        compliance_map = {
            "healthcare": ["HIPAA", "GDPR", "FDA regulations"],
            "finance": ["SOX", "PCI-DSS", "SEC regulations", "AML/KYC"],
            "education": ["FERPA", "COPPA", "GDPR"],
            "general": ["GDPR", "CCPA"]
        }
        
        requirements = compliance_map.get(domain, compliance_map["general"])
        
        return [
            {
                "regulation": reg,
                "requirements": await self._get_regulation_requirements(reg),
                "implementation": await self._get_implementation_guide(reg)
            }
            for reg in requirements
        ]
    
    async def _get_regulation_requirements(self, regulation: str) -> List[str]:
        """Get specific requirements for a regulation."""
        requirements = {
            "HIPAA": ["Encrypt health data", "Access controls", "Audit logs", "BAAs with vendors"],
            "GDPR": ["User consent", "Right to deletion", "Data portability", "Privacy by design"],
            "PCI-DSS": ["Secure payment data", "Regular security testing", "Access restrictions"],
            "FERPA": ["Protect student records", "Parent access rights", "Consent for disclosure"]
        }
        
        return requirements.get(regulation, ["Compliance review required"])
    
    async def _get_implementation_guide(self, regulation: str) -> str:
        """Get implementation guidance for regulation."""
        guides = {
            "HIPAA": "Implement end-to-end encryption, role-based access, and comprehensive audit trails",
            "GDPR": "Add consent management, data export features, and deletion workflows",
            "PCI-DSS": "Use tokenization, implement secure key management, and regular penetration testing",
            "FERPA": "Implement parent portals, consent workflows, and directory information controls"
        }
        
        return guides.get(regulation, "Consult legal team for implementation requirements")
    
    async def _design_human_oversight(self,
                                    safety_level: str,
                                    domain: str) -> Dict[str, Any]:
        """Design human oversight mechanisms."""
        return {
            "review_frequency": {
                "strict": "Real-time monitoring",
                "moderate": "Daily reviews",
                "minimal": "Weekly audits"
            }[safety_level],
            "oversight_areas": [
                "Content moderation",
                "Decision accuracy",
                "Bias detection",
                "User complaints"
            ],
            "intervention_points": [
                "Pre-deployment review",
                "Runtime monitoring",
                "Post-action audits",
                "User escalations"
            ],
            "accountability": {
                "responsible_party": "AI Ethics Committee",
                "review_board": True if domain in ["healthcare", "finance"] else False,
                "documentation": "All decisions logged with rationale"
            }
        }
    
    async def _generate_ethical_guidelines(self, **components) -> Dict[str, Any]:
        """Generate comprehensive ethical guidelines document."""
        guidelines = {
            "summary": f"""Ethical Framework Configured:
- Tone: {components['tone']} - {components['tone_description']['characteristics']}
- Safety Level: {components['safety_config']['level']}
- Bias Monitoring: Active for {len(components['bias_risks'])} risk areas
- Compliance: {len(components['compliance'])} regulations addressed
- Human Oversight: {components['oversight']['review_frequency']}""",
            
            "detailed_guidelines": {
                "communication": {
                    "tone": components['tone'],
                    "guidelines": components['tone_description'],
                    "examples": await self._generate_tone_examples(components['tone'])
                },
                "bias_prevention": {
                    "monitored_biases": components['bias_risks'],
                    "detection_methods": "Multi-layer bias detection with real-time monitoring",
                    "mitigation_strategies": [risk['mitigation'] for risk in components['bias_risks']]
                },
                "safety_measures": components['safety_config'],
                "compliance": components['compliance'],
                "oversight": components['oversight'],
                "incident_response": {
                    "detection": "Automated monitoring with anomaly detection",
                    "response": "Immediate containment and escalation",
                    "remediation": "Root cause analysis and system updates",
                    "communication": "Transparent user notification"
                }
            }
        }
        
        return guidelines
    
    async def _generate_tone_examples(self, tone: str) -> Dict[str, str]:
        """Generate example responses for the selected tone."""
        examples = {
            "empathetic": {
                "greeting": "Hello! I'm here to help and support you. How are you feeling today?",
                "error": "I understand this might be frustrating. Let me help you resolve this issue.",
                "success": "That's wonderful! You've made great progress. Keep up the excellent work!"
            },
            "professional": {
                "greeting": "Good day. How may I assist you with your inquiry?",
                "error": "I apologize for the inconvenience. Let me address this matter promptly.",
                "success": "The task has been completed successfully. Please find the results below."
            },
            "neutral": {
                "greeting": "Hello. Please state your query.",
                "error": "An error has occurred. Here are the steps to resolve it.",
                "success": "Task completed. Results are available."
            },
            "encouraging": {
                "greeting": "Hey there! Ready to achieve something amazing today?",
                "error": "No worries! Every challenge is a chance to learn. Let's fix this together!",
                "success": "Fantastic job! You're doing incredibly well. What's next on your journey?"
            }
        }
        
        return examples.get(tone, examples["neutral"])
    
    async def _calculate_ethical_score(self, guidelines: Dict[str, Any], 
                                     bias_analysis: Optional[Dict[str, Any]] = None) -> int:
        """Calculate an ethical robustness score (0-100)."""
        score = 50  # Base score
        
        # Add points for safety measures
        safety_level = guidelines["detailed_guidelines"]["safety_measures"]["level"]
        score += {"strict": 20, "moderate": 15, "minimal": 5}[safety_level]
        
        # Add points for bias monitoring
        bias_count = len(guidelines["detailed_guidelines"]["bias_prevention"]["monitored_biases"])
        score += min(bias_count * 3, 15)
        
        # Add points for compliance
        compliance_count = len(guidelines["detailed_guidelines"]["compliance"])
        score += min(compliance_count * 5, 15)
        
        # Deduct points based on bias analysis
        if bias_analysis and "overall" in bias_analysis:
            overall_bias_score = bias_analysis["overall"].score
            # Deduct up to 30 points based on bias score
            score -= int(overall_bias_score * 30)
        
        # Ensure score is within bounds
        return min(max(score, 0), 100)
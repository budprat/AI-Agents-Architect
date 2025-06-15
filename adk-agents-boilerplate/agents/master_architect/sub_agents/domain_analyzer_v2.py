"""Enhanced Domain Analyzer with User Control"""

from typing import Dict, Any, List, Optional
import logging
from agents.master_architect.sub_agents.base_sub_agent import BaseSubAgent

logger = logging.getLogger(__name__)


class DomainAnalyzerV2Agent(BaseSubAgent):
    """
    Enhanced domain analyzer that provides auto-fill suggestions
    with full user control and editing capabilities.
    """
    
    def __init__(self):
        super().__init__(
            name="domain_analyzer_v2",
            model="gemini-2.0-flash",
            temperature=0.7
        )
        
        # Enhanced domain knowledge with more details
        self.domain_knowledge = {
            "healthcare": {
                "regulations": ["HIPAA", "HITECH", "FDA 21 CFR Part 11", "GDPR (for EU patients)"],
                "standards": ["HL7 FHIR", "DICOM", "ICD-10", "CPT", "SNOMED CT"],
                "data_types": ["PHI", "Medical Records", "Lab Results", "Imaging Data", "Prescriptions"],
                "common_integrations": ["EHR Systems", "Lab Systems", "Pharmacy Systems", "Insurance APIs"],
                "security_requirements": [
                    "End-to-end encryption for PHI",
                    "Audit logging for all access",
                    "Role-based access control",
                    "Data retention policies"
                ],
                "edge_cases": [
                    "Emergency access override procedures",
                    "Offline functionality for critical features",
                    "Cross-institution data sharing",
                    "Consent management complexities",
                    "Insurance claim rejections",
                    "Drug interaction warnings"
                ],
                "success_metrics": {
                    "clinical_accuracy": "99.9% for critical decisions",
                    "response_time": "<100ms for urgent queries",
                    "uptime": "99.99% availability",
                    "compliance_score": "100% HIPAA compliance",
                    "user_satisfaction": "90% provider satisfaction"
                }
            },
            "finance": {
                "regulations": ["SOX", "PCI-DSS", "GDPR", "MiFID II", "Basel III", "Dodd-Frank"],
                "standards": ["ISO 20022", "FIX Protocol", "SWIFT", "ACH", "XBRL"],
                "data_types": ["PII", "Financial Transactions", "Account Data", "Credit Scores", "Trading Data"],
                "common_integrations": ["Banking APIs", "Payment Gateways", "Market Data Feeds", "KYC Services"],
                "security_requirements": [
                    "Multi-factor authentication",
                    "Transaction signing",
                    "Fraud detection systems",
                    "Real-time monitoring"
                ],
                "edge_cases": [
                    "Market volatility spikes",
                    "Transaction rollbacks",
                    "Currency conversion errors",
                    "Regulatory reporting deadlines",
                    "Account freezes",
                    "Disputed transactions"
                ],
                "success_metrics": {
                    "transaction_accuracy": "99.999% accuracy",
                    "processing_speed": "<50ms latency",
                    "fraud_detection": "<0.1% false positive rate",
                    "regulatory_compliance": "100% on-time reporting",
                    "system_availability": "99.95% uptime"
                }
            },
            "education": {
                "regulations": ["FERPA", "COPPA", "GDPR", "ADA", "Title IX"],
                "standards": ["LTI", "SCORM", "xAPI", "QTI", "Common Core"],
                "data_types": ["Student Records", "Grades", "Attendance", "Learning Analytics", "Assessment Data"],
                "common_integrations": ["LMS", "SIS", "Assessment Tools", "Video Conferencing", "Library Systems"],
                "security_requirements": [
                    "Age-appropriate access controls",
                    "Parent/guardian consent",
                    "Data minimization",
                    "Right to deletion"
                ],
                "edge_cases": [
                    "Concurrent test submissions",
                    "Plagiarism detection",
                    "Accessibility accommodations",
                    "Grade disputes",
                    "Network outages during exams",
                    "Multi-language support"
                ],
                "success_metrics": {
                    "learning_outcomes": "15% improvement in scores",
                    "engagement_rate": "80% daily active users",
                    "accessibility": "WCAG 2.1 AA compliance",
                    "system_reliability": "99.9% during school hours",
                    "teacher_efficiency": "30% time saved on admin"
                }
            },
            "ecommerce": {
                "regulations": ["PCI-DSS", "GDPR", "CCPA", "Consumer Protection Laws"],
                "standards": ["OAuth 2.0", "REST APIs", "GraphQL", "Webhooks"],
                "data_types": ["Customer Data", "Order History", "Payment Info", "Inventory", "Reviews"],
                "common_integrations": ["Payment Processors", "Shipping APIs", "Inventory Systems", "CRM", "Analytics"],
                "security_requirements": [
                    "Secure payment processing",
                    "SSL/TLS encryption",
                    "PCI compliance",
                    "Secure API endpoints"
                ],
                "edge_cases": [
                    "High-traffic sales events",
                    "Inventory synchronization",
                    "Failed payment recovery",
                    "International shipping",
                    "Return processing",
                    "Dynamic pricing conflicts"
                ],
                "success_metrics": {
                    "conversion_rate": "3-5% baseline",
                    "cart_abandonment": "<70%",
                    "page_load_time": "<2 seconds",
                    "order_accuracy": "99.5%",
                    "customer_satisfaction": "4.5+ star rating"
                }
            }
        }
    
    def get_description(self) -> str:
        return "Enhanced domain analyzer with user-controlled auto-fill suggestions"
    
    def get_instruction(self) -> str:
        return """You are an expert domain analyst who provides comprehensive, accurate suggestions
        while always giving users full control over the final decisions.
        
        Your approach:
        1. Analyze the user's requirements thoroughly
        2. Provide detailed, domain-specific suggestions
        3. Explain your reasoning for each suggestion
        4. Always present suggestions as editable proposals
        5. Respect user preferences for manual vs automated configuration"""
    
    async def process(self, 
                     context: Dict[str, Any], 
                     user_input: str,
                     domain: str = None,
                     auto_fill_mode: str = "auto_with_review",
                     **kwargs) -> Dict[str, Any]:
        """
        Process domain analysis with user control.
        
        Args:
            context: Current workflow context
            user_input: User's requirements
            domain: Specified domain (optional)
            auto_fill_mode: "auto_with_review", "manual", or "hybrid"
        """
        
        # Identify domain if not specified
        if not domain:
            domain = await self._identify_domain(user_input)
        
        # Get domain knowledge
        domain_info = self.domain_knowledge.get(domain.lower(), self._get_generic_domain())
        
        if auto_fill_mode == "manual":
            # Provide template for manual filling
            return self.format_response(
                content="Manual mode selected. Please provide domain information.",
                metadata={
                    "mode": "manual",
                    "template": self._get_manual_template(domain),
                    "suggestions_available": True
                }
            )
        
        # Auto-fill mode: Generate comprehensive suggestions
        analysis_result = await self._generate_comprehensive_analysis(
            user_input=user_input,
            domain=domain,
            domain_info=domain_info,
            mode=auto_fill_mode
        )
        
        # Add explanation for each suggestion
        analysis_result["explanations"] = await self._generate_explanations(
            analysis_result,
            user_input,
            domain
        )
        
        # Add alternative options
        analysis_result["alternatives"] = await self._generate_alternatives(
            domain,
            domain_info
        )
        
        return self.format_response(
            content=f"Domain analysis complete for {domain} with {auto_fill_mode} mode",
            metadata={
                "mode": auto_fill_mode,
                "domain": domain,
                "analysis": analysis_result,
                "can_edit": True,
                "confidence_scores": await self._calculate_confidence_scores(analysis_result, user_input)
            }
        )
    
    async def _generate_comprehensive_analysis(self,
                                             user_input: str,
                                             domain: str,
                                             domain_info: Dict[str, Any],
                                             mode: str) -> Dict[str, Any]:
        """Generate comprehensive domain analysis"""
        
        # Extract specific requirements from user input
        user_requirements = await self._extract_user_requirements(user_input)
        
        # Build analysis combining domain knowledge and user requirements
        analysis = {
            "regulations": self._merge_suggestions(
                domain_info.get("regulations", []),
                user_requirements.get("regulations", []),
                mode
            ),
            "standards": self._merge_suggestions(
                domain_info.get("standards", []),
                user_requirements.get("standards", []),
                mode
            ),
            "data_types": self._merge_suggestions(
                domain_info.get("data_types", []),
                user_requirements.get("data_types", []),
                mode
            ),
            "integrations": self._merge_suggestions(
                domain_info.get("common_integrations", []),
                user_requirements.get("integrations", []),
                mode
            ),
            "security": self._merge_suggestions(
                domain_info.get("security_requirements", []),
                user_requirements.get("security", []),
                mode
            ),
            "edge_cases": self._prioritize_edge_cases(
                domain_info.get("edge_cases", []),
                user_requirements,
                user_input
            ),
            "success_metrics": self._customize_success_metrics(
                domain_info.get("success_metrics", {}),
                user_requirements,
                user_input
            )
        }
        
        return analysis
    
    async def _extract_user_requirements(self, user_input: str) -> Dict[str, Any]:
        """Extract specific requirements mentioned by user"""
        requirements = {
            "regulations": [],
            "standards": [],
            "data_types": [],
            "integrations": [],
            "security": [],
            "priorities": []
        }
        
        # Simple keyword extraction (in production, use NLP)
        input_lower = user_input.lower()
        
        # Check for mentioned regulations
        all_regulations = ["hipaa", "gdpr", "sox", "pci", "ferpa", "coppa"]
        for reg in all_regulations:
            if reg in input_lower:
                requirements["regulations"].append(reg.upper())
        
        # Check for priorities
        if "real-time" in input_lower or "fast" in input_lower:
            requirements["priorities"].append("performance")
        if "secure" in input_lower or "security" in input_lower:
            requirements["priorities"].append("security")
        if "compliant" in input_lower or "compliance" in input_lower:
            requirements["priorities"].append("compliance")
        
        return requirements
    
    def _merge_suggestions(self, 
                          domain_defaults: List[str],
                          user_specified: List[str],
                          mode: str) -> List[Dict[str, Any]]:
        """Merge domain defaults with user specifications"""
        
        if mode == "hybrid":
            # In hybrid mode, mark which are auto-suggested vs user-specified
            suggestions = []
            
            # Add user-specified items first (higher priority)
            for item in user_specified:
                suggestions.append({
                    "value": item,
                    "source": "user",
                    "confidence": 1.0,
                    "required": True
                })
            
            # Add domain defaults not already specified
            for item in domain_defaults:
                if item not in user_specified:
                    suggestions.append({
                        "value": item,
                        "source": "auto",
                        "confidence": 0.8,
                        "required": False
                    })
            
            return suggestions
        else:
            # Auto mode: return all suggestions
            return [
                {
                    "value": item,
                    "source": "auto",
                    "confidence": 0.9,
                    "required": item in user_specified
                }
                for item in domain_defaults
            ]
    
    def _prioritize_edge_cases(self,
                              domain_edge_cases: List[str],
                              user_requirements: Dict[str, Any],
                              user_input: str) -> List[Dict[str, Any]]:
        """Prioritize edge cases based on user requirements"""
        
        prioritized = []
        for edge_case in domain_edge_cases:
            priority = "medium"
            
            # Increase priority based on user input
            if any(keyword in edge_case.lower() for keyword in user_requirements.get("priorities", [])):
                priority = "high"
            elif any(keyword in user_input.lower() for keyword in edge_case.lower().split()):
                priority = "high"
            
            prioritized.append({
                "scenario": edge_case,
                "priority": priority,
                "source": "auto",
                "customizable": True
            })
        
        return sorted(prioritized, key=lambda x: x["priority"], reverse=True)
    
    def _customize_success_metrics(self,
                                  domain_metrics: Dict[str, str],
                                  user_requirements: Dict[str, Any],
                                  user_input: str) -> Dict[str, Any]:
        """Customize success metrics based on user priorities"""
        
        customized = {}
        for metric, default_value in domain_metrics.items():
            customized[metric] = {
                "suggested_value": default_value,
                "source": "auto",
                "customizable": True,
                "importance": "high" if metric in str(user_requirements.get("priorities", [])) else "medium"
            }
        
        return customized
    
    async def _generate_explanations(self,
                                   analysis: Dict[str, Any],
                                   user_input: str,
                                   domain: str) -> Dict[str, str]:
        """Generate explanations for each suggestion"""
        
        explanations = {
            "regulations": f"These regulations are standard for {domain} applications to ensure legal compliance and user protection.",
            "standards": f"Industry standards that ensure interoperability and best practices in {domain}.",
            "data_types": "Common data types handled in this domain that require special consideration.",
            "integrations": "Typical third-party services and systems that enhance functionality.",
            "security": "Essential security measures to protect sensitive data and maintain trust.",
            "edge_cases": "Critical scenarios that could cause system failure if not properly handled.",
            "success_metrics": "Key performance indicators to measure the effectiveness of your agent."
        }
        
        return explanations
    
    async def _generate_alternatives(self,
                                   domain: str,
                                   domain_info: Dict[str, Any]) -> Dict[str, List[str]]:
        """Generate alternative options for each category"""
        
        alternatives = {
            "regulations": ["Self-regulation", "Industry guidelines only", "Minimal compliance"],
            "standards": ["Custom protocols", "Open standards only", "Proprietary standards"],
            "security": ["Basic security", "Enhanced security", "Military-grade security"],
            "metrics": ["User-defined metrics", "Industry benchmarks", "Custom KPIs"]
        }
        
        return alternatives
    
    async def _calculate_confidence_scores(self,
                                         analysis: Dict[str, Any],
                                         user_input: str) -> Dict[str, float]:
        """Calculate confidence scores for each suggestion category"""
        
        # Simple confidence calculation based on user input alignment
        scores = {}
        for category, items in analysis.items():
            if isinstance(items, list):
                # Check how many items might be mentioned in user input
                mentioned = sum(1 for item in items 
                              if isinstance(item, dict) and 
                              any(word in user_input.lower() 
                                  for word in str(item.get("value", "")).lower().split()))
                scores[category] = min(0.7 + (mentioned * 0.1), 1.0)
            else:
                scores[category] = 0.8  # Default confidence
        
        return scores
    
    def _get_manual_template(self, domain: str) -> Dict[str, Any]:
        """Get template for manual mode"""
        return {
            "regulations": {
                "description": "List all regulations your agent must comply with",
                "examples": self.domain_knowledge.get(domain, {}).get("regulations", [])[:3],
                "format": "List of regulation names"
            },
            "standards": {
                "description": "Industry standards to follow",
                "examples": self.domain_knowledge.get(domain, {}).get("standards", [])[:3],
                "format": "List of standard names"
            },
            "data_types": {
                "description": "Types of data your agent will handle",
                "examples": ["User data", "Transaction data", "Analytics data"],
                "format": "List of data categories"
            },
            "edge_cases": {
                "description": "Failure scenarios to handle",
                "examples": ["Network failure", "Invalid input", "System overload"],
                "format": "List of scenarios"
            },
            "success_metrics": {
                "description": "How to measure agent success",
                "examples": ["Response time", "Accuracy", "User satisfaction"],
                "format": "Metric name: target value"
            }
        }
    
    def _get_generic_domain(self) -> Dict[str, Any]:
        """Get generic domain info for unknown domains"""
        return {
            "regulations": ["GDPR", "Industry-specific regulations"],
            "standards": ["REST APIs", "Industry standards"],
            "data_types": ["User data", "Application data"],
            "common_integrations": ["Databases", "External APIs"],
            "security_requirements": ["Authentication", "Encryption", "Access control"],
            "edge_cases": ["Network failures", "Invalid inputs", "High load"],
            "success_metrics": {
                "reliability": "99.9% uptime",
                "performance": "Sub-second response",
                "user_satisfaction": "4+ star rating"
            }
        }
    
    async def _identify_domain(self, user_input: str) -> str:
        """Enhanced domain identification"""
        
        # Comprehensive keyword mapping
        domain_keywords = {
            "healthcare": ["medical", "patient", "clinical", "hospital", "health", "doctor", 
                          "diagnosis", "treatment", "prescription", "ehr", "pharmacy"],
            "finance": ["trading", "banking", "investment", "financial", "payment", "transaction",
                       "portfolio", "risk", "compliance", "kyc", "aml", "fintech"],
            "education": ["learning", "student", "course", "teaching", "educational", "school",
                         "university", "assessment", "curriculum", "lms", "edtech"],
            "ecommerce": ["shopping", "product", "cart", "order", "inventory", "retail",
                         "marketplace", "seller", "buyer", "checkout", "shipping"],
            "legal": ["law", "legal", "contract", "compliance", "regulation", "dispute",
                     "litigation", "attorney", "court", "document"],
            "customer_service": ["support", "ticket", "customer", "help", "service", "issue",
                               "resolution", "satisfaction", "inquiry", "complaint"]
        }
        
        input_lower = user_input.lower()
        domain_scores = {}
        
        # Calculate relevance scores
        for domain, keywords in domain_keywords.items():
            score = sum(2 if keyword in input_lower else 0 for keyword in keywords)
            if score > 0:
                domain_scores[domain] = score
        
        # Return domain with highest score
        if domain_scores:
            return max(domain_scores, key=domain_scores.get)
        
        return "general"
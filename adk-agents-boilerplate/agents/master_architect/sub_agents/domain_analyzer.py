"""Domain Analyzer Sub-Agent for Master Architect V2.0"""

from typing import Dict, Any, List
import logging
from agents.master_architect.sub_agents.base_sub_agent import BaseSubAgent

logger = logging.getLogger(__name__)


class DomainAnalyzerAgent(BaseSubAgent):
    """
    Specialized agent for analyzing domain requirements and extracting key constraints.
    Focuses on understanding the problem space, identifying standards, and edge cases.
    """
    
    def __init__(self):
        super().__init__(
            name="domain_analyzer",
            model="gemini-2.0-pro",
            temperature=0.3  # Lower temperature for more focused analysis
        )
        
        # Domain knowledge base
        self.domain_knowledge = {
            "healthcare": {
                "standards": ["HIPAA", "HL7", "FHIR", "DICOM"],
                "regulations": ["FDA", "CMS", "GDPR (for EU)"],
                "common_challenges": [
                    "Patient data privacy",
                    "Interoperability between systems",
                    "Real-time data processing",
                    "Clinical decision support accuracy"
                ],
                "data_types": ["EHR", "Medical imaging", "Lab results", "Prescriptions"]
            },
            "finance": {
                "standards": ["ISO 20022", "FIX Protocol", "SWIFT"],
                "regulations": ["SEC", "FINRA", "MiFID II", "Basel III"],
                "common_challenges": [
                    "Real-time fraud detection",
                    "Regulatory compliance",
                    "Market volatility",
                    "Transaction processing speed"
                ],
                "data_types": ["Transactions", "Market data", "Risk metrics", "Customer data"]
            },
            "education": {
                "standards": ["SCORM", "xAPI", "LTI", "QTI"],
                "regulations": ["FERPA", "COPPA", "GDPR"],
                "common_challenges": [
                    "Personalized learning paths",
                    "Student engagement",
                    "Assessment integrity",
                    "Accessibility compliance"
                ],
                "data_types": ["Student records", "Course content", "Assessments", "Analytics"]
            }
        }
    
    def get_description(self) -> str:
        return "Analyzes domain requirements, identifies standards, regulations, and edge cases"
    
    def get_instruction(self) -> str:
        return """You are a Domain Analysis Expert specializing in understanding complex requirements.

Your responsibilities:
1. Extract comprehensive domain requirements from user descriptions
2. Identify relevant industry standards and regulations
3. Determine data types and knowledge base requirements
4. Map out edge cases and failure scenarios
5. Define clear success criteria and metrics
6. Identify integration requirements with existing systems

Ask probing questions to uncover:
- Hidden requirements not explicitly stated
- Compliance and regulatory needs
- Performance and scalability requirements
- Security and privacy concerns
- User experience expectations

Be thorough and systematic in your analysis."""
    
    async def process(self, 
                     context: Dict[str, Any], 
                     user_input: str,
                     domain: str = None,
                     **kwargs) -> Dict[str, Any]:
        """
        Analyze domain requirements from user input.
        
        Args:
            context: Current workflow context
            user_input: User's description of requirements
            domain: Optional domain hint
            
        Returns:
            Analyzed domain requirements
        """
        # Extract domain if not provided
        if not domain:
            domain = await self._identify_domain(user_input)
        
        # Get domain-specific knowledge
        domain_info = self.domain_knowledge.get(domain.lower(), {})
        
        # Analyze requirements
        analysis = await self._analyze_requirements(
            user_input=user_input,
            domain=domain,
            domain_info=domain_info
        )
        
        # Extract edge cases
        edge_cases = await self._identify_edge_cases(
            user_input=user_input,
            domain=domain,
            analysis=analysis
        )
        
        # Define success metrics
        success_metrics = await self._define_success_metrics(
            domain=domain,
            analysis=analysis
        )
        
        return self.format_response(
            content=f"Domain analysis complete for {domain}",
            metadata={
                "domain": domain,
                "requirements": analysis,
                "edge_cases": edge_cases,
                "success_metrics": success_metrics,
                "standards": domain_info.get("standards", []),
                "regulations": domain_info.get("regulations", []),
                "data_types": domain_info.get("data_types", [])
            }
        )
    
    async def _identify_domain(self, user_input: str) -> str:
        """Identify the domain from user input."""
        # Simple keyword matching for now
        # In production, this would use NLP/classification
        domains = {
            "healthcare": ["medical", "patient", "clinical", "hospital", "health"],
            "finance": ["trading", "banking", "investment", "financial", "payment"],
            "education": ["learning", "student", "course", "teaching", "educational"],
            "ecommerce": ["shopping", "product", "cart", "order", "inventory"],
            "customer_service": ["support", "ticket", "customer", "help", "service"]
        }
        
        input_lower = user_input.lower()
        for domain, keywords in domains.items():
            if any(keyword in input_lower for keyword in keywords):
                return domain
        
        return "general"
    
    async def _analyze_requirements(self, 
                                  user_input: str,
                                  domain: str,
                                  domain_info: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze and structure requirements."""
        # Generate analysis prompt
        prompt = await self.generate_prompt(
            """Analyze these requirements for a {domain} system:

User Input: {user_input}

Known Standards: {standards}
Regulations: {regulations}

Extract and structure:
1. Functional requirements
2. Non-functional requirements
3. Data requirements
4. Integration needs
5. Compliance requirements
6. Performance expectations""",
            domain=domain,
            user_input=user_input,
            standards=", ".join(domain_info.get("standards", [])),
            regulations=", ".join(domain_info.get("regulations", []))
        )
        
        # In production, this would call the LLM
        # For now, return structured requirements
        return {
            "functional": [
                "Core functionality based on user input",
                "User interaction requirements",
                "Business logic requirements"
            ],
            "non_functional": [
                "Performance: Response time < 100ms",
                "Availability: 99.9% uptime",
                "Security: End-to-end encryption"
            ],
            "data": domain_info.get("data_types", []),
            "integration": [
                "API requirements",
                "Database connections",
                "Third-party services"
            ],
            "compliance": domain_info.get("regulations", []),
            "performance": {
                "response_time": "< 100ms",
                "throughput": "1000 requests/second",
                "concurrent_users": "10,000"
            }
        }
    
    async def _identify_edge_cases(self,
                                 user_input: str,
                                 domain: str,
                                 analysis: Dict[str, Any]) -> List[str]:
        """Identify potential edge cases and failure scenarios."""
        # Domain-specific edge cases
        edge_case_templates = {
            "healthcare": [
                "Patient data unavailable during emergency",
                "Conflicting medication interactions",
                "System downtime during critical procedures",
                "Invalid or corrupted medical records"
            ],
            "finance": [
                "Market crash scenarios",
                "Duplicate transaction processing",
                "Currency conversion errors",
                "Regulatory reporting failures"
            ],
            "education": [
                "Student authentication failures",
                "Concurrent exam submissions",
                "Content delivery interruptions",
                "Grade calculation errors"
            ]
        }
        
        base_edge_cases = [
            "Network connectivity loss",
            "Database connection failures",
            "Authentication/authorization errors",
            "Data validation failures",
            "Concurrent access conflicts"
        ]
        
        domain_cases = edge_case_templates.get(domain.lower(), [])
        return base_edge_cases + domain_cases
    
    async def _define_success_metrics(self,
                                    domain: str,
                                    analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Define measurable success criteria."""
        return {
            "technical_metrics": {
                "uptime": "99.9%",
                "response_time": analysis["performance"]["response_time"],
                "error_rate": "< 0.1%",
                "throughput": analysis["performance"]["throughput"]
            },
            "business_metrics": {
                "user_satisfaction": "> 4.5/5",
                "task_completion_rate": "> 95%",
                "time_to_value": "< 5 minutes",
                "adoption_rate": "> 80%"
            },
            "compliance_metrics": {
                "audit_pass_rate": "100%",
                "security_incidents": "0",
                "data_breach_prevention": "100%"
            }
        }
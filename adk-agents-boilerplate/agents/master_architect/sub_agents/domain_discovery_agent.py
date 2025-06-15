"""Domain Discovery Agent - First Principles Domain Analysis"""

from typing import Dict, Any, List, Optional, Set
import logging
from agents.master_architect.sub_agents.base_sub_agent import BaseSubAgent
from agents.master_architect.analyzers.first_principles_analyzer import UseCaseAnalysis

logger = logging.getLogger(__name__)


class DomainDiscoveryAgent(BaseSubAgent):
    """
    Discovers domain-specific requirements from first principles
    rather than using pre-configured templates.
    """
    
    def __init__(self):
        super().__init__(
            name="domain_discovery",
            model="gemini-2.0-flash",
            temperature=0.3  # Lower temperature for analytical tasks
        )
        
        # Discovery frameworks (not templates!)
        self.discovery_methods = {
            "regulations": self._discover_regulations_from_use_case,
            "standards": self._discover_standards_from_operations,
            "edge_cases": self._derive_edge_cases_from_problem,
            "data_sensitivity": self._analyze_data_sensitivity,
            "compliance": self._determine_compliance_needs,
            "operational_requirements": self._extract_operational_requirements
        }
    
    def get_description(self) -> str:
        return "Discovers domain requirements from first principles based on use case analysis"
    
    def get_instruction(self) -> str:
        return """You are a domain requirements discovery specialist who builds understanding from first principles.
        
Your approach:
1. Analyze the fundamental problem and its context
2. Derive requirements from the problem's nature, NOT from templates
3. Discover regulations by understanding what data is handled and why
4. Identify standards by analyzing required operations
5. Derive edge cases from the problem decomposition
6. Build a complete domain model from ground truth

Never assume - always derive from the specific use case."""
    
    async def process(self, 
                     context: Dict[str, Any], 
                     user_input: str,
                     use_case_analysis: UseCaseAnalysis,
                     **kwargs) -> Dict[str, Any]:
        """
        Discover domain requirements from first principles.
        
        Args:
            context: Current workflow context
            user_input: User's input
            use_case_analysis: First-principles analysis of the use case
        """
        logger.info("Starting domain discovery from first principles")
        
        # Build domain understanding from use case
        domain_model = await self._build_domain_model(use_case_analysis)
        
        # Discover all aspects
        discoveries = {}
        for aspect, method in self.discovery_methods.items():
            discoveries[aspect] = await method(use_case_analysis, domain_model)
        
        # Synthesize into coherent domain requirements
        domain_requirements = await self._synthesize_requirements(discoveries, use_case_analysis)
        
        # Generate explanation of discoveries
        explanation = await self._explain_discoveries(discoveries, use_case_analysis)
        
        return self.format_response(
            content=f"Domain requirements discovered from first principles",
            metadata={
                "domain_model": domain_model,
                "discoveries": discoveries,
                "requirements": domain_requirements,
                "explanation": explanation,
                "derived_from": "first_principles_analysis",
                "confidence": self._calculate_discovery_confidence(discoveries)
            }
        )
    
    async def _build_domain_model(self, analysis: UseCaseAnalysis) -> Dict[str, Any]:
        """Build domain model from use case analysis"""
        
        # Identify domain from problem characteristics
        domain_indicators = await self._analyze_domain_indicators(analysis)
        
        # Build model from ground up
        domain_model = {
            "primary_domain": domain_indicators["primary"],
            "sub_domains": domain_indicators["secondary"],
            "domain_characteristics": await self._extract_domain_characteristics(analysis),
            "operational_context": await self._analyze_operational_context(analysis),
            "data_ecosystem": await self._map_data_ecosystem(analysis),
            "stakeholder_map": await self._map_stakeholders(analysis),
            "risk_profile": await self._assess_risk_profile(analysis)
        }
        
        return domain_model
    
    async def _discover_regulations_from_use_case(self, 
                                                analysis: UseCaseAnalysis,
                                                domain_model: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Discover applicable regulations from use case characteristics"""
        
        regulations = []
        
        # Analyze data types to determine regulations
        data_analysis = await self._analyze_data_for_regulations(analysis)
        
        # Healthcare data indicators
        if self._handles_health_data(analysis, data_analysis):
            regulations.append({
                "regulation": "HIPAA",
                "reason": "System handles protected health information",
                "evidence": data_analysis.get("health_data_types", []),
                "requirements": await self._derive_hipaa_requirements(analysis)
            })
        
        # Financial data indicators
        if self._handles_financial_data(analysis, data_analysis):
            regulations.extend(await self._discover_financial_regulations(analysis, data_analysis))
        
        # Personal data indicators (GDPR, CCPA)
        if self._handles_personal_data(analysis, data_analysis):
            regulations.extend(await self._discover_privacy_regulations(analysis, data_analysis))
        
        # Education data indicators
        if self._handles_education_data(analysis, data_analysis):
            regulations.extend(await self._discover_education_regulations(analysis, data_analysis))
        
        # Industry-specific regulations
        industry_regs = await self._discover_industry_regulations(analysis, domain_model)
        regulations.extend(industry_regs)
        
        return regulations
    
    async def _discover_standards_from_operations(self,
                                                analysis: UseCaseAnalysis,
                                                domain_model: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Discover required standards from operational requirements"""
        
        standards = []
        
        # Analyze operations to determine standards
        for transformation in analysis.transformations:
            # Data exchange operations
            if self._involves_data_exchange(transformation):
                exchange_standards = await self._determine_exchange_standards(transformation, analysis)
                standards.extend(exchange_standards)
            
            # Processing operations
            if self._involves_specialized_processing(transformation):
                processing_standards = await self._determine_processing_standards(transformation, analysis)
                standards.extend(processing_standards)
        
        # Integration-based standards
        for integration in analysis.integration_points:
            integration_standards = await self._determine_integration_standards(integration)
            standards.extend(integration_standards)
        
        # Remove duplicates and prioritize
        standards = self._deduplicate_and_prioritize_standards(standards)
        
        return standards
    
    async def _derive_edge_cases_from_problem(self,
                                            analysis: UseCaseAnalysis,
                                            domain_model: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Derive edge cases from problem decomposition"""
        
        edge_cases = []
        
        # From input analysis
        for input_type, input_details in analysis.inputs.items():
            input_edges = await self._derive_input_edge_cases(input_type, input_details, analysis)
            edge_cases.extend(input_edges)
        
        # From transformation analysis
        for transformation in analysis.transformations:
            transform_edges = await self._derive_transformation_edge_cases(transformation, analysis)
            edge_cases.extend(transform_edges)
        
        # From decision points
        for decision in analysis.decisions:
            decision_edges = await self._derive_decision_edge_cases(decision, analysis)
            edge_cases.extend(decision_edges)
        
        # From constraint conflicts
        constraint_edges = await self._derive_constraint_edge_cases(analysis)
        edge_cases.extend(constraint_edges)
        
        # From integration points
        for integration in analysis.integration_points:
            integration_edges = await self._derive_integration_edge_cases(integration, analysis)
            edge_cases.extend(integration_edges)
        
        # Prioritize by impact
        edge_cases = self._prioritize_edge_cases(edge_cases, analysis)
        
        return edge_cases
    
    async def _analyze_data_sensitivity(self,
                                      analysis: UseCaseAnalysis,
                                      domain_model: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze data sensitivity requirements"""
        
        sensitivity_analysis = {
            "data_categories": {},
            "sensitivity_levels": {},
            "protection_requirements": {},
            "access_controls": {}
        }
        
        # Analyze each data type mentioned
        all_data_types = self._extract_all_data_types(analysis)
        
        for data_type in all_data_types:
            category = await self._categorize_data_sensitivity(data_type, analysis)
            sensitivity_analysis["data_categories"][data_type] = category
            
            level = await self._determine_sensitivity_level(data_type, category, analysis)
            sensitivity_analysis["sensitivity_levels"][data_type] = level
            
            protection = await self._determine_protection_requirements(data_type, level, analysis)
            sensitivity_analysis["protection_requirements"][data_type] = protection
            
            access = await self._determine_access_controls(data_type, level, analysis)
            sensitivity_analysis["access_controls"][data_type] = access
        
        return sensitivity_analysis
    
    async def _determine_compliance_needs(self,
                                        analysis: UseCaseAnalysis,
                                        domain_model: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Determine compliance requirements from use case"""
        
        compliance_needs = []
        
        # Analyze operational context
        if domain_model.get("operational_context", {}).get("cross_border"):
            compliance_needs.append({
                "area": "data_residency",
                "reason": "Cross-border data transfer detected",
                "requirements": ["Data localization", "Transfer agreements"]
            })
        
        # Analyze stakeholders
        if self._involves_minors(analysis):
            compliance_needs.append({
                "area": "child_protection",
                "reason": "System may be used by minors",
                "requirements": ["Age verification", "Parental consent", "Content filtering"]
            })
        
        # Analyze data retention
        if self._requires_audit_trail(analysis):
            compliance_needs.append({
                "area": "audit_compliance",
                "reason": "System requires audit trail",
                "requirements": ["Immutable logs", "Retention policies", "Access logs"]
            })
        
        # Industry-specific compliance
        industry_compliance = await self._determine_industry_compliance(domain_model, analysis)
        compliance_needs.extend(industry_compliance)
        
        return compliance_needs
    
    async def _extract_operational_requirements(self,
                                              analysis: UseCaseAnalysis,
                                              domain_model: Dict[str, Any]) -> Dict[str, Any]:
        """Extract operational requirements from use case"""
        
        operational_reqs = {
            "availability": await self._determine_availability_requirements(analysis),
            "performance": await self._determine_performance_requirements(analysis),
            "scalability": await self._determine_scalability_requirements(analysis),
            "reliability": await self._determine_reliability_requirements(analysis),
            "maintainability": await self._determine_maintainability_requirements(analysis),
            "security": await self._determine_security_requirements(analysis),
            "monitoring": await self._determine_monitoring_requirements(analysis),
            "disaster_recovery": await self._determine_dr_requirements(analysis)
        }
        
        return operational_reqs
    
    # Helper methods for domain discovery
    
    async def _analyze_domain_indicators(self, analysis: UseCaseAnalysis) -> Dict[str, Any]:
        """Analyze indicators to determine domain"""
        
        # Look for domain-specific terminology
        problem_text = f"{analysis.problem_statement} {analysis.problem_context}"
        
        indicators = {
            "healthcare": ["patient", "medical", "diagnosis", "treatment", "clinical", "health"],
            "finance": ["payment", "transaction", "investment", "banking", "trading", "financial"],
            "education": ["student", "learning", "course", "teaching", "curriculum", "assessment"],
            "legal": ["contract", "compliance", "regulation", "legal", "attorney", "court"],
            "retail": ["product", "inventory", "shopping", "customer", "order", "cart"],
            "logistics": ["shipping", "delivery", "warehouse", "supply chain", "tracking"],
            "government": ["citizen", "public service", "municipality", "federal", "constituent"]
        }
        
        scores = {}
        for domain, keywords in indicators.items():
            score = sum(1 for keyword in keywords if keyword in problem_text.lower())
            if score > 0:
                scores[domain] = score
        
        # Determine primary and secondary domains
        sorted_domains = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        return {
            "primary": sorted_domains[0][0] if sorted_domains else "general",
            "secondary": [d[0] for d in sorted_domains[1:3] if d[1] > 0]
        }
    
    def _handles_health_data(self, analysis: UseCaseAnalysis, data_analysis: Dict[str, Any]) -> bool:
        """Check if system handles health data"""
        health_indicators = [
            "medical", "patient", "diagnosis", "treatment", "prescription",
            "health record", "clinical", "symptom", "medication", "therapy"
        ]
        
        # Check in problem statement
        problem_text = f"{analysis.problem_statement} {analysis.problem_context}".lower()
        
        # Check in data types
        data_text = " ".join(str(v) for v in analysis.inputs.values()).lower()
        data_text += " ".join(str(v) for v in analysis.outputs.values()).lower()
        
        return any(indicator in problem_text or indicator in data_text for indicator in health_indicators)
    
    def _handles_financial_data(self, analysis: UseCaseAnalysis, data_analysis: Dict[str, Any]) -> bool:
        """Check if system handles financial data"""
        financial_indicators = [
            "payment", "credit card", "bank account", "transaction", "invoice",
            "financial", "money", "currency", "investment", "trading"
        ]
        
        problem_text = f"{analysis.problem_statement} {analysis.problem_context}".lower()
        data_text = " ".join(str(v) for v in analysis.inputs.values()).lower()
        
        return any(indicator in problem_text or indicator in data_text for indicator in financial_indicators)
    
    def _handles_personal_data(self, analysis: UseCaseAnalysis, data_analysis: Dict[str, Any]) -> bool:
        """Check if system handles personal data"""
        # Most systems handle some personal data
        personal_indicators = [
            "user", "name", "email", "address", "phone", "personal",
            "profile", "account", "identity", "demographic"
        ]
        
        all_text = f"{analysis.problem_statement} {str(analysis.inputs)} {str(analysis.outputs)}".lower()
        
        return any(indicator in all_text for indicator in personal_indicators)
    
    def _handles_education_data(self, analysis: UseCaseAnalysis, data_analysis: Dict[str, Any]) -> bool:
        """Check if system handles education data"""
        education_indicators = [
            "student", "grade", "course", "enrollment", "transcript",
            "academic", "school", "university", "learning", "assessment"
        ]
        
        all_text = f"{analysis.problem_statement} {analysis.problem_context}".lower()
        
        return any(indicator in all_text for indicator in education_indicators)
    
    async def _analyze_data_for_regulations(self, analysis: UseCaseAnalysis) -> Dict[str, Any]:
        """Analyze data types to determine applicable regulations"""
        
        data_analysis = {
            "personal_data_types": [],
            "health_data_types": [],
            "financial_data_types": [],
            "education_data_types": [],
            "sensitive_categories": []
        }
        
        # Analyze inputs and outputs
        for data_type, details in {**analysis.inputs, **analysis.outputs}.items():
            data_lower = data_type.lower()
            
            # Categorize data
            if any(term in data_lower for term in ["name", "email", "phone", "address", "birth"]):
                data_analysis["personal_data_types"].append(data_type)
            
            if any(term in data_lower for term in ["medical", "health", "symptom", "diagnosis"]):
                data_analysis["health_data_types"].append(data_type)
            
            if any(term in data_lower for term in ["payment", "card", "account", "financial"]):
                data_analysis["financial_data_types"].append(data_type)
            
            if any(term in data_lower for term in ["grade", "transcript", "enrollment"]):
                data_analysis["education_data_types"].append(data_type)
        
        return data_analysis
    
    async def _derive_hipaa_requirements(self, analysis: UseCaseAnalysis) -> List[str]:
        """Derive HIPAA requirements from use case"""
        requirements = []
        
        # Technical safeguards
        requirements.append("Implement access controls with unique user identification")
        requirements.append("Automatic logoff after inactivity")
        requirements.append("Encryption of PHI in transit and at rest")
        
        # Administrative safeguards
        if "employee" in str(analysis.primary_users).lower():
            requirements.append("Employee training on PHI handling")
            requirements.append("Access authorization procedures")
        
        # Physical safeguards (if applicable)
        if any("device" in str(inp).lower() for inp in analysis.inputs):
            requirements.append("Device and media controls")
        
        # Audit controls
        requirements.append("Hardware, software, and procedural audit mechanisms")
        
        return requirements
    
    async def _discover_financial_regulations(self, analysis: UseCaseAnalysis, data_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Discover financial regulations"""
        regulations = []
        
        # PCI-DSS for payment card data
        if any("card" in dt.lower() or "payment" in dt.lower() for dt in data_analysis.get("financial_data_types", [])):
            regulations.append({
                "regulation": "PCI-DSS",
                "reason": "System processes payment card data",
                "evidence": [dt for dt in data_analysis["financial_data_types"] if "card" in dt.lower()],
                "requirements": [
                    "Secure network and systems",
                    "Protect cardholder data",
                    "Vulnerability management program",
                    "Access control measures"
                ]
            })
        
        # SOX for public company financial data
        if "financial reporting" in analysis.problem_statement.lower():
            regulations.append({
                "regulation": "SOX",
                "reason": "System handles financial reporting",
                "evidence": ["Financial reporting mentioned in use case"],
                "requirements": [
                    "Internal controls over financial reporting",
                    "Audit trail maintenance",
                    "Data integrity controls"
                ]
            })
        
        return regulations
    
    async def _discover_privacy_regulations(self, analysis: UseCaseAnalysis, data_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Discover privacy regulations"""
        regulations = []
        
        # GDPR for EU data subjects
        if analysis.user_contexts and any("eu" in context.lower() or "europe" in context.lower() 
                                        for context in analysis.user_contexts.values()):
            regulations.append({
                "regulation": "GDPR",
                "reason": "System may process EU resident data",
                "evidence": ["EU users mentioned or likely"],
                "requirements": [
                    "Lawful basis for processing",
                    "Right to access and portability",
                    "Right to erasure",
                    "Privacy by design"
                ]
            })
        
        # CCPA for California residents
        if "california" in str(analysis.user_contexts).lower() or len(analysis.primary_users) > 1:
            regulations.append({
                "regulation": "CCPA",
                "reason": "System may process California resident data",
                "evidence": ["Multi-user system that may include CA residents"],
                "requirements": [
                    "Disclosure of data collection",
                    "Right to opt-out",
                    "Right to deletion",
                    "Non-discrimination"
                ]
            })
        
        return regulations
    
    async def _discover_education_regulations(self, analysis: UseCaseAnalysis, data_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Discover education regulations"""
        regulations = []
        
        # FERPA for student records
        if data_analysis.get("education_data_types"):
            regulations.append({
                "regulation": "FERPA",
                "reason": "System handles student education records",
                "evidence": data_analysis["education_data_types"],
                "requirements": [
                    "Parental access rights",
                    "Consent for disclosure",
                    "Directory information policies",
                    "Security of education records"
                ]
            })
        
        # COPPA for children under 13
        if any("child" in user.lower() or "minor" in user.lower() for user in analysis.primary_users):
            regulations.append({
                "regulation": "COPPA",
                "reason": "System may be used by children under 13",
                "evidence": ["Child/minor users identified"],
                "requirements": [
                    "Parental consent for data collection",
                    "Parental access to child's data",
                    "Deletion upon request",
                    "Data minimization"
                ]
            })
        
        return regulations
    
    async def _synthesize_requirements(self, discoveries: Dict[str, Any], analysis: UseCaseAnalysis) -> Dict[str, Any]:
        """Synthesize discoveries into coherent requirements"""
        
        requirements = {
            "regulations": discoveries.get("regulations", []),
            "standards": discoveries.get("standards", []),
            "edge_cases": discoveries.get("edge_cases", []),
            "data_protection": discoveries.get("data_sensitivity", {}),
            "compliance": discoveries.get("compliance", []),
            "operational": discoveries.get("operational_requirements", {}),
            "derived_constraints": await self._derive_constraints_from_discoveries(discoveries, analysis),
            "implementation_requirements": await self._derive_implementation_requirements(discoveries, analysis)
        }
        
        return requirements
    
    async def _derive_constraints_from_discoveries(self, discoveries: Dict[str, Any], analysis: UseCaseAnalysis) -> List[str]:
        """Derive constraints from discoveries"""
        constraints = []
        
        # From regulations
        for reg in discoveries.get("regulations", []):
            constraints.extend([f"{reg['regulation']}: {req}" for req in reg.get("requirements", [])])
        
        # From data sensitivity
        sensitivity = discoveries.get("data_sensitivity", {})
        for data_type, level in sensitivity.get("sensitivity_levels", {}).items():
            if level in ["high", "critical"]:
                constraints.append(f"High protection required for {data_type}")
        
        return constraints
    
    async def _explain_discoveries(self, discoveries: Dict[str, Any], analysis: UseCaseAnalysis) -> str:
        """Generate explanation of discoveries"""
        
        explanation = f"""## Domain Requirements Discovery

Based on first-principles analysis of your use case:

### Problem Context
- **Problem**: {analysis.problem_statement}
- **Users**: {', '.join(analysis.primary_users)}
- **Critical Operations**: {len(analysis.transformations)} core transformations

### Discovered Requirements

**Regulations** ({len(discoveries.get('regulations', []))} found):
"""
        
        for reg in discoveries.get("regulations", [])[:3]:
            explanation += f"- **{reg['regulation']}**: {reg['reason']}\n"
        
        explanation += f"""
**Standards** ({len(discoveries.get('standards', []))} identified):
"""
        
        for std in discoveries.get("standards", [])[:3]:
            explanation += f"- **{std.get('standard', 'Unknown')}**: {std.get('reason', 'Required for operations')}\n"
        
        explanation += f"""
**Critical Edge Cases** ({len(discoveries.get('edge_cases', []))} derived):
"""
        
        for edge in discoveries.get("edge_cases", [])[:5]:
            explanation += f"- {edge.get('scenario', 'Edge case')}: {edge.get('impact', 'Unknown impact')}\n"
        
        explanation += """
### Why These Were Discovered

I analyzed your use case from first principles:
1. Examined the data types you handle to determine regulations
2. Analyzed your operations to identify required standards  
3. Derived edge cases from your problem decomposition
4. Built requirements from the ground up, not from templates

This ensures requirements are specific to YOUR use case, not generic."""
        
        return explanation
    
    def _calculate_discovery_confidence(self, discoveries: Dict[str, Any]) -> float:
        """Calculate confidence in discoveries"""
        
        confidence_factors = {
            "regulations": 0.9 if discoveries.get("regulations") else 0.5,
            "standards": 0.8 if discoveries.get("standards") else 0.5,
            "edge_cases": 0.85 if len(discoveries.get("edge_cases", [])) > 5 else 0.6,
            "data_sensitivity": 0.9 if discoveries.get("data_sensitivity") else 0.5,
            "compliance": 0.85 if discoveries.get("compliance") else 0.6
        }
        
        return sum(confidence_factors.values()) / len(confidence_factors)
    
    # Additional helper methods...
    
    def _extract_all_data_types(self, analysis: UseCaseAnalysis) -> Set[str]:
        """Extract all data types mentioned in analysis"""
        data_types = set()
        
        # From inputs
        data_types.update(analysis.inputs.keys())
        
        # From outputs  
        data_types.update(analysis.outputs.keys())
        
        # From transformations
        for transformation in analysis.transformations:
            if "data" in str(transformation).lower():
                # Extract data references
                words = str(transformation).split()
                for word in words:
                    if "data" in word.lower() or any(c.isupper() for c in word):
                        data_types.add(word)
        
        return data_types
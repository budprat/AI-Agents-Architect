"""Legal Analyzer Module for legal domain agents."""

import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from agents.master_architect.modules.base_module import BaseModule

logger = logging.getLogger(__name__)


class LegalAnalyzerModule(BaseModule):
    """Legal clause analysis and compliance checking for legal domain agents."""
    
    def __init__(self):
        super().__init__()
        self.name = "legal_analyzer"
        self.description = "Legal clause analysis, contract review, and compliance checking"
        self.dependencies = ["spacy>=3.7.0", "nltk>=3.10.4"]
        self.imports = ["logging", "json", "re", "datetime", "typing", "hashlib"]
    
    def generate_code(self, config: Dict[str, Any]) -> str:
        """Generate legal analyzer code."""
        enable_contract_analysis = config.get('enable_contract_analysis', True)
        enable_compliance_check = config.get('enable_compliance_check', True)
        enable_risk_assessment = config.get('enable_risk_assessment', True)
        jurisdictions = config.get('jurisdictions', ['US', 'EU', 'UK'])
        document_types = config.get('document_types', ['contract', 'agreement', 'terms', 'policy'])
        
        return f'''
    # Legal Analyzer Module
    
    def _initialize_legal_analyzer(self):
        """Initialize legal analysis components."""
        self.enable_contract_analysis = {enable_contract_analysis}
        self.enable_compliance_check = {enable_compliance_check}
        self.enable_risk_assessment = {enable_risk_assessment}
        self.jurisdictions = {jurisdictions}
        self.document_types = {document_types}
        
        # Load legal knowledge bases
        self.standard_clauses = self._load_standard_clauses()
        self.red_flag_terms = self._load_red_flag_terms()
        self.compliance_requirements = self._load_compliance_requirements()
        self.legal_definitions = self._load_legal_definitions()
        
        # Initialize analysis tracking
        self.analysis_history = []
        
        logger.info(f"Legal analyzer initialized for jurisdictions: {{self.jurisdictions}}")
    
    def _load_standard_clauses(self) -> Dict[str, Dict[str, Any]]:
        """Load standard legal clause patterns."""
        return {{
            "limitation_of_liability": {{
                "patterns": [
                    r"limit.{0,20}liability",
                    r"shall not be liable",
                    r"maximum liability",
                    r"aggregate liability"
                ],
                "importance": "high",
                "risk_if_missing": "high"
            }},
            "indemnification": {{
                "patterns": [
                    r"indemnify and hold harmless",
                    r"shall indemnify",
                    r"indemnification obligations"
                ],
                "importance": "high",
                "risk_if_missing": "medium"
            }},
            "termination": {{
                "patterns": [
                    r"termination of.{0,20}agreement",
                    r"may terminate",
                    r"termination for cause",
                    r"termination without cause"
                ],
                "importance": "high",
                "risk_if_missing": "high"
            }},
            "confidentiality": {{
                "patterns": [
                    r"confidential information",
                    r"non-disclosure",
                    r"proprietary information",
                    r"shall not disclose"
                ],
                "importance": "high",
                "risk_if_missing": "high"
            }},
            "governing_law": {{
                "patterns": [
                    r"governed by.{0,20}laws of",
                    r"shall be governed",
                    r"applicable law"
                ],
                "importance": "medium",
                "risk_if_missing": "medium"
            }},
            "dispute_resolution": {{
                "patterns": [
                    r"arbitration",
                    r"mediation",
                    r"dispute resolution",
                    r"exclusive jurisdiction"
                ],
                "importance": "medium",
                "risk_if_missing": "medium"
            }},
            "intellectual_property": {{
                "patterns": [
                    r"intellectual property",
                    r"ownership of.{0,20}rights",
                    r"work for hire",
                    r"assignment of rights"
                ],
                "importance": "high",
                "risk_if_missing": "high"
            }},
            "warranties": {{
                "patterns": [
                    r"represents and warrants",
                    r"warranty disclaimer",
                    r"as.is.{0,10}basis",
                    r"fitness for.{0,20}purpose"
                ],
                "importance": "high",
                "risk_if_missing": "medium"
            }}
        }}
    
    def _load_red_flag_terms(self) -> Dict[str, List[str]]:
        """Load terms that may indicate problematic clauses."""
        return {{
            "unlimited_liability": [
                "unlimited liability", "no limitation", "full liability",
                "personally liable", "individual liability"
            ],
            "one_sided_terms": [
                "sole discretion", "absolute discretion", "may change at any time",
                "without notice", "for any reason", "non-negotiable"
            ],
            "perpetual_obligations": [
                "in perpetuity", "survives termination indefinitely",
                "forever", "permanent", "irrevocable"
            ],
            "broad_rights_grant": [
                "all rights", "unlimited use", "any purpose",
                "worldwide rights", "exclusive rights to all"
            ],
            "waiver_of_rights": [
                "waive all claims", "waive right to sue",
                "waive jury trial", "class action waiver"
            ],
            "automatic_renewal": [
                "automatically renews", "evergreen clause",
                "continuous renewal", "perpetual renewal"
            ]
        }}
    
    def _load_compliance_requirements(self) -> Dict[str, Dict[str, List[str]]]:
        """Load jurisdiction-specific compliance requirements."""
        return {{
            "GDPR": {{
                "required_clauses": [
                    "data protection", "privacy rights", "data subject rights",
                    "lawful basis", "data retention", "data breach notification"
                ],
                "jurisdictions": ["EU", "UK"]
            }},
            "CCPA": {{
                "required_clauses": [
                    "consumer privacy rights", "opt-out", "data sale",
                    "right to delete", "non-discrimination"
                ],
                "jurisdictions": ["US-CA"]
            }},
            "HIPAA": {{
                "required_clauses": [
                    "protected health information", "minimum necessary",
                    "safeguards", "breach notification", "business associate"
                ],
                "jurisdictions": ["US"],
                "sector": "healthcare"
            }},
            "SOX": {{
                "required_clauses": [
                    "internal controls", "financial reporting",
                    "audit requirements", "document retention"
                ],
                "jurisdictions": ["US"],
                "sector": "financial"
            }}
        }}
    
    def _load_legal_definitions(self) -> Dict[str, str]:
        """Load common legal term definitions."""
        return {{
            "force_majeure": "Unforeseeable circumstances that prevent a party from fulfilling a contract",
            "indemnification": "Security or protection against a loss or other financial burden",
            "severability": "If one part of the contract is invalid, the rest remains enforceable",
            "assignment": "Transfer of rights or obligations to another party",
            "novation": "Replacement of one party in a contract with another party",
            "consideration": "Something of value exchanged between parties",
            "breach": "Failure to perform any duty or obligation in a contract",
            "remedy": "Legal means to recover a right or obtain redress for a wrong"
        }}
    
    async def analyze_document(self, document_text: str, document_type: str = "contract",
                             jurisdiction: str = "US") -> Dict[str, Any]:
        """Analyze legal document for clauses, risks, and compliance.
        
        Args:
            document_text: Full text of legal document
            document_type: Type of document (contract, agreement, etc.)
            jurisdiction: Applicable jurisdiction
            
        Returns:
            Dict containing comprehensive legal analysis
        """
        analysis_result = {{
            "document_type": document_type,
            "jurisdiction": jurisdiction,
            "timestamp": datetime.now().isoformat(),
            "clauses_found": {{}},
            "missing_clauses": [],
            "red_flags": [],
            "compliance_issues": [],
            "risk_assessment": {{}},
            "recommendations": []
        }}
        
        # Analyze standard clauses
        if self.enable_contract_analysis:
            clause_analysis = await self._analyze_standard_clauses(document_text)
            analysis_result["clauses_found"] = clause_analysis["found"]
            analysis_result["missing_clauses"] = clause_analysis["missing"]
        
        # Check for red flag terms
        red_flags = await self._check_red_flags(document_text)
        analysis_result["red_flags"] = red_flags
        
        # Check compliance requirements
        if self.enable_compliance_check:
            compliance_issues = await self._check_compliance(document_text, jurisdiction)
            analysis_result["compliance_issues"] = compliance_issues
        
        # Perform risk assessment
        if self.enable_risk_assessment:
            risk_assessment = await self._assess_risks(analysis_result)
            analysis_result["risk_assessment"] = risk_assessment
        
        # Generate recommendations
        recommendations = await self._generate_recommendations(analysis_result)
        analysis_result["recommendations"] = recommendations
        
        # Track analysis
        self._track_analysis(analysis_result)
        
        return analysis_result
    
    async def _analyze_standard_clauses(self, document_text: str) -> Dict[str, Any]:
        """Analyze document for standard legal clauses."""
        document_lower = document_text.lower()
        found_clauses = {{}}
        missing_clauses = []
        
        for clause_name, clause_info in self.standard_clauses.items():
            found = False
            matched_patterns = []
            
            for pattern in clause_info["patterns"]:
                if re.search(pattern, document_lower, re.IGNORECASE):
                    found = True
                    matched_patterns.append(pattern)
            
            if found:
                # Extract clause text (simplified - in production, use NLP)
                clause_text = self._extract_clause_text(document_text, matched_patterns[0])
                found_clauses[clause_name] = {{
                    "present": True,
                    "patterns_matched": matched_patterns,
                    "text_excerpt": clause_text[:200] + "..." if len(clause_text) > 200 else clause_text,
                    "importance": clause_info["importance"]
                }}
            else:
                missing_clauses.append({{
                    "clause": clause_name,
                    "importance": clause_info["importance"],
                    "risk": clause_info["risk_if_missing"]
                }})
        
        return {{"found": found_clauses, "missing": missing_clauses}}
    
    def _extract_clause_text(self, document_text: str, pattern: str) -> str:
        """Extract clause text around matched pattern."""
        match = re.search(pattern, document_text, re.IGNORECASE)
        if match:
            start = max(0, match.start() - 100)
            end = min(len(document_text), match.end() + 300)
            return document_text[start:end].strip()
        return ""
    
    async def _check_red_flags(self, document_text: str) -> List[Dict[str, Any]]:
        """Check document for red flag terms."""
        document_lower = document_text.lower()
        red_flags_found = []
        
        for flag_type, terms in self.red_flag_terms.items():
            for term in terms:
                if term in document_lower:
                    # Find context around the term
                    context = self._extract_context(document_text, term)
                    red_flags_found.append({{
                        "type": flag_type,
                        "term": term,
                        "context": context,
                        "severity": "high" if flag_type in ["unlimited_liability", "waiver_of_rights"] else "medium",
                        "explanation": self._explain_red_flag(flag_type)
                    }})
        
        return red_flags_found
    
    def _extract_context(self, text: str, term: str, context_length: int = 100) -> str:
        """Extract context around a term."""
        index = text.lower().find(term.lower())
        if index != -1:
            start = max(0, index - context_length)
            end = min(len(text), index + len(term) + context_length)
            return "..." + text[start:end] + "..."
        return ""
    
    def _explain_red_flag(self, flag_type: str) -> str:
        """Provide explanation for red flag types."""
        explanations = {{
            "unlimited_liability": "This could expose you to unlimited financial risk",
            "one_sided_terms": "These terms heavily favor the other party",
            "perpetual_obligations": "These obligations continue indefinitely",
            "broad_rights_grant": "This grants very broad rights to the other party",
            "waiver_of_rights": "This waives important legal rights",
            "automatic_renewal": "This contract renews automatically without action"
        }}
        return explanations.get(flag_type, "Potentially problematic term")
    
    async def _check_compliance(self, document_text: str, jurisdiction: str) -> List[Dict[str, Any]]:
        """Check document for compliance with jurisdiction requirements."""
        compliance_issues = []
        document_lower = document_text.lower()
        
        for regulation, requirements in self.compliance_requirements.items():
            # Check if regulation applies to this jurisdiction
            if jurisdiction in requirements.get("jurisdictions", []):
                missing_requirements = []
                
                for required_clause in requirements["required_clauses"]:
                    if required_clause not in document_lower:
                        missing_requirements.append(required_clause)
                
                if missing_requirements:
                    compliance_issues.append({{
                        "regulation": regulation,
                        "jurisdiction": jurisdiction,
                        "missing_requirements": missing_requirements,
                        "severity": "high",
                        "recommendation": f"Add {{regulation}} compliance clauses"
                    }})
        
        return compliance_issues
    
    async def _assess_risks(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """Assess overall risk level based on analysis."""
        risk_scores = {{
            "legal_risk": 0,
            "financial_risk": 0,
            "compliance_risk": 0,
            "operational_risk": 0
        }}
        
        # Calculate legal risk
        missing_important = [c for c in analysis_result["missing_clauses"] 
                           if c["importance"] == "high"]
        risk_scores["legal_risk"] = min(len(missing_important) * 0.2, 1.0)
        
        # Calculate financial risk
        financial_red_flags = [f for f in analysis_result["red_flags"] 
                             if f["type"] in ["unlimited_liability", "broad_rights_grant"]]
        risk_scores["financial_risk"] = min(len(financial_red_flags) * 0.3, 1.0)
        
        # Calculate compliance risk
        risk_scores["compliance_risk"] = min(len(analysis_result["compliance_issues"]) * 0.25, 1.0)
        
        # Calculate operational risk
        operational_flags = [f for f in analysis_result["red_flags"] 
                           if f["type"] in ["one_sided_terms", "automatic_renewal"]]
        risk_scores["operational_risk"] = min(len(operational_flags) * 0.2, 1.0)
        
        # Overall risk
        overall_risk = sum(risk_scores.values()) / len(risk_scores)
        
        return {{
            "risk_scores": risk_scores,
            "overall_risk": overall_risk,
            "risk_level": self._categorize_risk_level(overall_risk),
            "highest_risks": sorted(risk_scores.items(), key=lambda x: x[1], reverse=True)[:2]
        }}
    
    def _categorize_risk_level(self, risk_score: float) -> str:
        """Categorize risk level based on score."""
        if risk_score >= 0.7:
            return "high"
        elif risk_score >= 0.4:
            return "medium"
        elif risk_score >= 0.2:
            return "low"
        else:
            return "minimal"
    
    async def _generate_recommendations(self, analysis_result: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on analysis."""
        recommendations = []
        
        # Recommendations for missing clauses
        high_importance_missing = [c for c in analysis_result["missing_clauses"] 
                                 if c["importance"] == "high"]
        if high_importance_missing:
            recommendations.append(
                f"Add missing critical clauses: {{', '.join([c['clause'] for c in high_importance_missing])}}"
            )
        
        # Recommendations for red flags
        if analysis_result["red_flags"]:
            high_severity_flags = [f for f in analysis_result["red_flags"] 
                                 if f["severity"] == "high"]
            if high_severity_flags:
                recommendations.append(
                    "Review and negotiate high-risk terms, particularly regarding liability and rights"
                )
        
        # Compliance recommendations
        if analysis_result["compliance_issues"]:
            for issue in analysis_result["compliance_issues"]:
                recommendations.append(issue["recommendation"])
        
        # Risk-based recommendations
        risk_level = analysis_result["risk_assessment"]["risk_level"]
        if risk_level in ["high", "medium"]:
            recommendations.append("Consider legal counsel review before signing")
        
        # General recommendations
        recommendations.append("Ensure all parties understand their obligations")
        recommendations.append("Keep signed copies in secure storage")
        
        return recommendations
    
    def _track_analysis(self, analysis_result: Dict[str, Any]) -> None:
        """Track analysis for audit and improvement."""
        # Create analysis summary
        summary = {{
            "timestamp": analysis_result["timestamp"],
            "document_type": analysis_result["document_type"],
            "jurisdiction": analysis_result["jurisdiction"],
            "risk_level": analysis_result["risk_assessment"]["risk_level"],
            "red_flags_count": len(analysis_result["red_flags"]),
            "missing_clauses_count": len(analysis_result["missing_clauses"]),
            "document_hash": hashlib.sha256(
                f"{{analysis_result['timestamp']}}{{analysis_result['document_type']}}".encode()
            ).hexdigest()[:16]
        }}
        
        self.analysis_history.append(summary)
        
        # Keep only last 500 analyses
        if len(self.analysis_history) > 500:
            self.analysis_history = self.analysis_history[-500:]
    
    async def generate_contract_summary(self, document_text: str) -> Dict[str, Any]:
        """Generate executive summary of contract terms.
        
        Args:
            document_text: Contract text
            
        Returns:
            Dict containing contract summary
        """
        # Extract key information
        parties = self._extract_parties(document_text)
        term = self._extract_term(document_text)
        payment_terms = self._extract_payment_terms(document_text)
        key_obligations = self._extract_key_obligations(document_text)
        
        return {{
            "parties": parties,
            "term": term,
            "payment_terms": payment_terms,
            "key_obligations": key_obligations,
            "summary": self._generate_plain_english_summary(
                parties, term, payment_terms, key_obligations
            )
        }}
    
    def _extract_parties(self, document_text: str) -> List[str]:
        """Extract party names from contract."""
        # Simplified extraction - in production use NER
        party_patterns = [
            r"between\s+([A-Z][A-Za-z\s&,.\-]+)\s+and",
            r"WHEREAS,\s+([A-Z][A-Za-z\s&,.\-]+)",
            r'"([A-Z][A-Za-z\s&,.\-]+)"\s+\(.*"Party"'
        ]
        
        parties = []
        for pattern in party_patterns:
            matches = re.findall(pattern, document_text)
            parties.extend(matches)
        
        return list(set(parties))[:2]  # Usually 2 main parties
    
    def _extract_term(self, document_text: str) -> str:
        """Extract contract term/duration."""
        term_patterns = [
            r"term.{0,20}(\d+)\s*(years?|months?|days?)",
            r"expires?.{0,20}(\d{{1,2}}/\d{{1,2}}/\d{{4}})",
            r"effective.{0,20}until.{0,20}(\d{{1,2}}/\d{{1,2}}/\d{{4}})"
        ]
        
        for pattern in term_patterns:
            match = re.search(pattern, document_text, re.IGNORECASE)
            if match:
                return match.group(0)
        
        return "Term not specified"
    
    def _extract_payment_terms(self, document_text: str) -> str:
        """Extract payment terms."""
        payment_patterns = [
            r"\$[\d,]+(?:\.\d{{2}})?",
            r"payment.{0,20}(monthly|annually|quarterly)",
            r"due.{0,20}(\d+)\s*days?"
        ]
        
        payment_info = []
        for pattern in payment_patterns:
            matches = re.findall(pattern, document_text, re.IGNORECASE)
            if matches:
                payment_info.extend(matches[:2])  # First 2 matches
        
        return ", ".join(payment_info) if payment_info else "Payment terms not specified"
    
    def _extract_key_obligations(self, document_text: str) -> List[str]:
        """Extract key obligations from contract."""
        obligation_patterns = [
            r"shall\s+([^.]+)\.",
            r"must\s+([^.]+)\.",
            r"agrees?\s+to\s+([^.]+)\."
        ]
        
        obligations = []
        for pattern in obligation_patterns:
            matches = re.findall(pattern, document_text, re.IGNORECASE)
            obligations.extend([m.strip() for m in matches[:3]])  # Top 3 per pattern
        
        return obligations[:5]  # Return top 5 obligations
    
    def _generate_plain_english_summary(self, parties: List[str], term: str, 
                                      payment_terms: str, obligations: List[str]) -> str:
        """Generate plain English summary."""
        party_str = " and ".join(parties) if parties else "The parties"
        obligation_str = "; ".join(obligations[:3]) if obligations else "perform their obligations"
        
        return (
            f"{{party_str}} agree to a contract for {{term}}. "
            f"Payment terms: {{payment_terms}}. "
            f"Key obligations include: {{obligation_str}}."
        )
    
    async def check_legal_disclaimer(self) -> str:
        """Generate legal disclaimer for legal analysis."""
        return (
            "LEGAL DISCLAIMER: This analysis is provided for informational purposes only "
            "and does not constitute legal advice. The analysis is based on automated "
            "pattern recognition and may not capture all legal nuances. Always consult "
            "with a qualified attorney before making legal decisions. This analysis does "
            "not create an attorney-client relationship."
        )
'''
    
    def generate_imports(self) -> List[str]:
        """Generate import statements."""
        return [
            "import logging",
            "import json", 
            "import re",
            "import hashlib",
            "from datetime import datetime",
            "from typing import Dict, Any, List, Optional, Tuple"
        ]
    
    def get_initialization_code(self, config: Dict[str, Any]) -> str:
        """Generate initialization code."""
        return """
        # Initialize legal analyzer
        self._initialize_legal_analyzer()
        self.legal_analysis_enabled = True
        self.legal_disclaimer = await self.check_legal_disclaimer()"""
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate legal analyzer configuration."""
        # Boolean validations
        boolean_options = ['enable_contract_analysis', 'enable_compliance_check', 
                          'enable_risk_assessment']
        
        for option in boolean_options:
            value = config.get(option, True)
            if not isinstance(value, bool):
                logger.error(f"{option} must be a boolean")
                return False
        
        # Validate jurisdictions
        jurisdictions = config.get('jurisdictions', [])
        if not isinstance(jurisdictions, list):
            logger.error("jurisdictions must be a list")
            return False
        
        valid_jurisdictions = ['US', 'EU', 'UK', 'CA', 'AU', 'US-CA', 'US-NY', 'US-TX']
        for jurisdiction in jurisdictions:
            if not any(jurisdiction.startswith(valid) for valid in valid_jurisdictions):
                logger.warning(f"Unknown jurisdiction: {jurisdiction}")
        
        # Validate document types
        document_types = config.get('document_types', [])
        if not isinstance(document_types, list):
            logger.error("document_types must be a list")
            return False
        
        return True
"""Knowledge Engineer Sub-Agent for Master Architect v2.0

This sub-agent specializes in configuring domain knowledge, expertise areas,
regulatory requirements, and knowledge bases for AI agents.
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum

from agents.master_architect.sub_agents.base_sub_agent import BaseSubAgent
from agents.master_architect.models import AgentDesignSpec

logger = logging.getLogger(__name__)


class KnowledgeDomain(str, Enum):
    """Common knowledge domains."""
    TECHNICAL = "technical"
    MEDICAL = "medical"
    LEGAL = "legal"
    FINANCIAL = "financial"
    CREATIVE = "creative"
    EDUCATIONAL = "educational"
    BUSINESS = "business"
    SCIENTIFIC = "scientific"
    CULTURAL = "cultural"
    SOCIAL = "social"


@dataclass
class KnowledgeProfile:
    """Profile of knowledge requirements."""
    primary_domains: List[str]
    specialized_areas: List[str]
    regulatory_frameworks: List[str]
    required_certifications: List[str]
    knowledge_sources: List[str]
    expertise_level: str  # novice, intermediate, expert, specialist
    cultural_contexts: List[str]
    industry_standards: List[str]
    ethical_frameworks: List[str]
    update_frequency: str  # real-time, daily, weekly, monthly


class KnowledgeEngineer(BaseSubAgent):
    """
    Configures comprehensive domain knowledge and expertise requirements
    for AI agents, including regulatory compliance and specialized knowledge.
    """
    
    def __init__(self):
        super().__init__(
            name="knowledge_engineer",
            capabilities=[
                "Domain expertise mapping",
                "Regulatory compliance configuration",
                "Knowledge base design",
                "Certification requirement analysis",
                "Cultural context integration",
                "Industry standard compliance",
                "Ethical framework selection",
                "Knowledge update strategies"
            ]
        )
        
        # Domain-specific knowledge patterns
        self.domain_patterns = {
            KnowledgeDomain.TECHNICAL: {
                "areas": ["software engineering", "system architecture", "DevOps", "cloud computing"],
                "standards": ["ISO 27001", "SOC 2", "GDPR", "OWASP"],
                "sources": ["technical documentation", "API references", "best practices guides"]
            },
            KnowledgeDomain.MEDICAL: {
                "areas": ["diagnostics", "treatment protocols", "drug interactions", "patient care"],
                "standards": ["HIPAA", "FDA regulations", "clinical guidelines", "ICD-10"],
                "sources": ["medical journals", "clinical databases", "research papers"]
            },
            KnowledgeDomain.LEGAL: {
                "areas": ["contract law", "compliance", "litigation", "intellectual property"],
                "standards": ["bar regulations", "court procedures", "legal precedents"],
                "sources": ["case law", "statutes", "legal databases", "regulatory updates"]
            },
            KnowledgeDomain.FINANCIAL: {
                "areas": ["investment analysis", "risk management", "accounting", "taxation"],
                "standards": ["SEC regulations", "GAAP", "Basel III", "MiFID II"],
                "sources": ["market data", "financial reports", "regulatory filings"]
            },
            KnowledgeDomain.CREATIVE: {
                "areas": ["content strategy", "design principles", "storytelling", "brand development"],
                "standards": ["brand guidelines", "content standards", "accessibility"],
                "sources": ["trend reports", "creative portfolios", "industry publications"]
            }
        }
        
        # Regulatory framework mappings
        self.regulatory_mappings = {
            "healthcare": ["HIPAA", "FDA", "EMA", "clinical trial regulations"],
            "finance": ["SEC", "FINRA", "PCI DSS", "anti-money laundering"],
            "data_privacy": ["GDPR", "CCPA", "PIPEDA", "data protection acts"],
            "ai_ethics": ["EU AI Act", "algorithmic accountability", "bias prevention"],
            "education": ["FERPA", "COPPA", "accessibility standards"],
            "government": ["FedRAMP", "security clearance requirements", "FOIA"]
        }
    
    async def process(self, context: Any, goal: str) -> Dict[str, Any]:
        """
        Process knowledge engineering requirements.
        
        Args:
            context: Planning context with discovered requirements
            goal: Specific knowledge configuration goal
            
        Returns:
            Knowledge configuration and recommendations
        """
        logger.info(f"Knowledge engineering for: {goal}")
        
        # Extract domain from context
        domain = self._extract_domain(context, goal)
        
        # Analyze knowledge requirements
        knowledge_profile = await self._analyze_knowledge_requirements(
            domain, context, goal
        )
        
        # Configure knowledge bases
        knowledge_config = await self._configure_knowledge_bases(
            knowledge_profile, context
        )
        
        # Add regulatory compliance
        compliance_config = await self._configure_compliance(
            knowledge_profile, context
        )
        
        # Generate specialized knowledge areas
        specialized_knowledge = await self._generate_specialized_knowledge(
            knowledge_profile, context
        )
        
        # Create knowledge update strategy
        update_strategy = await self._create_update_strategy(
            knowledge_profile, context
        )
        
        return {
            "knowledge_profile": knowledge_profile,
            "knowledge_config": knowledge_config,
            "compliance_config": compliance_config,
            "specialized_knowledge": specialized_knowledge,
            "update_strategy": update_strategy,
            "recommendations": await self._generate_recommendations(
                knowledge_profile, context
            )
        }
    
    def _extract_domain(self, context: Any, goal: str) -> str:
        """Extract primary domain from context and goal."""
        # Check context for explicit domain
        if hasattr(context, 'design_spec') and context.design_spec.domain:
            return context.design_spec.domain
        
        # Analyze goal for domain indicators
        goal_lower = goal.lower()
        for domain in KnowledgeDomain:
            if domain.value in goal_lower:
                return domain.value
        
        # Check for domain keywords
        domain_keywords = {
            "medical": ["health", "patient", "clinical", "diagnosis"],
            "legal": ["law", "contract", "compliance", "litigation"],
            "financial": ["investment", "trading", "banking", "accounting"],
            "technical": ["software", "code", "system", "infrastructure"],
            "creative": ["content", "design", "marketing", "brand"]
        }
        
        for domain, keywords in domain_keywords.items():
            if any(keyword in goal_lower for keyword in keywords):
                return domain
        
        return "general"
    
    async def _analyze_knowledge_requirements(self, 
                                            domain: str,
                                            context: Any,
                                            goal: str) -> KnowledgeProfile:
        """Analyze and determine knowledge requirements."""
        profile = KnowledgeProfile(
            primary_domains=[domain],
            specialized_areas=[],
            regulatory_frameworks=[],
            required_certifications=[],
            knowledge_sources=[],
            expertise_level="intermediate",
            cultural_contexts=[],
            industry_standards=[],
            ethical_frameworks=[],
            update_frequency="daily"
        )
        
        # Add domain-specific knowledge
        if domain in [d.value for d in KnowledgeDomain]:
            domain_info = self.domain_patterns.get(KnowledgeDomain(domain), {})
            profile.specialized_areas.extend(domain_info.get("areas", []))
            profile.industry_standards.extend(domain_info.get("standards", []))
            profile.knowledge_sources.extend(domain_info.get("sources", []))
        
        # Analyze for regulatory requirements
        if "compliance" in goal.lower() or "regulatory" in goal.lower():
            profile.regulatory_frameworks.extend(self._find_regulations(domain, goal))
        
        # Determine expertise level
        if any(term in goal.lower() for term in ["expert", "advanced", "specialist"]):
            profile.expertise_level = "expert"
        elif any(term in goal.lower() for term in ["senior", "professional"]):
            profile.expertise_level = "specialist"
        
        # Add cultural contexts if mentioned
        if hasattr(context, 'discovered_requirements'):
            cultural = context.discovered_requirements.get('cultural_elements', [])
            profile.cultural_contexts.extend(cultural)
        
        # Add ethical frameworks
        if any(term in goal.lower() for term in ["ethical", "responsible", "fair"]):
            profile.ethical_frameworks.extend([
                "AI ethics principles",
                "fairness and bias prevention",
                "transparency requirements"
            ])
        
        # Determine update frequency
        if any(term in goal.lower() for term in ["real-time", "live", "immediate"]):
            profile.update_frequency = "real-time"
        elif any(term in goal.lower() for term in ["current", "latest", "up-to-date"]):
            profile.update_frequency = "daily"
        
        return profile
    
    async def _configure_knowledge_bases(self,
                                       profile: KnowledgeProfile,
                                       context: Any) -> Dict[str, Any]:
        """Configure knowledge base requirements."""
        config = {
            "primary_knowledge_bases": [],
            "specialized_databases": [],
            "reference_materials": [],
            "training_data_requirements": [],
            "knowledge_graph_structure": {},
            "indexing_strategy": "semantic"
        }
        
        # Add domain-specific knowledge bases
        domain_knowledge_bases = {
            "technical": [
                "Technical documentation repository",
                "Stack Overflow integration",
                "GitHub code examples",
                "API documentation index"
            ],
            "medical": [
                "Medical literature database",
                "Drug interaction database",
                "Clinical guidelines repository",
                "Patient care protocols"
            ],
            "legal": [
                "Case law database",
                "Statutory repository",
                "Legal precedent index",
                "Regulatory update feed"
            ],
            "financial": [
                "Market data feeds",
                "Financial statement database",
                "Economic indicators repository",
                "Regulatory filing index"
            ]
        }
        
        for domain in profile.primary_domains:
            if domain in domain_knowledge_bases:
                config["primary_knowledge_bases"].extend(
                    domain_knowledge_bases[domain]
                )
        
        # Add specialized databases
        if profile.specialized_areas:
            config["specialized_databases"] = [
                f"{area} specialist database" 
                for area in profile.specialized_areas[:3]
            ]
        
        # Configure knowledge graph if complex
        if len(profile.specialized_areas) > 5:
            config["knowledge_graph_structure"] = {
                "nodes": ["concepts", "entities", "relationships", "rules"],
                "edges": ["hierarchical", "associative", "causal", "temporal"],
                "indexing": "multi-dimensional"
            }
        
        return config
    
    async def _configure_compliance(self,
                                  profile: KnowledgeProfile,
                                  context: Any) -> Dict[str, Any]:
        """Configure compliance and regulatory requirements."""
        config = {
            "regulatory_frameworks": profile.regulatory_frameworks,
            "compliance_checks": [],
            "audit_requirements": [],
            "data_governance": {},
            "reporting_requirements": []
        }
        
        # Add framework-specific compliance
        for framework in profile.regulatory_frameworks:
            if framework == "GDPR":
                config["compliance_checks"].extend([
                    "Data minimization check",
                    "Consent verification",
                    "Right to erasure compliance"
                ])
                config["data_governance"]["privacy_by_design"] = True
            
            elif framework == "HIPAA":
                config["compliance_checks"].extend([
                    "PHI protection verification",
                    "Access control audit",
                    "Encryption compliance"
                ])
                config["audit_requirements"].append("HIPAA audit trail")
            
            elif framework == "SEC":
                config["compliance_checks"].extend([
                    "Disclosure requirement check",
                    "Insider trading prevention",
                    "Market manipulation detection"
                ])
                config["reporting_requirements"].append("SEC filing compliance")
        
        # Add general compliance features
        if profile.regulatory_frameworks:
            config["data_governance"].update({
                "retention_policies": "framework-compliant",
                "access_controls": "role-based",
                "audit_logging": "comprehensive"
            })
        
        return config
    
    async def _generate_specialized_knowledge(self,
                                            profile: KnowledgeProfile,
                                            context: Any) -> Dict[str, Any]:
        """Generate specialized knowledge configuration."""
        specialized = {
            "domain_expertise": {},
            "technical_knowledge": {},
            "procedural_knowledge": {},
            "contextual_knowledge": {},
            "tacit_knowledge": []
        }
        
        # Domain expertise
        for area in profile.specialized_areas:
            specialized["domain_expertise"][area] = {
                "depth": profile.expertise_level,
                "scope": "comprehensive",
                "update_cycle": profile.update_frequency
            }
        
        # Technical knowledge based on standards
        if profile.industry_standards:
            specialized["technical_knowledge"] = {
                standard: {
                    "version": "latest",
                    "compliance_level": "full",
                    "monitoring": "automated"
                }
                for standard in profile.industry_standards[:5]
            }
        
        # Procedural knowledge
        if profile.expertise_level in ["expert", "specialist"]:
            specialized["procedural_knowledge"] = {
                "best_practices": f"{profile.primary_domains[0]} best practices",
                "methodologies": f"Industry-standard {profile.primary_domains[0]} methodologies",
                "workflows": "Optimized professional workflows"
            }
        
        # Contextual knowledge
        if profile.cultural_contexts:
            specialized["contextual_knowledge"] = {
                "cultural_awareness": profile.cultural_contexts,
                "regional_variations": "Supported",
                "localization": "Context-aware"
            }
        
        # Tacit knowledge for expert level
        if profile.expertise_level == "expert":
            specialized["tacit_knowledge"] = [
                "Pattern recognition from experience",
                "Intuitive problem-solving approaches",
                "Unwritten industry knowledge",
                "Professional judgment heuristics"
            ]
        
        return specialized
    
    async def _create_update_strategy(self,
                                    profile: KnowledgeProfile,
                                    context: Any) -> Dict[str, Any]:
        """Create knowledge update and maintenance strategy."""
        strategy = {
            "update_frequency": profile.update_frequency,
            "update_sources": [],
            "validation_process": {},
            "version_control": {},
            "quality_assurance": {}
        }
        
        # Configure update sources
        update_source_mapping = {
            "real-time": [
                "Live data feeds",
                "Streaming APIs",
                "WebSocket connections",
                "Event-driven updates"
            ],
            "daily": [
                "Daily digest services",
                "Scheduled API pulls",
                "News aggregation",
                "Database synchronization"
            ],
            "weekly": [
                "Weekly reports",
                "Batch updates",
                "Curated content reviews"
            ]
        }
        
        strategy["update_sources"] = update_source_mapping.get(
            profile.update_frequency, 
            ["Manual updates"]
        )
        
        # Validation process
        strategy["validation_process"] = {
            "automated_checks": [
                "Source verification",
                "Fact checking",
                "Consistency validation"
            ],
            "manual_review": profile.expertise_level == "expert",
            "peer_validation": len(profile.regulatory_frameworks) > 0
        }
        
        # Version control for knowledge
        strategy["version_control"] = {
            "versioning_scheme": "semantic",
            "change_tracking": "comprehensive",
            "rollback_capability": True,
            "audit_trail": len(profile.regulatory_frameworks) > 0
        }
        
        # Quality assurance
        strategy["quality_assurance"] = {
            "accuracy_threshold": 0.95 if profile.expertise_level == "expert" else 0.9,
            "completeness_checks": True,
            "bias_detection": True,
            "continuous_improvement": True
        }
        
        return strategy
    
    async def _generate_recommendations(self,
                                      profile: KnowledgeProfile,
                                      context: Any) -> List[str]:
        """Generate knowledge engineering recommendations."""
        recommendations = []
        
        # Expertise level recommendations
        if profile.expertise_level == "expert":
            recommendations.append(
                "Consider implementing peer review processes for knowledge validation"
            )
            recommendations.append(
                "Enable advanced reasoning capabilities for nuanced decision-making"
            )
        
        # Regulatory recommendations
        if len(profile.regulatory_frameworks) > 2:
            recommendations.append(
                "Implement automated compliance monitoring across all frameworks"
            )
            recommendations.append(
                "Consider a dedicated compliance officer role or module"
            )
        
        # Knowledge source recommendations
        if len(profile.knowledge_sources) < 3:
            recommendations.append(
                "Expand knowledge sources for more comprehensive coverage"
            )
        
        # Update frequency recommendations
        if profile.update_frequency == "real-time" and len(profile.specialized_areas) > 5:
            recommendations.append(
                "Consider implementing intelligent caching for performance optimization"
            )
        
        # Cultural context recommendations
        if profile.cultural_contexts:
            recommendations.append(
                "Implement cultural sensitivity training in the knowledge base"
            )
        
        # Ethical framework recommendations
        if not profile.ethical_frameworks and profile.primary_domains[0] in ["medical", "legal", "financial"]:
            recommendations.append(
                "Add ethical decision-making frameworks for sensitive domain"
            )
        
        return recommendations
    
    def _find_regulations(self, domain: str, goal: str) -> List[str]:
        """Find applicable regulations based on domain and goal."""
        regulations = []
        
        # Check domain-specific regulations
        for reg_domain, reg_list in self.regulatory_mappings.items():
            if reg_domain in domain or reg_domain in goal.lower():
                regulations.extend(reg_list)
        
        # Check for specific regulation mentions
        known_regulations = [
            "GDPR", "HIPAA", "SEC", "FDA", "CCPA", "SOC 2", 
            "ISO 27001", "PCI DSS", "FERPA", "COPPA"
        ]
        
        for reg in known_regulations:
            if reg.lower() in goal.lower():
                regulations.append(reg)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_regulations = []
        for reg in regulations:
            if reg not in seen:
                seen.add(reg)
                unique_regulations.append(reg)
        
        return unique_regulations[:5]  # Limit to top 5
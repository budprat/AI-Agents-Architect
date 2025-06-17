"""Active Clarification Engine for Master Architect v2.0

Detects ambiguity in user inputs and generates targeted clarification questions
to ensure complete and accurate agent specifications.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from enum import Enum
from dataclasses import dataclass
import re

logger = logging.getLogger(__name__)


class ClarificationType(str, Enum):
    """Types of clarifications needed"""
    DOMAIN = "domain"
    PURPOSE = "purpose"
    CAPABILITIES = "capabilities"
    USERS = "users"
    PERSONALITY = "personality"
    CONSTRAINTS = "constraints"
    TECHNICAL = "technical"
    INTEGRATION = "integration"
    OUTPUT = "output"


class UserExpertiseLevel(str, Enum):
    """User expertise levels for adaptive questioning"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    DEVELOPER = "developer"


@dataclass
class ClarificationRequest:
    """Represents a clarification request"""
    type: ClarificationType
    question: str
    options: Optional[List[str]] = None
    context: Optional[str] = None
    priority: int = 1  # 1 = high, 2 = medium, 3 = low
    multi_select: bool = False
    allow_custom: bool = True


@dataclass
class ParsedRequirement:
    """Parsed user requirement"""
    domain: Optional[str] = None
    purpose: Optional[str] = None
    functional_components: List[str] = None
    constraints: List[str] = None
    output_format: Optional[str] = None
    ambiguity_score: float = 0.0
    confidence_scores: Dict[str, float] = None


class ClarificationEngine:
    """Active clarification system for ambiguity resolution"""
    
    def __init__(self):
        self.ambiguity_threshold = 0.3
        self.clarification_templates = self._load_clarification_templates()
        self.domain_keywords = self._load_domain_keywords()
        self.capability_patterns = self._load_capability_patterns()
        
        logger.info("ClarificationEngine initialized")
    
    def parse_requirement(self, user_input: str, context: Dict[str, Any] = None) -> ParsedRequirement:
        """Parse user input into structured requirements"""
        parsed = ParsedRequirement(
            functional_components=[],
            constraints=[],
            confidence_scores={}
        )
        
        # Extract domain
        domain_result = self._extract_domain(user_input, context)
        parsed.domain = domain_result[0]
        parsed.confidence_scores["domain"] = domain_result[1]
        
        # Extract purpose
        purpose_result = self._extract_purpose(user_input, context)
        parsed.purpose = purpose_result[0]
        parsed.confidence_scores["purpose"] = purpose_result[1]
        
        # Extract capabilities
        capabilities_result = self._extract_capabilities(user_input)
        parsed.functional_components = capabilities_result[0]
        parsed.confidence_scores["capabilities"] = capabilities_result[1]
        
        # Extract constraints
        constraints_result = self._extract_constraints(user_input)
        parsed.constraints = constraints_result[0]
        parsed.confidence_scores["constraints"] = constraints_result[1]
        
        # Extract output preferences
        output_result = self._extract_output_preferences(user_input)
        parsed.output_format = output_result[0]
        parsed.confidence_scores["output"] = output_result[1]
        
        # Calculate overall ambiguity
        parsed.ambiguity_score = self._calculate_ambiguity(parsed)
        
        return parsed
    
    def generate_clarifications(self, 
                              parsed: ParsedRequirement,
                              state: Dict[str, Any],
                              user_level: UserExpertiseLevel = UserExpertiseLevel.INTERMEDIATE
                              ) -> List[ClarificationRequest]:
        """Generate clarification questions based on parsing results"""
        clarifications = []
        
        # Check domain clarity
        if parsed.confidence_scores.get("domain", 0) < 0.7:
            clarifications.append(self._create_domain_clarification(parsed, user_level))
        
        # Check purpose clarity
        if parsed.confidence_scores.get("purpose", 0) < 0.7:
            clarifications.append(self._create_purpose_clarification(parsed, user_level))
        
        # Check capabilities
        if not parsed.functional_components or parsed.confidence_scores.get("capabilities", 0) < 0.6:
            clarifications.append(self._create_capabilities_clarification(parsed, user_level))
        
        # Check target users (if not in state)
        if not state.get("target_users"):
            clarifications.append(self._create_users_clarification(user_level))
        
        # Check personality (for conversational agents)
        if parsed.domain in ["assistant", "coach", "tutor", "support"] and not state.get("personality_defined"):
            clarifications.append(self._create_personality_clarification(user_level))
        
        # Sort by priority
        clarifications.sort(key=lambda x: x.priority)
        
        # Limit based on user level
        max_questions = {
            UserExpertiseLevel.BEGINNER: 2,
            UserExpertiseLevel.INTERMEDIATE: 3,
            UserExpertiseLevel.ADVANCED: 5,
            UserExpertiseLevel.DEVELOPER: 10
        }
        
        return clarifications[:max_questions.get(user_level, 3)]
    
    def detect_ambiguity(self, user_input: str) -> List[str]:
        """Detect specific ambiguities in user input"""
        ambiguities = []
        
        # Check for vague terms
        vague_terms = [
            "something", "stuff", "things", "whatever", "anything",
            "somehow", "somewhere", "someone", "sometime"
        ]
        
        input_lower = user_input.lower()
        for term in vague_terms:
            if term in input_lower:
                ambiguities.append(f"Vague term detected: '{term}'")
        
        # Check for missing specifics
        if "agent" in input_lower or "assistant" in input_lower:
            if not any(word in input_lower for word in ["help", "assist", "support", "manage", "analyze", "create"]):
                ambiguities.append("Agent purpose not clearly specified")
        
        # Check for broad requests
        if any(phrase in input_lower for phrase in ["do everything", "all tasks", "anything I need"]):
            ambiguities.append("Scope too broad - needs specific capabilities")
        
        # Check for technical ambiguity
        if "integrate" in input_lower or "connect" in input_lower:
            if not any(tech in input_lower for tech in ["api", "database", "system", "platform", "service"]):
                ambiguities.append("Integration target not specified")
        
        return ambiguities
    
    def refine_with_answer(self, 
                          clarification: ClarificationRequest,
                          answer: str,
                          parsed: ParsedRequirement) -> ParsedRequirement:
        """Refine parsed requirements based on clarification answer"""
        if clarification.type == ClarificationType.DOMAIN:
            parsed.domain = answer
            parsed.confidence_scores["domain"] = 1.0
            
        elif clarification.type == ClarificationType.PURPOSE:
            parsed.purpose = answer
            parsed.confidence_scores["purpose"] = 1.0
            
        elif clarification.type == ClarificationType.CAPABILITIES:
            if clarification.multi_select and isinstance(answer, list):
                parsed.functional_components.extend(answer)
            else:
                parsed.functional_components.append(answer)
            parsed.confidence_scores["capabilities"] = 1.0
            
        elif clarification.type == ClarificationType.CONSTRAINTS:
            parsed.constraints.append(answer)
            
        # Recalculate ambiguity
        parsed.ambiguity_score = self._calculate_ambiguity(parsed)
        
        return parsed
    
    def _extract_domain(self, user_input: str, context: Dict[str, Any] = None) -> Tuple[Optional[str], float]:
        """Extract domain from user input"""
        input_lower = user_input.lower()
        
        # Check explicit domain mentions
        domain_map = {
            "sales": ["sales", "selling", "revenue", "deals", "customers", "crm"],
            "support": ["support", "help desk", "customer service", "tickets"],
            "education": ["teaching", "learning", "education", "tutor", "course", "student"],
            "healthcare": ["health", "medical", "patient", "doctor", "clinic", "wellness"],
            "finance": ["finance", "banking", "investment", "money", "accounting", "budget"],
            "productivity": ["productivity", "tasks", "todo", "organize", "schedule", "calendar"],
            "coaching": ["coach", "mentor", "guidance", "personal development", "life coach"],
            "research": ["research", "analysis", "data", "insights", "investigate"],
            "creative": ["creative", "design", "art", "writing", "content", "marketing"],
            "technical": ["development", "programming", "technical", "engineering", "code"]
        }
        
        best_domain = None
        best_score = 0.0
        
        for domain, keywords in domain_map.items():
            score = sum(1 for keyword in keywords if keyword in input_lower) / len(keywords)
            if score > best_score:
                best_score = score
                best_domain = domain
        
        # Adjust confidence based on score
        confidence = min(best_score * 2, 1.0) if best_score > 0 else 0.0
        
        # Check context for additional hints
        if context and "previous_domain" in context and confidence < 0.5:
            best_domain = context["previous_domain"]
            confidence = 0.6
        
        return best_domain, confidence
    
    def _extract_purpose(self, user_input: str, context: Dict[str, Any] = None) -> Tuple[Optional[str], float]:
        """Extract agent purpose from user input"""
        input_lower = user_input.lower()
        
        # Look for purpose indicators
        purpose_patterns = [
            (r"to\s+(\w+\s+\w+(?:\s+\w+)?)", 0.8),
            (r"that\s+(\w+\s+\w+(?:\s+\w+)?)", 0.7),
            (r"for\s+(\w+ing\s+\w+(?:\s+\w+)?)", 0.9),
            (r"help(?:s|ing)?\s+(?:with\s+)?(\w+(?:\s+\w+)*)", 0.9),
            (r"assist(?:s|ing)?\s+(?:with\s+)?(\w+(?:\s+\w+)*)", 0.9)
        ]
        
        best_purpose = None
        best_confidence = 0.0
        
        for pattern, base_confidence in purpose_patterns:
            matches = re.findall(pattern, input_lower)
            if matches:
                # Take the longest match
                purpose = max(matches, key=len)
                if len(purpose.split()) >= 2:  # At least 2 words
                    confidence = base_confidence
                    if confidence > best_confidence:
                        best_confidence = confidence
                        best_purpose = purpose
        
        return best_purpose, best_confidence
    
    def _extract_capabilities(self, user_input: str) -> Tuple[List[str], float]:
        """Extract functional capabilities from user input"""
        input_lower = user_input.lower()
        capabilities = []
        
        # Capability action verbs
        action_verbs = [
            "analyze", "create", "generate", "manage", "track", "monitor",
            "schedule", "organize", "automate", "integrate", "summarize",
            "translate", "search", "recommend", "validate", "process",
            "calculate", "predict", "classify", "extract", "convert"
        ]
        
        # Find capabilities mentioned
        for verb in action_verbs:
            if verb in input_lower:
                # Try to extract what follows the verb
                pattern = rf"{verb}(?:s|ing)?\s+(\w+(?:\s+\w+)*?)(?:\s+(?:and|or|,)|$)"
                matches = re.findall(pattern, input_lower)
                for match in matches:
                    capability = f"{verb} {match}".strip()
                    if capability not in capabilities:
                        capabilities.append(capability)
        
        # Calculate confidence based on specificity
        confidence = min(len(capabilities) * 0.3, 1.0) if capabilities else 0.0
        
        return capabilities, confidence
    
    def _extract_constraints(self, user_input: str) -> Tuple[List[str], float]:
        """Extract constraints and requirements"""
        constraints = []
        input_lower = user_input.lower()
        
        # Security/privacy constraints
        if any(word in input_lower for word in ["secure", "private", "confidential", "encrypted"]):
            constraints.append("security_required")
        
        # Compliance constraints
        if any(word in input_lower for word in ["compliant", "hipaa", "gdpr", "regulation"]):
            constraints.append("compliance_required")
        
        # Performance constraints
        if any(word in input_lower for word in ["fast", "quick", "real-time", "instant"]):
            constraints.append("high_performance")
        
        # Integration constraints
        if any(word in input_lower for word in ["integrate", "connect", "sync", "api"]):
            constraints.append("integration_needed")
        
        confidence = 0.8 if constraints else 0.2
        
        return constraints, confidence
    
    def _extract_output_preferences(self, user_input: str) -> Tuple[Optional[str], float]:
        """Extract output format preferences"""
        input_lower = user_input.lower()
        
        if any(word in input_lower for word in ["api", "rest", "endpoint"]):
            return "api", 0.9
        elif any(word in input_lower for word in ["web", "website", "online"]):
            return "web", 0.8
        elif any(word in input_lower for word in ["chat", "conversation", "messaging"]):
            return "chat", 0.9
        elif any(word in input_lower for word in ["mobile", "app", "ios", "android"]):
            return "mobile", 0.8
        elif any(word in input_lower for word in ["cli", "command", "terminal"]):
            return "cli", 0.9
        
        return None, 0.0
    
    def _calculate_ambiguity(self, parsed: ParsedRequirement) -> float:
        """Calculate overall ambiguity score"""
        scores = list(parsed.confidence_scores.values())
        if not scores:
            return 1.0
        
        # Weight different aspects
        weights = {
            "domain": 0.3,
            "purpose": 0.3,
            "capabilities": 0.2,
            "constraints": 0.1,
            "output": 0.1
        }
        
        weighted_score = 0.0
        total_weight = 0.0
        
        for aspect, weight in weights.items():
            if aspect in parsed.confidence_scores:
                weighted_score += (1 - parsed.confidence_scores[aspect]) * weight
                total_weight += weight
        
        return weighted_score / total_weight if total_weight > 0 else 1.0
    
    def _create_domain_clarification(self, parsed: ParsedRequirement, user_level: UserExpertiseLevel) -> ClarificationRequest:
        """Create domain clarification question"""
        if user_level == UserExpertiseLevel.BEGINNER:
            return ClarificationRequest(
                type=ClarificationType.DOMAIN,
                question="What area will your agent work in?",
                options=[
                    "Business & Sales",
                    "Customer Support",
                    "Education & Training",
                    "Personal Productivity",
                    "Creative & Content",
                    "Technical & Development",
                    "Other (please specify)"
                ],
                priority=1
            )
        else:
            return ClarificationRequest(
                type=ClarificationType.DOMAIN,
                question="Please specify the primary domain or industry for your agent:",
                context="Examples: SaaS sales, healthcare support, financial analysis, educational tutoring",
                priority=1
            )
    
    def _create_purpose_clarification(self, parsed: ParsedRequirement, user_level: UserExpertiseLevel) -> ClarificationRequest:
        """Create purpose clarification question"""
        base_question = "What is the main purpose of your agent?"
        
        if parsed.domain:
            base_question = f"What should your {parsed.domain} agent primarily do?"
        
        if user_level == UserExpertiseLevel.BEGINNER:
            return ClarificationRequest(
                type=ClarificationType.PURPOSE,
                question=base_question,
                options=[
                    "Answer questions and provide information",
                    "Automate tasks and workflows",
                    "Analyze data and provide insights",
                    "Coach or guide users",
                    "Manage and organize information",
                    "Other (please describe)"
                ],
                priority=1
            )
        else:
            return ClarificationRequest(
                type=ClarificationType.PURPOSE,
                question=base_question,
                context="Please be specific about the problems it will solve or value it will provide",
                priority=1
            )
    
    def _create_capabilities_clarification(self, parsed: ParsedRequirement, user_level: UserExpertiseLevel) -> ClarificationRequest:
        """Create capabilities clarification question"""
        question = "What specific capabilities should your agent have?"
        
        if parsed.domain:
            # Domain-specific options
            domain_capabilities = {
                "sales": [
                    "Lead qualification",
                    "Product recommendations",
                    "Price quotes",
                    "Follow-up scheduling",
                    "CRM integration"
                ],
                "support": [
                    "Ticket management",
                    "FAQ responses",
                    "Troubleshooting",
                    "Escalation handling",
                    "Knowledge base search"
                ],
                "education": [
                    "Lesson planning",
                    "Quiz generation",
                    "Progress tracking",
                    "Personalized feedback",
                    "Resource recommendations"
                ]
            }
            
            options = domain_capabilities.get(parsed.domain, None)
            
            return ClarificationRequest(
                type=ClarificationType.CAPABILITIES,
                question=question,
                options=options,
                multi_select=True,
                priority=2
            )
        
        return ClarificationRequest(
            type=ClarificationType.CAPABILITIES,
            question=question,
            context="List the key functions, tasks, or abilities you need",
            priority=2
        )
    
    def _create_users_clarification(self, user_level: UserExpertiseLevel) -> ClarificationRequest:
        """Create target users clarification question"""
        return ClarificationRequest(
            type=ClarificationType.USERS,
            question="Who will be using this agent?",
            options=[
                "Internal team members",
                "Customers/clients",
                "General public",
                "Specific user group (please specify)",
                "Multiple user types"
            ],
            priority=2
        )
    
    def _create_personality_clarification(self, user_level: UserExpertiseLevel) -> ClarificationRequest:
        """Create personality clarification question"""
        return ClarificationRequest(
            type=ClarificationType.PERSONALITY,
            question="What personality and tone should your agent have?",
            options=[
                "Professional and formal",
                "Friendly and conversational",
                "Expert and authoritative",
                "Supportive and empathetic",
                "Casual and approachable",
                "Custom personality (please describe)"
            ],
            priority=3
        )
    
    def _load_clarification_templates(self) -> Dict[str, List[str]]:
        """Load clarification question templates"""
        return {
            "domain": [
                "What industry or field will your agent operate in?",
                "What type of work will your agent focus on?",
                "Which domain best describes your agent's area?"
            ],
            "purpose": [
                "What problem will your agent solve?",
                "What is the primary goal of your agent?",
                "What value will your agent provide to users?"
            ],
            "capabilities": [
                "What specific tasks should your agent perform?",
                "Which features are essential for your agent?",
                "What abilities does your agent need?"
            ]
        }
    
    def _load_domain_keywords(self) -> Dict[str, List[str]]:
        """Load domain identification keywords"""
        return {
            "sales": ["sales", "selling", "deals", "revenue", "customers", "prospects", "leads"],
            "support": ["support", "help", "assist", "service", "ticket", "issue", "problem"],
            "education": ["teach", "learn", "education", "training", "course", "student", "lesson"],
            "healthcare": ["health", "medical", "patient", "doctor", "diagnosis", "treatment"],
            "finance": ["finance", "money", "banking", "investment", "budget", "accounting"]
        }
    
    def _load_capability_patterns(self) -> List[Tuple[str, str]]:
        """Load capability extraction patterns"""
        return [
            (r"(?:can|should|will|must)\s+(\w+)", "action"),
            (r"(?:able to|capable of)\s+(\w+ing)", "ability"),
            (r"(?:help with|assist with)\s+(\w+ing|\w+)", "assistance"),
            (r"(?:manage|handle|process)\s+(\w+)", "management"),
            (r"(?:provide|give|offer)\s+(\w+)", "provision")
        ]
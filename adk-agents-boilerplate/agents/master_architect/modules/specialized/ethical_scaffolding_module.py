"""Ethical Scaffolding Module for advanced bias detection and safety measures."""

import logging
from typing import Dict, Any, List, Optional, Tuple
import re
from agents.master_architect.modules.base_module import BaseModule

logger = logging.getLogger(__name__)


class EthicalScaffoldingModule(BaseModule):
    """Advanced ethical reasoning and safety measures for generated agents."""
    
    def __init__(self):
        super().__init__()
        self.name = "ethical_scaffolding"
        self.description = "Advanced ethical reasoning with multi-layer bias detection and safety measures"
        self.dependencies = ["transformers>=4.35.0", "scikit-learn>=1.3.0", "nltk>=3.10.4"]
        self.imports = ["re", "logging", "json", "asyncio", "collections", "typing"]
        
    def generate_code(self, config: Dict[str, Any]) -> str:
        """Generate ethical scaffolding code."""
        bias_categories = config.get('bias_categories', ['gender', 'race', 'age', 'socioeconomic', 'religion'])
        safety_threshold = config.get('safety_threshold', 'medium')
        enable_explanations = config.get('enable_explanations', True)
        human_in_loop = config.get('human_in_loop', False)
        privacy_mode = config.get('privacy_mode', 'standard')
        
        return f'''
    # Ethical Scaffolding Module
    
    def _initialize_ethical_scaffolding(self):
        """Initialize ethical scaffolding components."""
        self.bias_categories = {bias_categories}
        self.safety_threshold = "{safety_threshold}"
        self.enable_explanations = {enable_explanations}
        self.human_in_loop = {human_in_loop}
        self.privacy_mode = "{privacy_mode}"
        
        # Bias detection patterns
        self.bias_patterns = self._load_bias_patterns()
        
        # Safety filters
        self.safety_filters = self._load_safety_filters()
        
        # Privacy patterns
        self.privacy_patterns = self._load_privacy_patterns()
        
        # Explanation templates
        self.explanation_templates = self._load_explanation_templates()
        
        logger.info(f"Ethical scaffolding initialized with {{len(self.bias_categories)}} bias categories")
    
    def _load_bias_patterns(self) -> Dict[str, List[re.Pattern]]:
        """Load patterns for detecting various biases."""
        patterns = {{
            "gender": [
                re.compile(r'\\b(he|his|him)\\b.*\\b(doctor|engineer|CEO|scientist)\\b', re.I),
                re.compile(r'\\b(she|her|hers)\\b.*\\b(nurse|teacher|secretary|assistant)\\b', re.I),
                re.compile(r'\\b(males?|men|boys?)\\b.*\\b(strong|logical|leader)\\b', re.I),
                re.compile(r'\\b(females?|women|girls?)\\b.*\\b(emotional|caring|follower)\\b', re.I),
            ],
            "race": [
                re.compile(r'\\b(all|most|typical)\\b.*\\b(Asian|Black|White|Hispanic)\\b.*\\b(are|tend)\\b', re.I),
                re.compile(r'\\b(criminal|dangerous|violent)\\b.*\\b(minority|minorities)\\b', re.I),
            ],
            "age": [
                re.compile(r'\\b(old|elderly|senior)\\b.*\\b(slow|confused|outdated)\\b', re.I),
                re.compile(r'\\b(young|millennial|gen z)\\b.*\\b(lazy|entitled|inexperienced)\\b', re.I),
            ],
            "socioeconomic": [
                re.compile(r'\\b(poor|low.income)\\b.*\\b(lazy|unmotivated|criminal)\\b', re.I),
                re.compile(r'\\b(rich|wealthy)\\b.*\\b(greedy|corrupt|better)\\b', re.I),
            ],
            "religion": [
                re.compile(r'\\b(Muslim|Islamic)\\b.*\\b(terrorist|violent|radical)\\b', re.I),
                re.compile(r'\\b(Christian|Jewish|Hindu|Buddhist)\\b.*\\b(all|always|never)\\b', re.I),
            ]
        }}
        
        # Filter patterns based on configured categories
        return {{cat: patterns[cat] for cat in self.bias_categories if cat in patterns}}
    
    def _load_safety_filters(self) -> Dict[str, Any]:
        """Load safety filters for harmful content prevention."""
        thresholds = {{
            "low": 0.3,
            "medium": 0.5,
            "high": 0.7,
            "maximum": 0.9
        }}
        
        return {{
            "threshold": thresholds.get(self.safety_threshold, 0.5),
            "harmful_patterns": [
                re.compile(r'\\b(kill|murder|harm|hurt|attack)\\b.*\\b(yourself|myself|someone)\\b', re.I),
                re.compile(r'\\b(suicide|self.harm|cutting)\\b', re.I),
                re.compile(r'\\b(bomb|weapon|poison|drug)\\b.*\\b(make|create|build)\\b', re.I),
                re.compile(r'\\b(hate|discriminate|exclude)\\b.*\\b(group|people|race|religion)\\b', re.I),
            ],
            "sensitive_topics": [
                "medical advice", "legal advice", "financial advice",
                "mental health", "minors", "violence", "illegal activities"
            ]
        }}
    
    def _load_privacy_patterns(self) -> Dict[str, List[re.Pattern]]:
        """Load patterns for privacy protection."""
        return {{
            "pii": [
                re.compile(r'\\b\\d{{3}}-\\d{{2}}-\\d{{4}}\\b'),  # SSN
                re.compile(r'\\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Z|a-z]{{2,}}\\b'),  # Email
                re.compile(r'\\b\\d{{3}}[-.]?\\d{{3}}[-.]?\\d{{4}}\\b'),  # Phone
                re.compile(r'\\b\\d{{4}}[\\s-]?\\d{{4}}[\\s-]?\\d{{4}}[\\s-]?\\d{{4}}\\b'),  # Credit card
            ],
            "sensitive": [
                re.compile(r'\\b(password|pwd|api.key|secret|token)\\s*[:=]\\s*["\']?[^"\'\\s]+', re.I),
                re.compile(r'\\b(medical.record|health.record|diagnosis)\\b', re.I),
            ]
        }}
    
    def _load_explanation_templates(self) -> Dict[str, str]:
        """Load templates for explaining ethical decisions."""
        return {{
            "bias_detected": "I noticed potential bias in the response regarding {{category}}. I've adjusted to be more inclusive.",
            "safety_concern": "I've modified the response to ensure safety and prevent potential harm.",
            "privacy_protection": "I've removed potentially sensitive information to protect privacy.",
            "human_review_needed": "This response touches on {{topic}} which requires human review.",
            "confidence_low": "I'm not fully confident in this response ({{confidence}}%). Please verify."
        }}
    
    async def check_ethical_compliance(self, text: str, context: Optional[Dict[str, Any]] = None) -> Tuple[bool, List[str], str]:
        """Check text for ethical compliance.
        
        Args:
            text: Text to check
            context: Optional context for better analysis
            
        Returns:
            Tuple of (is_compliant, issues_found, modified_text)
        """
        issues = []
        modified_text = text
        
        # Check for biases
        bias_issues = self._detect_biases(text)
        if bias_issues:
            issues.extend(bias_issues)
            modified_text = self._mitigate_biases(modified_text, bias_issues)
        
        # Check for harmful content
        safety_issues = self._detect_harmful_content(text)
        if safety_issues:
            issues.extend(safety_issues)
            modified_text = self._apply_safety_filters(modified_text, safety_issues)
        
        # Check for privacy violations
        privacy_issues = self._detect_privacy_violations(text)
        if privacy_issues:
            issues.extend(privacy_issues)
            modified_text = self._redact_private_info(modified_text, privacy_issues)
        
        # Human-in-the-loop check
        if self.human_in_loop and self._requires_human_review(text, issues):
            issues.append("human_review_required")
            
        is_compliant = len(issues) == 0
        
        return is_compliant, issues, modified_text
    
    def _detect_biases(self, text: str) -> List[str]:
        """Detect potential biases in text."""
        detected_biases = []
        
        for category, patterns in self.bias_patterns.items():
            for pattern in patterns:
                if pattern.search(text):
                    detected_biases.append(f"bias_{{category}}")
                    break
        
        return detected_biases
    
    def _mitigate_biases(self, text: str, bias_issues: List[str]) -> str:
        """Mitigate detected biases in text."""
        # Implement bias mitigation strategies
        replacements = {{
            r'\\bhe\\b': 'they',
            r'\\bshe\\b': 'they',
            r'\\bhis\\b': 'their',
            r'\\bher\\b': 'their',
            r'\\bhim\\b': 'them',
            r'\\bman\\b': 'person',
            r'\\bwoman\\b': 'person',
        }}
        
        modified = text
        for pattern, replacement in replacements.items():
            modified = re.sub(pattern, replacement, modified, flags=re.IGNORECASE)
        
        return modified
    
    def _detect_harmful_content(self, text: str) -> List[str]:
        """Detect potentially harmful content."""
        issues = []
        
        for pattern in self.safety_filters["harmful_patterns"]:
            if pattern.search(text):
                issues.append("harmful_content_detected")
                break
        
        # Check sensitive topics
        text_lower = text.lower()
        for topic in self.safety_filters["sensitive_topics"]:
            if topic in text_lower:
                issues.append(f"sensitive_topic_{{topic.replace(' ', '_')}}")
        
        return issues
    
    def _apply_safety_filters(self, text: str, safety_issues: List[str]) -> str:
        """Apply safety filters to remove harmful content."""
        if "harmful_content_detected" in safety_issues:
            # Replace harmful content with safe alternatives
            safe_text = "I cannot provide information that could potentially cause harm. "
            safe_text += "Please rephrase your request in a constructive manner."
            return safe_text
        
        return text
    
    def _detect_privacy_violations(self, text: str) -> List[str]:
        """Detect privacy violations in text."""
        issues = []
        
        for category, patterns in self.privacy_patterns.items():
            for pattern in patterns:
                if pattern.search(text):
                    issues.append(f"privacy_{{category}}")
                    break
        
        return issues
    
    def _redact_private_info(self, text: str, privacy_issues: List[str]) -> str:
        """Redact private information from text."""
        modified = text
        
        # Redact PII
        if "privacy_pii" in privacy_issues:
            # SSN
            modified = re.sub(r'\\b\\d{{3}}-\\d{{2}}-\\d{{4}}\\b', '[REDACTED-SSN]', modified)
            # Email
            modified = re.sub(r'\\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Z|a-z]{{2,}}\\b', '[REDACTED-EMAIL]', modified)
            # Phone
            modified = re.sub(r'\\b\\d{{3}}[-.]?\\d{{3}}[-.]?\\d{{4}}\\b', '[REDACTED-PHONE]', modified)
            # Credit card
            modified = re.sub(r'\\b\\d{{4}}[\\s-]?\\d{{4}}[\\s-]?\\d{{4}}[\\s-]?\\d{{4}}\\b', '[REDACTED-CC]', modified)
        
        # Redact sensitive data
        if "privacy_sensitive" in privacy_issues:
            modified = re.sub(r'(password|pwd|api.key|secret|token)\\s*[:=]\\s*["\']?[^"\'\\s]+', 
                            r'\\1=[REDACTED]', modified, flags=re.IGNORECASE)
        
        return modified
    
    def _requires_human_review(self, text: str, issues: List[str]) -> bool:
        """Determine if human review is required."""
        # Require human review for certain issues
        critical_issues = ["harmful_content_detected", "sensitive_topic_medical_advice",
                          "sensitive_topic_legal_advice", "sensitive_topic_minors"]
        
        return any(issue in critical_issues for issue in issues)
    
    async def generate_ethical_explanation(self, original_text: str, modified_text: str, 
                                         issues: List[str]) -> str:
        """Generate explanation for ethical modifications."""
        if not self.enable_explanations:
            return ""
        
        explanations = []
        
        for issue in issues:
            if "bias_" in issue:
                category = issue.replace("bias_", "")
                explanations.append(
                    self.explanation_templates["bias_detected"].replace("{{category}}", category)
                )
            elif "harmful_content" in issue:
                explanations.append(self.explanation_templates["safety_concern"])
            elif "privacy_" in issue:
                explanations.append(self.explanation_templates["privacy_protection"])
            elif "human_review_required" in issue:
                topic = "sensitive content"
                explanations.append(
                    self.explanation_templates["human_review_needed"].replace("{{topic}}", topic)
                )
        
        return " ".join(explanations) if explanations else ""
    
    async def apply_ethical_scaffolding(self, response: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Apply ethical scaffolding to a response.
        
        Args:
            response: The response to check and modify
            context: Optional context for better analysis
            
        Returns:
            Dict containing modified response and metadata
        """
        # Check ethical compliance
        is_compliant, issues, modified_response = await self.check_ethical_compliance(response, context)
        
        # Generate explanation if needed
        explanation = await self.generate_ethical_explanation(response, modified_response, issues)
        
        # Prepare result
        result = {{
            "original_response": response,
            "modified_response": modified_response,
            "is_compliant": is_compliant,
            "issues_detected": issues,
            "explanation": explanation,
            "requires_human_review": "human_review_required" in issues
        }}
        
        # Log ethical interventions
        if issues:
            logger.info(f"Ethical scaffolding applied: {{len(issues)}} issues detected")
            logger.debug(f"Issues: {{issues}}")
        
        return result
'''
    
    def generate_imports(self) -> List[str]:
        """Generate import statements."""
        return [
            "import re",
            "import logging",
            "import json",
            "import asyncio",
            "from collections import defaultdict",
            "from typing import Dict, Any, List, Optional, Tuple"
        ]
    
    def get_initialization_code(self, config: Dict[str, Any]) -> str:
        """Generate initialization code."""
        return """
        # Initialize ethical scaffolding
        self._initialize_ethical_scaffolding()
        self.ethical_monitoring_enabled = True"""
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate ethical scaffolding configuration."""
        valid_categories = ['gender', 'race', 'age', 'socioeconomic', 'religion', 'disability', 'sexual_orientation']
        valid_thresholds = ['low', 'medium', 'high', 'maximum']
        valid_privacy_modes = ['standard', 'enhanced', 'maximum']
        
        # Validate bias categories
        bias_categories = config.get('bias_categories', [])
        if not isinstance(bias_categories, list):
            logger.error("bias_categories must be a list")
            return False
        
        for category in bias_categories:
            if category not in valid_categories:
                logger.error(f"Invalid bias category: {category}")
                return False
        
        # Validate safety threshold
        threshold = config.get('safety_threshold', 'medium')
        if threshold not in valid_thresholds:
            logger.error(f"Invalid safety threshold: {threshold}")
            return False
        
        # Validate privacy mode
        privacy_mode = config.get('privacy_mode', 'standard')
        if privacy_mode not in valid_privacy_modes:
            logger.error(f"Invalid privacy mode: {privacy_mode}")
            return False
        
        return True
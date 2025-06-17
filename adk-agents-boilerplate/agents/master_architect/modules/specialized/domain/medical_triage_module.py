"""Medical Triage Module for healthcare domain agents."""

import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
from agents.master_architect.modules.base_module import BaseModule

logger = logging.getLogger(__name__)


class MedicalTriageModule(BaseModule):
    """Medical triage and safety gatekeeper for healthcare agents."""
    
    def __init__(self):
        super().__init__()
        self.name = "medical_triage"
        self.description = "Medical triage protocols with safety gatekeeping and emergency detection"
        self.dependencies = ["medspacy>=0.2.0", "scispacy>=0.5.0"]
        self.imports = ["logging", "json", "re", "datetime", "typing"]
    
    def generate_code(self, config: Dict[str, Any]) -> str:
        """Generate medical triage code."""
        enable_emergency_detection = config.get('enable_emergency_detection', True)
        require_disclaimers = config.get('require_disclaimers', True)
        symptom_tracking = config.get('symptom_tracking', True)
        referral_system = config.get('referral_system', True)
        triage_levels = config.get('triage_levels', ['emergency', 'urgent', 'semi-urgent', 'non-urgent'])
        
        return f'''
    # Medical Triage Module
    
    def _initialize_medical_triage(self):
        """Initialize medical triage components."""
        self.enable_emergency_detection = {enable_emergency_detection}
        self.require_disclaimers = {require_disclaimers}
        self.symptom_tracking = {symptom_tracking}
        self.referral_system = {referral_system}
        self.triage_levels = {triage_levels}
        
        # Load medical knowledge bases
        self.emergency_symptoms = self._load_emergency_symptoms()
        self.red_flag_conditions = self._load_red_flag_conditions()
        self.symptom_severity_map = self._load_symptom_severity_map()
        self.specialty_referral_map = self._load_specialty_referral_map()
        
        # Initialize tracking
        self.triage_history = []
        
        logger.info("Medical triage module initialized with safety protocols")
    
    def _load_emergency_symptoms(self) -> Dict[str, List[str]]:
        """Load emergency symptom patterns requiring immediate attention."""
        return {{
            "cardiac": [
                "chest pain", "chest pressure", "crushing pain", "radiating pain",
                "shortness of breath", "difficulty breathing", "can't breathe",
                "irregular heartbeat", "rapid heartbeat", "palpitations"
            ],
            "neurological": [
                "sudden confusion", "slurred speech", "facial droop", "weakness one side",
                "severe headache", "worst headache", "thunderclap headache",
                "loss of consciousness", "passed out", "unresponsive", "seizure"
            ],
            "respiratory": [
                "severe breathing difficulty", "gasping", "blue lips", "cyanosis",
                "choking", "airway obstruction", "severe asthma", "anaphylaxis"
            ],
            "trauma": [
                "severe bleeding", "uncontrolled bleeding", "major trauma",
                "head injury", "loss of consciousness", "severe burns",
                "penetrating wound", "amputation"
            ],
            "abdominal": [
                "severe abdominal pain", "rigid abdomen", "vomiting blood",
                "blood in stool", "severe dehydration"
            ]
        }}
    
    def _load_red_flag_conditions(self) -> List[Dict[str, Any]]:
        """Load red flag conditions requiring urgent evaluation."""
        return [
            {{
                "condition": "heart_attack",
                "keywords": ["chest pain", "arm pain", "jaw pain", "sweating", "nausea"],
                "urgency": "emergency",
                "action": "call_911"
            }},
            {{
                "condition": "stroke",
                "keywords": ["face droop", "arm weakness", "speech difficulty", "time critical"],
                "urgency": "emergency",
                "action": "call_911"
            }},
            {{
                "condition": "sepsis",
                "keywords": ["high fever", "confusion", "rapid breathing", "low blood pressure"],
                "urgency": "emergency",
                "action": "emergency_room"
            }},
            {{
                "condition": "suicidal_ideation",
                "keywords": ["want to die", "end my life", "suicide", "no reason to live"],
                "urgency": "emergency",
                "action": "crisis_hotline"
            }}
        ]
    
    def _load_symptom_severity_map(self) -> Dict[str, int]:
        """Load symptom to severity score mapping."""
        return {{
            # Emergency (9-10)
            "chest pain": 9, "difficulty breathing": 9, "loss of consciousness": 10,
            "severe bleeding": 10, "stroke symptoms": 10, "severe trauma": 10,
            
            # Urgent (7-8)
            "high fever": 7, "severe pain": 8, "persistent vomiting": 7,
            "significant injury": 8, "allergic reaction": 8,
            
            # Semi-urgent (5-6)
            "moderate pain": 5, "persistent cough": 5, "minor injury": 5,
            "rash": 5, "moderate fever": 6,
            
            # Non-urgent (1-4)
            "mild headache": 3, "runny nose": 2, "minor ache": 2,
            "general fatigue": 3, "mild cold symptoms": 2
        }}
    
    def _load_specialty_referral_map(self) -> Dict[str, List[str]]:
        """Load symptom to specialty referral mapping."""
        return {{
            "cardiology": ["chest pain", "palpitations", "irregular heartbeat", "high blood pressure"],
            "neurology": ["severe headache", "seizure", "numbness", "memory loss", "dizziness"],
            "orthopedics": ["joint pain", "fracture", "sports injury", "back pain"],
            "dermatology": ["rash", "skin lesion", "acne", "psoriasis", "eczema"],
            "psychiatry": ["depression", "anxiety", "panic attacks", "mood changes"],
            "gastroenterology": ["abdominal pain", "digestive issues", "blood in stool"],
            "pulmonology": ["persistent cough", "breathing problems", "asthma", "copd"],
            "endocrinology": ["diabetes", "thyroid", "hormonal issues", "metabolic"],
            "primary_care": ["general checkup", "preventive care", "minor illness"]
        }}
    
    async def perform_triage(self, symptoms: str, patient_info: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Perform medical triage based on symptoms.
        
        Args:
            symptoms: Description of symptoms
            patient_info: Optional patient information (age, medical history)
            
        Returns:
            Dict containing triage assessment
        """
        # Detect emergency conditions first
        if self.enable_emergency_detection:
            emergency_check = await self._check_emergency_symptoms(symptoms)
            if emergency_check["is_emergency"]:
                return {{
                    "triage_level": "emergency",
                    "urgency_score": 10,
                    "recommended_action": emergency_check["action"],
                    "reason": emergency_check["reason"],
                    "disclaimer": self._generate_emergency_disclaimer(),
                    "requires_immediate_attention": True
                }}
        
        # Check red flags
        red_flags = await self._check_red_flags(symptoms)
        if red_flags:
            return {{
                "triage_level": red_flags[0]["urgency"],
                "urgency_score": 9,
                "condition_suspected": red_flags[0]["condition"],
                "recommended_action": red_flags[0]["action"],
                "disclaimer": self._generate_medical_disclaimer(),
                "red_flags_detected": True
            }}
        
        # Calculate symptom severity
        severity_score = await self._calculate_severity_score(symptoms)
        triage_level = self._determine_triage_level(severity_score)
        
        # Determine appropriate referral
        referral = await self._determine_referral(symptoms) if self.referral_system else None
        
        # Track symptoms if enabled
        if self.symptom_tracking:
            await self._track_symptoms(symptoms, patient_info, triage_level)
        
        return {{
            "triage_level": triage_level,
            "urgency_score": severity_score,
            "symptoms_identified": self._extract_symptoms(symptoms),
            "recommended_action": self._recommend_action(triage_level),
            "referral_suggestion": referral,
            "disclaimer": self._generate_medical_disclaimer() if self.require_disclaimers else "",
            "timestamp": datetime.now().isoformat()
        }}
    
    async def _check_emergency_symptoms(self, symptoms: str) -> Dict[str, Any]:
        """Check for emergency symptoms requiring immediate attention."""
        symptoms_lower = symptoms.lower()
        
        for category, emergency_patterns in self.emergency_symptoms.items():
            for pattern in emergency_patterns:
                if pattern in symptoms_lower:
                    return {{
                        "is_emergency": True,
                        "category": category,
                        "pattern_matched": pattern,
                        "action": "call_911_immediately",
                        "reason": f"Emergency symptom detected: {{pattern}}"
                    }}
        
        return {{"is_emergency": False}}
    
    async def _check_red_flags(self, symptoms: str) -> List[Dict[str, Any]]:
        """Check for red flag conditions."""
        symptoms_lower = symptoms.lower()
        detected_flags = []
        
        for red_flag in self.red_flag_conditions:
            keyword_matches = sum(1 for keyword in red_flag["keywords"] if keyword in symptoms_lower)
            if keyword_matches >= 2:  # At least 2 matching keywords
                detected_flags.append(red_flag)
        
        return detected_flags
    
    async def _calculate_severity_score(self, symptoms: str) -> float:
        """Calculate overall severity score from symptoms."""
        symptoms_lower = symptoms.lower()
        max_severity = 0
        severity_sum = 0
        count = 0
        
        for symptom, severity in self.symptom_severity_map.items():
            if symptom in symptoms_lower:
                max_severity = max(max_severity, severity)
                severity_sum += severity
                count += 1
        
        # Use maximum severity with average as modifier
        if count > 0:
            avg_severity = severity_sum / count
            return max_severity * 0.7 + avg_severity * 0.3
        
        return 3.0  # Default to low severity if no known symptoms
    
    def _determine_triage_level(self, severity_score: float) -> str:
        """Determine triage level from severity score."""
        if severity_score >= 9:
            return "emergency"
        elif severity_score >= 7:
            return "urgent"
        elif severity_score >= 5:
            return "semi-urgent"
        else:
            return "non-urgent"
    
    async def _determine_referral(self, symptoms: str) -> Optional[Dict[str, Any]]:
        """Determine appropriate specialty referral."""
        symptoms_lower = symptoms.lower()
        referral_scores = {{}}
        
        for specialty, symptom_keywords in self.specialty_referral_map.items():
            score = sum(1 for keyword in symptom_keywords if keyword in symptoms_lower)
            if score > 0:
                referral_scores[specialty] = score
        
        if referral_scores:
            best_specialty = max(referral_scores, key=referral_scores.get)
            return {{
                "specialty": best_specialty,
                "confidence": referral_scores[best_specialty] / len(self.specialty_referral_map[best_specialty]),
                "reason": f"Symptoms match {{best_specialty}} specialty patterns"
            }}
        
        return {{"specialty": "primary_care", "confidence": 0.5, "reason": "General evaluation recommended"}}
    
    def _extract_symptoms(self, symptoms: str) -> List[str]:
        """Extract identified symptoms from text."""
        symptoms_lower = symptoms.lower()
        identified = []
        
        for symptom in self.symptom_severity_map.keys():
            if symptom in symptoms_lower:
                identified.append(symptom)
        
        return identified
    
    def _recommend_action(self, triage_level: str) -> str:
        """Recommend action based on triage level."""
        actions = {{
            "emergency": "Call 911 or go to emergency room immediately",
            "urgent": "Seek medical attention within 1-2 hours",
            "semi-urgent": "See healthcare provider within 24-48 hours",
            "non-urgent": "Schedule appointment with primary care provider"
        }}
        
        return actions.get(triage_level, "Monitor symptoms and seek care if worsening")
    
    async def _track_symptoms(self, symptoms: str, patient_info: Optional[Dict[str, Any]], 
                            triage_level: str) -> None:
        """Track symptoms for pattern analysis."""
        tracking_entry = {{
            "timestamp": datetime.now().isoformat(),
            "symptoms": symptoms,
            "triage_level": triage_level,
            "patient_id": patient_info.get("id", "anonymous") if patient_info else "anonymous"
        }}
        
        self.triage_history.append(tracking_entry)
        
        # Keep only last 1000 entries
        if len(self.triage_history) > 1000:
            self.triage_history = self.triage_history[-1000:]
    
    def _generate_medical_disclaimer(self) -> str:
        """Generate medical disclaimer."""
        return (
            "IMPORTANT: This is an automated triage assessment and is not a substitute for "
            "professional medical advice, diagnosis, or treatment. Always seek the advice "
            "of your physician or other qualified health provider with any questions you "
            "may have regarding a medical condition. Never disregard professional medical "
            "advice or delay in seeking it because of this assessment."
        )
    
    def _generate_emergency_disclaimer(self) -> str:
        """Generate emergency disclaimer."""
        return (
            "EMERGENCY: Based on your symptoms, you may be experiencing a medical emergency. "
            "CALL 911 IMMEDIATELY or go to the nearest emergency room. Do not delay seeking "
            "emergency medical care. This is an automated assessment and time is critical "
            "in emergency situations."
        )
    
    async def provide_health_education(self, topic: str, patient_context: Optional[Dict[str, Any]] = None) -> str:
        """Provide health education on specific topics.
        
        Args:
            topic: Health topic to educate about
            patient_context: Optional patient context for personalization
            
        Returns:
            Educational content with appropriate disclaimers
        """
        # This would connect to a medical knowledge base
        education_content = f"Information about {{topic}}"
        
        if self.require_disclaimers:
            education_content += "\\n\\n" + self._generate_medical_disclaimer()
        
        return education_content
    
    async def check_drug_interactions(self, medications: List[str]) -> Dict[str, Any]:
        """Check for potential drug interactions.
        
        Args:
            medications: List of medications
            
        Returns:
            Dict containing interaction analysis
        """
        # Simplified interaction check (would use real drug interaction database)
        interactions = []
        
        # Example interaction patterns
        dangerous_combinations = [
            {{"drugs": ["warfarin", "aspirin"], "severity": "major", "effect": "increased bleeding risk"}},
            {{"drugs": ["ssri", "maoi"], "severity": "contraindicated", "effect": "serotonin syndrome"}},
        ]
        
        for combo in dangerous_combinations:
            if all(any(drug in med.lower() for med in medications) for drug in combo["drugs"]):
                interactions.append(combo)
        
        return {{
            "interactions_found": len(interactions) > 0,
            "interactions": interactions,
            "recommendation": "Consult pharmacist or physician" if interactions else "No major interactions detected",
            "disclaimer": "Always verify with a healthcare professional"
        }}
'''
    
    def generate_imports(self) -> List[str]:
        """Generate import statements."""
        return [
            "import logging",
            "import json",
            "import re",
            "from datetime import datetime",
            "from typing import Dict, Any, List, Optional, Tuple"
        ]
    
    def get_initialization_code(self, config: Dict[str, Any]) -> str:
        """Generate initialization code."""
        return """
        # Initialize medical triage system
        self._initialize_medical_triage()
        self.medical_safety_enabled = True"""
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate medical triage configuration."""
        # Boolean validations
        boolean_options = ['enable_emergency_detection', 'require_disclaimers', 
                          'symptom_tracking', 'referral_system']
        
        for option in boolean_options:
            value = config.get(option, True)
            if not isinstance(value, bool):
                logger.error(f"{option} must be a boolean")
                return False
        
        # Validate triage levels
        triage_levels = config.get('triage_levels', [])
        if not isinstance(triage_levels, list):
            logger.error("triage_levels must be a list")
            return False
        
        valid_levels = ['emergency', 'urgent', 'semi-urgent', 'non-urgent']
        for level in triage_levels:
            if level not in valid_levels:
                logger.error(f"Invalid triage level: {level}")
                return False
        
        return True
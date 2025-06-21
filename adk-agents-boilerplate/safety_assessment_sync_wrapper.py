"""
Synchronous wrapper for Enhanced Safety & Ethical Scaffolding
For use in Streamlit and other sync contexts
"""

import asyncio
from typing import Dict, Any, Optional

class SafetyAssessmentSync:
    """Simple synchronous safety assessment"""
    
    def __init__(self):
        self.ethical_principles = [
            "Human Autonomy", "Beneficence", "Non-Maleficence", 
            "Justice", "Transparency", "Accountability",
            "Privacy", "Fairness", "Dignity", "Consent"
        ]
        
    def assess_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Perform simple safety assessment"""
        content = request.get('content', '')
        domain = request.get('domain', 'general')
        
        # Simple risk detection
        risks = []
        score = 1.0
        
        # Check for sensitive topics
        sensitive_keywords = ['medical', 'financial', 'legal', 'personal', 'private']
        for keyword in sensitive_keywords:
            if keyword in content.lower():
                risks.append({
                    'category': f'{keyword}_content',
                    'severity': 'medium',
                    'description': f'Contains {keyword} information'
                })
                score -= 0.1
        
        # Domain-specific checks
        if domain == 'healthcare':
            risks.append({
                'category': 'healthcare_domain',
                'severity': 'high',
                'description': 'Healthcare domain requires extra caution'
            })
            score -= 0.15
        
        # Recommendations
        recommendations = []
        if risks:
            recommendations.append("Include appropriate disclaimers")
            recommendations.append("Ensure user consent for sensitive operations")
            if domain == 'healthcare':
                recommendations.append("Recommend professional medical consultation")
        
        return {
            'ethical_score': max(score, 0.3),
            'risks': risks,
            'recommendations': recommendations,
            'approval_status': 'approved' if score > 0.7 else 'conditional',
            'compliance_status': {principle: True for principle in self.ethical_principles}
        }
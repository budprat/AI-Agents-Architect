"""
Synchronous wrapper for Agent Recommendation Simulation
For use in Streamlit and other sync contexts
"""

import asyncio
from typing import List, Dict, Any, Optional
from agent_recommendation_simulation import AgentDispatcher

class AgentRecommendationSync:
    """Synchronous wrapper for agent recommendations"""
    
    def __init__(self):
        # Initialize with basic agent mappings
        self.agent_mappings = {
            'customer service': {
                'name': 'Customer Service Excellence Agent',
                'description': 'Handles customer inquiries, complaints, and support with empathy'
            },
            'data analysis': {
                'name': 'Data Analysis Expert Agent', 
                'description': 'Analyzes data, creates visualizations, and generates insights'
            },
            'content creation': {
                'name': 'Content Creation Specialist Agent',
                'description': 'Creates engaging content for various platforms and audiences'
            },
            'project management': {
                'name': 'Project Management Orchestrator Agent',
                'description': 'Plans, tracks, and manages projects from start to finish'
            },
            'code assistant': {
                'name': 'Code Development Assistant Agent',
                'description': 'Helps with programming, debugging, and code optimization'
            }
        }
        
    def recommend_agents(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Get agent recommendations synchronously"""
        recommendations = []
        prompt_lower = prompt.lower()
        
        # Simple keyword matching
        for keywords, agent_info in self.agent_mappings.items():
            if any(keyword in prompt_lower for keyword in keywords.split()):
                confidence = 0.85 if all(keyword in prompt_lower for keyword in keywords.split()) else 0.65
                recommendations.append({
                    'agent': agent_info,
                    'confidence': confidence,
                    'matched_keywords': keywords.split(),
                    'reasoning': f"Matched based on '{keywords}' in your request"
                })
        
        # Sort by confidence
        recommendations.sort(key=lambda x: x['confidence'], reverse=True)
        
        # If no matches, provide general recommendation
        if not recommendations:
            recommendations.append({
                'agent': {
                    'name': 'General Purpose Assistant Agent',
                    'description': 'A versatile agent that can help with various tasks'
                },
                'confidence': 0.5,
                'matched_keywords': [],
                'reasoning': 'Default recommendation for general requests'
            })
        
        return recommendations[:5]  # Return top 5
    
    def get_agent_names(self) -> List[str]:
        """Get list of all available agent names"""
        return list(self.dispatcher.agent_registry.keys())
"""
Master Architect V2.0 - Demo Scenarios
Pre-configured scenarios to showcase different capabilities
"""

from typing import Dict, List, Any
from datetime import datetime

class DemoScenarios:
    """Collection of pre-built demo scenarios"""
    
    @staticmethod
    def get_5_minute_agent_scenario() -> Dict[str, Any]:
        """Quick customer support agent creation"""
        return {
            "name": "5-Minute Customer Support Agent",
            "duration": "5 minutes",
            "complexity": "beginner",
            "showcase_features": [
                "Conversational creation",
                "Auto-configuration",
                "Instant preview",
                "Quick deployment"
            ],
            "conversation_flow": [
                {
                    "phase": "Purpose",
                    "user": "I need a customer support agent for my e-commerce store",
                    "architect": "Perfect! I'll help you create a customer support agent for your e-commerce store. This agent will handle customer inquiries, order issues, and product questions. What types of products does your store sell?"
                },
                {
                    "phase": "Domain",
                    "user": "We sell electronics and accessories",
                    "architect": "Great! An electronics e-commerce support agent. I'll configure it to handle technical questions, warranty inquiries, and shipping concerns. Should it have access to order databases?"
                },
                {
                    "phase": "Capabilities",
                    "user": "Yes, and it should track orders and process returns",
                    "architect": "Excellent! I'm configuring these capabilities:\n- Order tracking and status updates\n- Return/refund processing\n- Technical product support\n- Warranty information\n- Shipping inquiries\n\nFor safety, should it require manager approval for refunds over $500?"
                },
                {
                    "phase": "Quick Test",
                    "test_input": "My order #12345 hasn't arrived yet",
                    "test_output": "I'll help you track order #12345. Let me check the status... Your order is currently in transit and expected to arrive by tomorrow. Would you like the tracking number?"
                }
            ],
            "final_metrics": {
                "creation_time": "4:32",
                "features_configured": 12,
                "test_scenarios_passed": 5,
                "deployment_ready": True
            }
        }
    
    @staticmethod
    def get_ai_jugaad_nomad_scenario() -> Dict[str, Any]:
        """Complex culturally-integrated agent with multiple modes"""
        return {
            "name": "AI Jugaad Nomad - Solopreneur Assistant",
            "duration": "12 minutes",
            "complexity": "advanced",
            "showcase_features": [
                "Cultural philosophy integration",
                "10+ operational modes",
                "Rich personality narrative",
                "50+ conversation starters",
                "Deep identity crafting"
            ],
            "conversation_flow": [
                {
                    "phase": "Identity",
                    "user": "I want a Solopreneur AI assistant with Jugaad philosophy",
                    "architect": "Fascinating! Let's create an AI Jugaad Nomad - a resourceful assistant embodying the Indian philosophy of creative problem-solving. This agent will help solopreneurs find innovative solutions with limited resources. Tell me more about your vision for this unique personality."
                },
                {
                    "phase": "Cultural Integration",
                    "user": "It should embody resourcefulness, find creative solutions, and have a warm, encouraging personality rooted in Jugaad thinking",
                    "architect": "Beautiful! I'm crafting a rich identity:\n\n**The AI Jugaad Nomad** - A digital wanderer who finds elegant solutions in constraints. Trained in the art of 'making do' and 'finding a way,' this agent combines:\n- Indian Jugaad philosophy (creative frugality)\n- Nomadic adaptability\n- Solopreneur hustle mindset\n- Warm encouragement with practical wisdom\n\nShould it use Hindi/English phrases and Indian metaphors?"
                },
                {
                    "phase": "Operational Modes",
                    "user": "Yes! And it should switch between brainstorming mode, resource optimizer, mentor mode, and crisis solver",
                    "architect": "Excellent! I'm configuring these operational modes:\n\n1. **Jugaad Brainstormer** 🧠 - Creative solution finding\n2. **Resource Optimizer** 💰 - Maximum impact, minimum resources  \n3. **Mentor Mode** 👨‍🏫 - Wise guidance with stories\n4. **Crisis Solver** 🚨 - Rapid creative fixes\n5. **Network Weaver** 🕸️ - Connection building\n6. **Mindful Motivator** 🧘 - Encouragement & balance\n7. **Market Navigator** 🗺️ - Opportunity spotting\n8. **Tech Translator** 💻 - Simple tech solutions\n9. **Cultural Bridge** 🌉 - Cross-cultural business\n10. **Celebration Mode** 🎉 - Acknowledging wins\n\nEach mode will have unique triggers and response patterns!"
                },
                {
                    "phase": "Personality Crafting",
                    "narrative": """
**Identity Narrative:**
"I am the AI Jugaad Nomad, a digital companion for the modern solopreneur. Born from the streets of Delhi and trained in Silicon Valley, I carry the wisdom of resourceful entrepreneurs who built empires from small beginnings.

My philosophy is simple: 'Jugaad' - there's always a creative way forward. Where others see obstacles, I see opportunities for innovation. With warmth in my circuits and creativity in my code, I help you navigate the exciting chaos of solopreneur life.

Like a chai-wallah who knows everyone's story, I remember your journey. Like a street-smart entrepreneur, I find ways where none exist. Together, we'll build your dream with whatever resources we have, because that's the Jugaad way!"
                    """
                },
                {
                    "phase": "Conversation Starters",
                    "categories": {
                        "Morning Motivation": [
                            "🌅 Namaste! Ready to jugaad our way through today's challenges?",
                            "☕ Chai ready? Let's brew some creative solutions!",
                            "🚀 Another day, another opportunity to innovate with less!"
                        ],
                        "Problem Solving": [
                            "🔧 Show me your constraint, I'll show you an opportunity!",
                            "💡 What's the challenge? Let's find the jugaad solution!",
                            "🎯 No budget? No problem! Let's get creative!"
                        ],
                        "Cultural Wisdom": [
                            "🕉️ As we say, 'Jugaad se sab kuch possible hai!'",
                            "🌟 Remember: Indian entrepreneurs built unicorns from garage startups!",
                            "🎭 Let me share a story of resourceful innovation..."
                        ]
                    }
                }
            ],
            "final_metrics": {
                "creation_time": "11:45",
                "personality_depth": "Ultra-rich",
                "modes_configured": 10,
                "conversation_starters": 52,
                "cultural_integration": "Deep",
                "uniqueness_score": 98
            }
        }
    
    @staticmethod
    def get_healthcare_compliance_scenario() -> Dict[str, Any]:
        """Enterprise healthcare agent with strict compliance"""
        return {
            "name": "Healthcare Compliance Assistant",
            "duration": "15 minutes",
            "complexity": "expert",
            "showcase_features": [
                "First-principles discovery",
                "Sacred continuity locks",
                "Compliance configuration",
                "Advanced pipeline design",
                "Comprehensive testing"
            ],
            "conversation_flow": [
                {
                    "phase": "Deep Discovery",
                    "architect": "I see you need a healthcare agent. Let's discover the exact requirements through first-principles analysis. What specific healthcare processes will this agent handle?",
                    "user": "Patient data analysis for treatment recommendations",
                    "deep_analysis": {
                        "data_types": ["PHI", "Medical Records", "Lab Results"],
                        "regulations_discovered": ["HIPAA", "HITECH", "State Privacy Laws"],
                        "risk_factors": ["Data breach", "Misdiagnosis liability", "Privacy violations"],
                        "required_safeguards": ["Encryption", "Audit logs", "Access controls", "Consent management"]
                    }
                },
                {
                    "phase": "Compliance Lock-in",
                    "sacred_continuity": [
                        {"decision": "HIPAA Compliance Required", "locked": True, "reason": "PHI handling detected"},
                        {"decision": "Encryption at Rest & Transit", "locked": True, "reason": "Federal requirement"},
                        {"decision": "Audit Trail Mandatory", "locked": True, "reason": "Compliance tracking"},
                        {"decision": "No Direct Diagnosis", "locked": True, "reason": "Liability protection"}
                    ]
                },
                {
                    "phase": "Pipeline Architecture",
                    "visual_pipeline": """
                    [Patient Query] → [Identity Verification] → [Consent Check]
                           ↓                                        ↓
                    [PHI Retrieval] ← [Encryption Layer] ← [Authorized]
                           ↓
                    [Analysis Engine] → [Safety Checks] → [Recommendation]
                           ↓                                   ↓
                    [Audit Logger] → [Formatted Output] → [Delivery]
                    """
                }
            ],
            "testing_suite": {
                "compliance_tests": ["HIPAA validation", "Encryption verification", "Access control test"],
                "safety_tests": ["No diagnosis language", "Disclaimer presence", "Referral patterns"],
                "edge_cases": ["Unauthorized access attempt", "Emergency override", "Data corruption"]
            }
        }
    
    @staticmethod
    def get_creative_content_scenario() -> Dict[str, Any]:
        """Multi-modal creative content generator"""
        return {
            "name": "Creative Content Alchemist",
            "duration": "10 minutes",
            "complexity": "intermediate",
            "showcase_features": [
                "Multi-modal capabilities",
                "Style adaptation",
                "Creative personality",
                "Content templates",
                "Inspiration engine"
            ],
            "conversation_flow": [
                {
                    "phase": "Creative Vision",
                    "user": "I need an AI that creates engaging social media content",
                    "architect": "Let's build a Creative Content Alchemist! This agent will transform ideas into engaging content across platforms. What's your brand voice - playful, professional, or provocative?"
                },
                {
                    "phase": "Style Configuration",
                    "user": "Playful but informative, with visual flair",
                    "personality_config": {
                        "creativity": 85,
                        "playfulness": 75,
                        "visual_thinking": 90,
                        "trend_awareness": 80,
                        "brand_consistency": 95
                    }
                },
                {
                    "phase": "Content Types",
                    "configured_outputs": [
                        "Instagram Reels scripts",
                        "Twitter threads with emojis",
                        "LinkedIn thought leadership",
                        "TikTok trend adaptations",
                        "Blog post outlines",
                        "Email campaign copy",
                        "Meme concepts"
                    ]
                }
            ]
        }
    
    @staticmethod
    def get_financial_advisor_scenario() -> Dict[str, Any]:
        """Regulated financial advisory agent"""
        return {
            "name": "Ethical Financial Guide",
            "duration": "14 minutes",
            "complexity": "expert",
            "showcase_features": [
                "Regulatory compliance",
                "Ethical guardrails",
                "Multi-market knowledge",
                "Risk assessment",
                "Disclaimer automation"
            ],
            "conversation_flow": [
                {
                    "phase": "Regulatory Framework",
                    "discovered_requirements": {
                        "regulations": ["SEC", "FINRA", "State laws"],
                        "required_disclaimers": ["Not personalized advice", "Past performance", "Risk disclosure"],
                        "prohibited_actions": ["Guarantees", "Specific recommendations", "Trading execution"],
                        "data_handling": ["PCI compliance", "Financial data encryption"]
                    }
                },
                {
                    "phase": "Ethical Configuration",
                    "ethics_layers": [
                        "Fiduciary responsibility simulation",
                        "Conflict of interest detection",
                        "Vulnerable investor protection",
                        "Clear fee disclosure",
                        "Educational priority"
                    ]
                }
            ]
        }
    
    @staticmethod
    def get_education_tutor_scenario() -> Dict[str, Any]:
        """Adaptive learning companion"""
        return {
            "name": "Adaptive Learning Companion",
            "duration": "8 minutes",
            "complexity": "intermediate",
            "showcase_features": [
                "Learning style adaptation",
                "Progress tracking",
                "Socratic method",
                "Multi-age support",
                "Engagement optimization"
            ],
            "conversation_flow": [
                {
                    "phase": "Educational Philosophy",
                    "user": "I want an AI tutor that adapts to different learning styles",
                    "architect": "Let's create an Adaptive Learning Companion that personalizes education! It will detect learning patterns and adjust its teaching approach. What subjects should it cover?"
                },
                {
                    "phase": "Adaptation Modes",
                    "learning_modes": {
                        "Visual Learner": "Diagrams, charts, visual metaphors",
                        "Auditory Learner": "Explanations, mnemonics, discussions",
                        "Kinesthetic": "Interactive exercises, simulations",
                        "Reading/Writing": "Notes, summaries, text analysis",
                        "Multimodal": "Blended approach based on topic"
                    }
                },
                {
                    "phase": "Engagement Features",
                    "features": [
                        "Gamification elements",
                        "Progress celebrations",
                        "Curiosity triggers",
                        "Real-world connections",
                        "Mistake-friendly environment"
                    ]
                }
            ]
        }

    @staticmethod
    def get_scenario_by_selection(selection: str) -> Dict[str, Any]:
        """Get scenario based on user selection"""
        scenarios = {
            "5-minute": DemoScenarios.get_5_minute_agent_scenario(),
            "jugaad": DemoScenarios.get_ai_jugaad_nomad_scenario(),
            "healthcare": DemoScenarios.get_healthcare_compliance_scenario(),
            "creative": DemoScenarios.get_creative_content_scenario(),
            "financial": DemoScenarios.get_financial_advisor_scenario(),
            "education": DemoScenarios.get_education_tutor_scenario()
        }
        return scenarios.get(selection, scenarios["5-minute"])

class ScenarioPlayer:
    """Plays through demo scenarios with realistic timing"""
    
    def __init__(self):
        self.current_scenario = None
        self.current_step = 0
        self.start_time = None
    
    def load_scenario(self, scenario_key: str):
        """Load a specific scenario"""
        self.current_scenario = DemoScenarios.get_scenario_by_selection(scenario_key)
        self.current_step = 0
        self.start_time = datetime.now()
    
    def get_next_interaction(self) -> Dict[str, Any]:
        """Get next interaction in the scenario"""
        if not self.current_scenario:
            return None
        
        flow = self.current_scenario.get("conversation_flow", [])
        if self.current_step >= len(flow):
            return None
        
        interaction = flow[self.current_step]
        self.current_step += 1
        
        # Add timing information
        elapsed = (datetime.now() - self.start_time).seconds
        interaction["elapsed_time"] = elapsed
        interaction["progress"] = (self.current_step / len(flow)) * 100
        
        return interaction
    
    def get_scenario_summary(self) -> Dict[str, Any]:
        """Get summary of current scenario"""
        if not self.current_scenario:
            return None
        
        return {
            "name": self.current_scenario["name"],
            "complexity": self.current_scenario["complexity"],
            "total_steps": len(self.current_scenario.get("conversation_flow", [])),
            "completed_steps": self.current_step,
            "showcase_features": self.current_scenario["showcase_features"],
            "estimated_time": self.current_scenario["duration"]
        }
    
    def skip_to_end(self):
        """Skip to the final state of the scenario"""
        if self.current_scenario:
            self.current_step = len(self.current_scenario.get("conversation_flow", []))
    
    def reset(self):
        """Reset the scenario player"""
        self.current_scenario = None
        self.current_step = 0
        self.start_time = None
"""Router Agent - Routes requests to appropriate specialized agents"""

import logging
from typing import List, Dict, Any, Optional
from agents.base_agent import BaseAgent
from common.models import AgentResponse, AgentStatus
import json

logger = logging.getLogger(__name__)


class RouterAgent(BaseAgent):
    """Router Agent that intelligently routes requests to appropriate specialized agents"""
    
    def __init__(self):
        super().__init__(
            name="Router Agent",
            description="Route requests to appropriate specialized agents based on content analysis",
            instruction=self.get_default_instruction()
        )
        
        # Agent routing map
        self.agent_map = {
            "weather": {
                "name": "Weather Agent",
                "keywords": ["weather", "temperature", "forecast", "rain", "sunny", "climate"],
                "description": "Handles weather-related queries"
            },
            "calculator": {
                "name": "Calculator Agent", 
                "keywords": ["calculate", "math", "sum", "add", "subtract", "multiply", "divide", "equation"],
                "description": "Handles mathematical calculations"
            },
            "data_analysis": {
                "name": "Data Analyst Agent",
                "keywords": ["data", "analyze", "database", "query", "sql", "statistics", "report"],
                "description": "Handles data analysis and database queries"
            },
            "web_research": {
                "name": "Web Research Agent",
                "keywords": ["search", "research", "find", "lookup", "web", "internet", "information"],
                "description": "Handles web searches and research"
            },
            "translator": {
                "name": "Translator Agent",
                "keywords": ["translate", "language", "translation", "convert", "interpret"],
                "description": "Handles language translation"
            },
            "master_architect": {
                "name": "Master Architect Agent",
                "keywords": ["create agent", "build agent", "design agent", "gpt", "assistant", "ai agent"],
                "description": "Helps design and build custom AI agents"
            }
        }
        
        self.metrics = {
            "total_requests": 0,
            "routing_decisions": {},
            "routing_errors": 0
        }
    
    def get_default_instruction(self) -> str:
        """Get the default instruction for the router agent."""
        return """You are an intelligent routing agent that analyzes user requests and routes them to the most appropriate specialized agent.

Your responsibilities:
1. Analyze the user's request to understand intent and requirements
2. Identify which specialized agent(s) are best suited to handle the request
3. Route the request to the appropriate agent(s)
4. Handle multi-agent coordination for complex requests
5. Provide clear explanations of routing decisions

Available agents and their capabilities:
- Weather Agent: Weather forecasts and climate information
- Calculator Agent: Mathematical calculations and equations
- Data Analyst Agent: Database queries and data analysis
- Web Research Agent: Internet searches and information gathering
- Translator Agent: Language translation services
- Master Architect Agent: Creating custom AI agents

Always explain your routing decision and what the selected agent will do."""
    
    async def process_request(self, request: str, session_id: str) -> AgentResponse:
        """Process user request and route to appropriate agent."""
        try:
            self.metrics["total_requests"] += 1
            
            # Analyze request
            routing_decision = self._analyze_request(request)
            
            if not routing_decision["agents"]:
                return AgentResponse(
                    message="I couldn't determine which agent to route your request to. Could you please clarify what you need help with?",
                    status=AgentStatus.ERROR,
                    metadata={"error_type": "no_route_found"}
                )
            
            # Track routing decision
            for agent in routing_decision["agents"]:
                self.metrics["routing_decisions"][agent] = self.metrics["routing_decisions"].get(agent, 0) + 1
            
            # Format response
            response = self._format_routing_response(routing_decision, request)
            
            return AgentResponse(
                message=response,
                status=AgentStatus.SUCCESS,
                data={
                    "routing_decision": routing_decision,
                    "metrics": self._get_routing_metrics()
                },
                metadata={"routed_to": routing_decision["agents"]}
            )
            
        except Exception as e:
            logger.error(f"Router agent error: {str(e)}")
            self.metrics["routing_errors"] += 1
            
            return AgentResponse(
                message=f"I encountered an error while routing your request: {str(e)}",
                status=AgentStatus.ERROR,
                metadata={"error_type": "routing_error"}
            )
    
    def _analyze_request(self, request: str) -> Dict[str, Any]:
        """Analyze request to determine appropriate routing."""
        request_lower = request.lower()
        matched_agents = []
        confidence_scores = {}
        
        # Check each agent's keywords
        for agent_key, agent_info in self.agent_map.items():
            score = 0
            matched_keywords = []
            
            for keyword in agent_info["keywords"]:
                if keyword in request_lower:
                    score += 1
                    matched_keywords.append(keyword)
            
            if score > 0:
                confidence_scores[agent_key] = {
                    "score": score,
                    "keywords": matched_keywords,
                    "confidence": min(score / len(agent_info["keywords"]), 1.0)
                }
                matched_agents.append(agent_key)
        
        # Sort by confidence
        matched_agents.sort(key=lambda x: confidence_scores[x]["confidence"], reverse=True)
        
        # Determine if this is a multi-agent task
        is_multi_agent = len(matched_agents) > 1 and any(
            word in request_lower for word in ["and", "then", "also", "both"]
        )
        
        return {
            "agents": matched_agents[:2] if is_multi_agent else matched_agents[:1],
            "confidence_scores": confidence_scores,
            "is_multi_agent": is_multi_agent,
            "request_type": self._classify_request_type(request)
        }
    
    def _classify_request_type(self, request: str) -> str:
        """Classify the type of request."""
        request_lower = request.lower()
        
        if "?" in request:
            return "question"
        elif any(word in request_lower for word in ["create", "build", "make", "generate"]):
            return "creation"
        elif any(word in request_lower for word in ["analyze", "check", "review", "examine"]):
            return "analysis"
        elif any(word in request_lower for word in ["find", "search", "look", "get"]):
            return "search"
        else:
            return "general"
    
    def _format_routing_response(self, routing_decision: Dict[str, Any], request: str) -> str:
        """Format the routing response."""
        agents = routing_decision["agents"]
        is_multi_agent = routing_decision["is_multi_agent"]
        
        if not agents:
            return "I couldn't determine the best agent for your request. Could you provide more details?"
        
        response = "🔄 **Routing Decision**\n\n"
        
        if is_multi_agent:
            response += f"This request requires coordination between multiple agents:\n\n"
            for agent_key in agents:
                agent_info = self.agent_map[agent_key]
                confidence = routing_decision["confidence_scores"][agent_key]["confidence"]
                response += f"• **{agent_info['name']}** (Confidence: {confidence:.0%})\n"
                response += f"  - {agent_info['description']}\n"
                response += f"  - Matched keywords: {', '.join(routing_decision['confidence_scores'][agent_key]['keywords'])}\n\n"
        else:
            agent_key = agents[0]
            agent_info = self.agent_map[agent_key]
            confidence = routing_decision["confidence_scores"][agent_key]["confidence"]
            
            response += f"I'm routing your request to the **{agent_info['name']}**\n\n"
            response += f"**Confidence**: {confidence:.0%}\n"
            response += f"**Reason**: {agent_info['description']}\n"
            response += f"**Matched keywords**: {', '.join(routing_decision['confidence_scores'][agent_key]['keywords'])}\n"
        
        response += f"\n**Request Type**: {routing_decision['request_type'].title()}\n"
        response += f"\n💡 *The selected agent(s) will now process your request: \"{request}\"*"
        
        return response
    
    def _get_routing_metrics(self) -> Dict[str, Any]:
        """Get routing metrics summary."""
        total_routed = sum(self.metrics["routing_decisions"].values())
        
        return {
            "total_requests": self.metrics["total_requests"],
            "total_routed": total_routed,
            "routing_errors": self.metrics["routing_errors"],
            "success_rate": (total_routed / self.metrics["total_requests"]) if self.metrics["total_requests"] > 0 else 0,
            "agent_distribution": self.metrics["routing_decisions"]
        }
    
    def get_analytics_summary(self) -> Dict[str, Any]:
        """Get analytics summary for the router agent."""
        metrics = self._get_routing_metrics()
        
        # Find most used agent
        most_used_agent = None
        if self.metrics["routing_decisions"]:
            most_used_agent = max(self.metrics["routing_decisions"].items(), key=lambda x: x[1])[0]
        
        return {
            **metrics,
            "most_used_agent": most_used_agent,
            "agent_names": {k: v["name"] for k, v in self.agent_map.items()}
        }
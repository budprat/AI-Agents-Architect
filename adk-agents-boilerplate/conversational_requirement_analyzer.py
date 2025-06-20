#!/usr/bin/env python3
"""
Conversational Requirement Analyzer for Master Architect V2.0
8-Step workflow with first principles thinking for complete user requirement understanding
"""

import asyncio
import json
import time
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

try:
    from agents.master_architect.routing.agent_name_mappings import get_agent_by_name, AGENT_NAME_ALIASES
    from agents.master_architect.adk_integration.agent_factory import ADKAgentFactory
    from agents.master_architect.routing.agent_definitions_v2 import UNIVERSAL_24_AGENTS
    from agents.master_architect.analyzers.first_principles_analyzer import FirstPrinciplesAnalyzer
    imports_available = True
except ImportError as e:
    imports_available = False
    import_error = str(e)

class ConversationStage(Enum):
    """8-step conversation workflow stages"""
    INITIAL_GREETING = 1
    PROBLEM_DISCOVERY = 2
    CONTEXT_GATHERING = 3
    GOAL_CLARIFICATION = 4
    CONSTRAINT_IDENTIFICATION = 5
    SUCCESS_CRITERIA = 6
    FIRST_PRINCIPLES_ANALYSIS = 7
    AGENT_MAPPING = 8

@dataclass
class UserRequirement:
    """Structured user requirement"""
    raw_description: str
    problem_statement: str
    context: Dict[str, Any]
    goals: List[str]
    constraints: List[str]
    success_criteria: List[str]
    first_principles: Dict[str, Any]
    recommended_agents: List[str]
    confidence_score: float
    
@dataclass
class ConversationState:
    """Current state of the conversation"""
    stage: ConversationStage
    collected_data: Dict[str, Any]
    user_responses: List[str]
    clarification_needed: List[str]
    current_question: str
    progress: float

class ConversationalRequirementAnalyzer:
    """8-step conversational system for requirement analysis"""
    
    def __init__(self):
        self.agent_factory = ADKAgentFactory() if imports_available else None
        self.first_principles_analyzer = FirstPrinciplesAnalyzer() if imports_available else None
        self.conversation_state = None
        self.conversation_history = []
        
        # 8-step workflow questions and prompts
        self.workflow_steps = {
            ConversationStage.INITIAL_GREETING: {
                "title": "Welcome & Initial Understanding",
                "questions": [
                    "Hello! I'm here to help you find the perfect AI agent for your needs. What would you like to accomplish today?",
                    "Can you describe the challenge or task you're facing in your own words?"
                ],
                "follow_ups": [
                    "Tell me more about that...",
                    "What specifically are you trying to achieve?",
                    "That's interesting! Can you give me an example?"
                ]
            },
            ConversationStage.PROBLEM_DISCOVERY: {
                "title": "Deep Problem Understanding",
                "questions": [
                    "Let's dig deeper into the core problem. What is the root cause of this challenge?",
                    "How is this problem currently affecting you or your organization?",
                    "What have you tried before to solve this problem?"
                ],
                "follow_ups": [
                    "What happens if this problem isn't solved?",
                    "How urgent is this issue?",
                    "Who else is impacted by this problem?"
                ]
            },
            ConversationStage.CONTEXT_GATHERING: {
                "title": "Context & Environment Analysis",
                "questions": [
                    "What is the broader context of this problem? (industry, team size, technical environment)",
                    "What tools, systems, or processes are you currently using?",
                    "What resources do you have available (time, budget, team members)?"
                ],
                "follow_ups": [
                    "Are there any organizational constraints I should know about?",
                    "What's the technical environment like?",
                    "How does this fit into your larger objectives?"
                ]
            },
            ConversationStage.GOAL_CLARIFICATION: {
                "title": "Goal Definition & Prioritization",
                "questions": [
                    "What would the ideal outcome look like?",
                    "If you could wave a magic wand, what would be solved?",
                    "What are your top 3 priorities for this solution?"
                ],
                "follow_ups": [
                    "How will you know when you've succeeded?",
                    "What's the most important goal vs. nice-to-have?",
                    "What would 'good enough' look like?"
                ]
            },
            ConversationStage.CONSTRAINT_IDENTIFICATION: {
                "title": "Constraints & Limitations",
                "questions": [
                    "What limitations or constraints do you need to work within?",
                    "Are there any technical, budget, or time constraints?",
                    "What absolutely cannot be changed or compromised?"
                ],
                "follow_ups": [
                    "Are there compliance or regulatory requirements?",
                    "What about data privacy or security concerns?",
                    "Any integration requirements with existing systems?"
                ]
            },
            ConversationStage.SUCCESS_CRITERIA: {
                "title": "Success Metrics & Validation",
                "questions": [
                    "How will you measure success for this solution?",
                    "What specific metrics or outcomes would indicate success?",
                    "How will you know if the solution is working as expected?"
                ],
                "follow_ups": [
                    "What would failure look like?",
                    "How quickly do you need to see results?",
                    "Who needs to approve or validate the solution?"
                ]
            },
            ConversationStage.FIRST_PRINCIPLES_ANALYSIS: {
                "title": "First Principles Breakdown",
                "questions": [
                    "Let me break this down to first principles. At its core, what fundamental problem are we solving?",
                    "What are the basic building blocks of this challenge?",
                    "If we stripped away all complexity, what is the essence of what needs to happen?"
                ],
                "follow_ups": [
                    "What assumptions are we making that might not be true?",
                    "What would happen if we approached this completely differently?",
                    "What are the fundamental capabilities needed?"
                ]
            },
            ConversationStage.AGENT_MAPPING: {
                "title": "Agent Recommendation & Mapping",
                "questions": [
                    "Based on our conversation, I'm analyzing which of our 24 specialized agents would be best for your needs.",
                    "Let me match your requirements to our agent capabilities...",
                    "Here are my recommendations with explanations:"
                ],
                "follow_ups": [
                    "Does this recommendation make sense for your situation?",
                    "Would you like to know more about how this agent works?",
                    "Shall we proceed with setting up this agent for you?"
                ]
            }
        }
    
    def start_conversation(self, initial_message: str = None) -> Dict[str, Any]:
        """Start a new requirement analysis conversation"""
        self.conversation_state = ConversationState(
            stage=ConversationStage.INITIAL_GREETING,
            collected_data={
                "initial_message": initial_message,
                "problem_statement": "",
                "context": {},
                "goals": [],
                "constraints": [],
                "success_criteria": [],
                "first_principles": {},
                "session_start": datetime.now().isoformat()
            },
            user_responses=[],
            clarification_needed=[],
            current_question="",
            progress=0.0
        )
        
        self.conversation_history = []
        
        if initial_message:
            return self.process_user_input(initial_message)
        else:
            return self.get_next_question()
    
    def process_user_input(self, user_input: str) -> Dict[str, Any]:
        """Process user input and advance conversation"""
        if not self.conversation_state:
            return self.start_conversation(user_input)
        
        # Store user response
        self.conversation_state.user_responses.append(user_input)
        self.conversation_history.append({
            "timestamp": datetime.now().isoformat(),
            "stage": self.conversation_state.stage.name,
            "user_input": user_input,
            "stage_title": self.workflow_steps[self.conversation_state.stage]["title"]
        })
        
        # Extract information based on current stage
        self._extract_stage_information(user_input)
        
        # Check if we need clarification or can move to next stage
        if self._stage_complete():
            return self._advance_to_next_stage()
        else:
            return self._get_clarification()
    
    def _extract_stage_information(self, user_input: str):
        """Extract relevant information based on current conversation stage"""
        stage = self.conversation_state.stage
        
        if stage == ConversationStage.INITIAL_GREETING:
            self.conversation_state.collected_data["initial_problem"] = user_input
            
        elif stage == ConversationStage.PROBLEM_DISCOVERY:
            if "root_cause" not in self.conversation_state.collected_data:
                self.conversation_state.collected_data["root_cause"] = user_input
            else:
                self.conversation_state.collected_data["problem_details"] = user_input
                
        elif stage == ConversationStage.CONTEXT_GATHERING:
            self.conversation_state.collected_data["context"].update({
                "environment": user_input,
                "extracted_at": datetime.now().isoformat()
            })
            
        elif stage == ConversationStage.GOAL_CLARIFICATION:
            # Extract goals from user input
            self.conversation_state.collected_data["goals"].extend(
                self._extract_goals_from_text(user_input)
            )
            
        elif stage == ConversationStage.CONSTRAINT_IDENTIFICATION:
            # Extract constraints
            self.conversation_state.collected_data["constraints"].extend(
                self._extract_constraints_from_text(user_input)
            )
            
        elif stage == ConversationStage.SUCCESS_CRITERIA:
            # Extract success criteria
            self.conversation_state.collected_data["success_criteria"].extend(
                self._extract_success_criteria_from_text(user_input)
            )
            
        elif stage == ConversationStage.FIRST_PRINCIPLES_ANALYSIS:
            self.conversation_state.collected_data["first_principles"].update(
                self._perform_first_principles_analysis(user_input)
            )
    
    def _extract_goals_from_text(self, text: str) -> List[str]:
        """Extract goals from user text"""
        # Simple keyword-based extraction (can be enhanced with NLP)
        goal_keywords = ["want to", "need to", "goal is", "achieve", "accomplish", "solve"]
        goals = []
        
        for keyword in goal_keywords:
            if keyword in text.lower():
                # Extract the phrase after the keyword
                parts = text.lower().split(keyword)
                if len(parts) > 1:
                    goal = parts[1].split('.')[0].strip()
                    if goal and len(goal) > 3:
                        goals.append(goal)
        
        if not goals:
            goals.append(text.strip())
        
        return goals
    
    def _extract_constraints_from_text(self, text: str) -> List[str]:
        """Extract constraints from user text"""
        constraint_keywords = ["can't", "cannot", "limited by", "constraint", "restriction", "must not", "only have"]
        constraints = []
        
        for keyword in constraint_keywords:
            if keyword in text.lower():
                parts = text.lower().split(keyword)
                if len(parts) > 1:
                    constraint = parts[1].split('.')[0].strip()
                    if constraint and len(constraint) > 3:
                        constraints.append(constraint)
        
        if not constraints and any(word in text.lower() for word in ["budget", "time", "resource", "team"]):
            constraints.append(text.strip())
        
        return constraints
    
    def _extract_success_criteria_from_text(self, text: str) -> List[str]:
        """Extract success criteria from user text"""
        success_keywords = ["success", "measure", "metric", "indicator", "know when", "complete when"]
        criteria = []
        
        for keyword in success_keywords:
            if keyword in text.lower():
                parts = text.lower().split(keyword)
                if len(parts) > 1:
                    criterion = parts[1].split('.')[0].strip()
                    if criterion and len(criterion) > 3:
                        criteria.append(criterion)
        
        if not criteria:
            criteria.append(text.strip())
        
        return criteria
    
    def _perform_first_principles_analysis(self, user_input: str) -> Dict[str, Any]:
        """Perform first principles analysis on the collected information"""
        analysis = {
            "core_problem": "",
            "fundamental_needs": [],
            "basic_capabilities": [],
            "assumptions_identified": [],
            "alternative_approaches": []
        }
        
        # Analyze all collected data using first principles
        all_data = " ".join([
            self.conversation_state.collected_data.get("initial_problem", ""),
            self.conversation_state.collected_data.get("root_cause", ""),
            " ".join(self.conversation_state.collected_data.get("goals", [])),
            user_input
        ])
        
        # Core problem identification
        analysis["core_problem"] = self._identify_core_problem(all_data)
        
        # Fundamental needs
        analysis["fundamental_needs"] = self._identify_fundamental_needs(all_data)
        
        # Required capabilities
        analysis["basic_capabilities"] = self._identify_required_capabilities(all_data)
        
        return analysis
    
    def _identify_core_problem(self, text: str) -> str:
        """Identify the core problem using first principles"""
        # Simplistic analysis - can be enhanced with NLP
        if "data" in text.lower() and "analyz" in text.lower():
            return "Data analysis and insights generation"
        elif "plan" in text.lower() or "strategy" in text.lower():
            return "Strategic planning and goal setting"
        elif "automate" in text.lower() or "process" in text.lower():
            return "Process automation and efficiency"
        elif "decision" in text.lower():
            return "Decision support and recommendations"
        elif "monitor" in text.lower() or "track" in text.lower():
            return "Monitoring and observability"
        else:
            return "General problem solving and optimization"
    
    def _identify_fundamental_needs(self, text: str) -> List[str]:
        """Identify fundamental needs from the text"""
        needs = []
        
        # Pattern matching for common needs
        need_patterns = {
            "information processing": ["process", "analyze", "understand", "interpret"],
            "decision making": ["decide", "choose", "recommend", "suggest"],
            "planning": ["plan", "strategy", "roadmap", "schedule"],
            "automation": ["automate", "streamline", "optimize", "improve"],
            "monitoring": ["monitor", "track", "observe", "measure"],
            "communication": ["communicate", "interface", "interact", "respond"]
        }
        
        for need, keywords in need_patterns.items():
            if any(keyword in text.lower() for keyword in keywords):
                needs.append(need)
        
        return needs
    
    def _identify_required_capabilities(self, text: str) -> List[str]:
        """Identify required capabilities"""
        capabilities = []
        
        capability_patterns = {
            "data retrieval": ["data", "information", "collect", "gather"],
            "analysis": ["analyze", "evaluate", "assess", "examine"],
            "reasoning": ["think", "reason", "logic", "conclude"],
            "planning": ["plan", "organize", "structure", "design"],
            "execution": ["execute", "implement", "run", "perform"],
            "monitoring": ["monitor", "watch", "track", "observe"],
            "optimization": ["optimize", "improve", "enhance", "boost"]
        }
        
        for capability, keywords in capability_patterns.items():
            if any(keyword in text.lower() for keyword in keywords):
                capabilities.append(capability)
        
        return capabilities
    
    def _stage_complete(self) -> bool:
        """Check if current stage has enough information to proceed"""
        stage = self.conversation_state.stage
        responses = len(self.conversation_state.user_responses)
        
        # Minimum responses per stage
        min_responses = {
            ConversationStage.INITIAL_GREETING: 1,
            ConversationStage.PROBLEM_DISCOVERY: 2,
            ConversationStage.CONTEXT_GATHERING: 2,
            ConversationStage.GOAL_CLARIFICATION: 1,
            ConversationStage.CONSTRAINT_IDENTIFICATION: 1,
            ConversationStage.SUCCESS_CRITERIA: 1,
            ConversationStage.FIRST_PRINCIPLES_ANALYSIS: 1,
            ConversationStage.AGENT_MAPPING: 1
        }
        
        return responses >= min_responses.get(stage, 1)
    
    def _advance_to_next_stage(self) -> Dict[str, Any]:
        """Advance to the next conversation stage"""
        current_stage = self.conversation_state.stage
        stage_values = list(ConversationStage)
        current_index = stage_values.index(current_stage)
        
        if current_index < len(stage_values) - 1:
            # Move to next stage
            next_stage = stage_values[current_index + 1]
            self.conversation_state.stage = next_stage
            self.conversation_state.user_responses = []  # Reset for new stage
            self.conversation_state.progress = (current_index + 1) / len(stage_values) * 100
            
            if next_stage == ConversationStage.AGENT_MAPPING:
                return self._perform_agent_mapping()
            else:
                return self.get_next_question()
        else:
            # Conversation complete
            return self._complete_conversation()
    
    def _get_clarification(self) -> Dict[str, Any]:
        """Get clarification for current stage"""
        stage = self.conversation_state.stage
        step_data = self.workflow_steps[stage]
        
        # Use follow-up questions if available
        if len(self.conversation_state.user_responses) < len(step_data["questions"]):
            question_index = len(self.conversation_state.user_responses)
            question = step_data["questions"][question_index]
        else:
            # Use follow-up questions
            follow_ups = step_data.get("follow_ups", ["Can you tell me more about that?"])
            question = follow_ups[0]
        
        self.conversation_state.current_question = question
        
        return {
            "question": question,
            "stage": stage.name,
            "stage_title": step_data["title"],
            "progress": self.conversation_state.progress,
            "stage_number": stage.value,
            "total_stages": len(ConversationStage),
            "requires_clarification": True
        }
    
    def get_next_question(self) -> Dict[str, Any]:
        """Get the next question for the current stage"""
        stage = self.conversation_state.stage
        step_data = self.workflow_steps[stage]
        
        # Get first question for the stage
        question = step_data["questions"][0]
        self.conversation_state.current_question = question
        
        return {
            "question": question,
            "stage": stage.name,
            "stage_title": step_data["title"],
            "progress": (stage.value - 1) / len(ConversationStage) * 100,
            "stage_number": stage.value,
            "total_stages": len(ConversationStage),
            "requires_clarification": False
        }
    
    def _perform_agent_mapping(self) -> Dict[str, Any]:
        """Map requirements to appropriate agents"""
        collected_data = self.conversation_state.collected_data
        
        # Analyze requirements and map to agents
        agent_scores = {}
        
        # Get all data for analysis
        all_text = " ".join([
            collected_data.get("initial_problem", ""),
            collected_data.get("root_cause", ""),
            " ".join(collected_data.get("goals", [])),
            " ".join(collected_data.get("constraints", [])),
            " ".join(collected_data.get("success_criteria", []))
        ]).lower()
        
        # Agent mapping based on keywords and requirements
        agent_mappings = {
            "Goal Planner Agent": ["plan", "strategy", "goal", "roadmap", "milestone", "timeline"],
            "Reasoning Engine Agent": ["analyze", "logic", "reasoning", "think", "conclude", "hypothesis"],
            "Memory & Recall Agent": ["remember", "store", "recall", "knowledge", "information", "data"],
            "Critical Evaluation Agent": ["evaluate", "assess", "quality", "review", "validate", "critique"],
            "Adaptive Learning Agent": ["learn", "adapt", "improve", "feedback", "adjust", "evolve"],
            "Debugging & Diagnostics Agent": ["debug", "diagnose", "error", "problem", "issue", "troubleshoot"],
            "Abstraction & Simplification Agent": ["simplify", "explain", "abstract", "clarify", "understand"],
            "Task Executor Agent": ["execute", "run", "perform", "implement", "do", "action"],
            "Observability & Monitoring Agent": ["monitor", "observe", "track", "watch", "measure", "alert"],
            "Security & Compliance Agent": ["secure", "compliance", "policy", "audit", "permission", "access"],
            "Interaction Manager Agent": ["interact", "interface", "communicate", "chat", "respond", "dialogue"],
            "Report Generation Agent": ["report", "document", "summary", "generate", "export", "publish"],
            "Workflow Orchestration Agent": ["workflow", "orchestrate", "coordinate", "manage", "sequence"],
            "Data Retrieval Specialist Agent": ["data", "retrieve", "collect", "gather", "fetch", "query"],
            "Decision Support Agent": ["decision", "recommend", "suggest", "advice", "choice", "option"],
            "Quality Assurance Agent": ["quality", "test", "validate", "verify", "check", "ensure"],
            "User Profiling & Personalization Agent": ["user", "profile", "personalize", "customize", "preference"],
            "Scheduler & Habit Formation Agent": ["schedule", "time", "habit", "routine", "calendar", "appointment"],
            "AI Safety Enforcer Agent": ["safety", "ethical", "responsible", "guideline", "principle", "alignment"],
            "Ideation & Creative Thinking Agent": ["creative", "idea", "brainstorm", "innovative", "concept", "design"],
            "Performance Optimization Agent": ["optimize", "performance", "efficiency", "speed", "improve", "enhance"],
            "Real-Time Responsiveness Agent": ["realtime", "instant", "immediate", "live", "streaming", "responsive"],
            "Feedback Loop Manager Agent": ["feedback", "loop", "cycle", "iterate", "continuous", "improvement"],
            "Multi-Agent Collaboration Router": ["collaborate", "team", "multiple", "coordinate", "distribute", "route"]
        }
        
        # Score each agent based on keyword matches
        for agent_name, keywords in agent_mappings.items():
            score = 0
            matches = []
            for keyword in keywords:
                if keyword in all_text:
                    score += 1
                    matches.append(keyword)
            
            if score > 0:
                agent_scores[agent_name] = {
                    "score": score,
                    "matches": matches,
                    "confidence": min(score / len(keywords), 1.0)
                }
        
        # Sort agents by score
        recommended_agents = sorted(agent_scores.items(), key=lambda x: x[1]["score"], reverse=True)[:3]
        
        # Create recommendation
        if recommended_agents:
            top_agent = recommended_agents[0]
            recommendations = {
                "primary_agent": {
                    "name": top_agent[0],
                    "confidence": top_agent[1]["confidence"],
                    "reasons": top_agent[1]["matches"],
                    "score": top_agent[1]["score"]
                },
                "alternative_agents": [
                    {
                        "name": agent[0],
                        "confidence": agent[1]["confidence"],
                        "reasons": agent[1]["matches"],
                        "score": agent[1]["score"]
                    } for agent in recommended_agents[1:]
                ],
                "analysis_summary": self._generate_analysis_summary(collected_data, recommended_agents)
            }
        else:
            recommendations = {
                "primary_agent": {
                    "name": "Goal Planner Agent",
                    "confidence": 0.5,
                    "reasons": ["default recommendation for general planning"],
                    "score": 1
                },
                "alternative_agents": [],
                "analysis_summary": "Based on your requirements, I recommend starting with general planning and goal setting."
            }
        
        return {
            "stage": "AGENT_MAPPING",
            "stage_title": "Agent Recommendation",
            "recommendations": recommendations,
            "conversation_complete": True,
            "progress": 100,
            "collected_requirements": collected_data,
            "conversation_history": self.conversation_history
        }
    
    def _generate_analysis_summary(self, collected_data: Dict, recommended_agents: List) -> str:
        """Generate a summary of the analysis"""
        goals = collected_data.get("goals", [])
        constraints = collected_data.get("constraints", [])
        
        summary = f"Based on our 8-step analysis:\n\n"
        summary += f"🎯 Core Problem: {collected_data.get('first_principles', {}).get('core_problem', 'General optimization')}\n"
        summary += f"📋 Goals: {len(goals)} identified\n"
        summary += f"⚠️ Constraints: {len(constraints)} identified\n"
        summary += f"🤖 Top Agent Match: {recommended_agents[0][0]} (confidence: {recommended_agents[0][1]['confidence']:.1%})\n\n"
        summary += f"This agent is recommended because it matches your requirements for: {', '.join(recommended_agents[0][1]['matches'])}"
        
        return summary
    
    def _complete_conversation(self) -> Dict[str, Any]:
        """Complete the conversation and return final results"""
        return {
            "conversation_complete": True,
            "stage": "COMPLETED",
            "progress": 100,
            "requirements": self.conversation_state.collected_data,
            "conversation_history": self.conversation_history,
            "next_steps": "Agent mapping and creation"
        }
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get a summary of the conversation"""
        if not self.conversation_state:
            return {"error": "No active conversation"}
        
        return {
            "current_stage": self.conversation_state.stage.name,
            "progress": self.conversation_state.progress,
            "collected_data": self.conversation_state.collected_data,
            "total_responses": len(self.conversation_history),
            "stages_completed": self.conversation_state.stage.value - 1
        }

async def main():
    """Test the conversational requirement analyzer"""
    analyzer = ConversationalRequirementAnalyzer()
    
    print("🤖 Conversational Requirement Analyzer - Test Mode")
    print("=" * 60)
    
    # Start conversation
    response = analyzer.start_conversation()
    print(f"\n[Stage {response['stage_number']}/8] {response['stage_title']}")
    print(f"Progress: {response['progress']:.1f}%")
    print(f"\nAgent: {response['question']}")
    
    # Simulate user interaction
    test_inputs = [
        "I need help analyzing customer data to improve our marketing campaigns",
        "We're losing customers and don't understand why. Our conversion rates are dropping.",
        "We're a SaaS company with 50 employees, using Salesforce and Google Analytics",
        "We want to increase customer retention by 25% and improve our targeting",
        "We have a limited budget and need results within 3 months",
        "Success would be measured by retention rate and campaign ROI improvements",
        "At its core, we need to understand customer behavior patterns to make better decisions",
        "Yes, that makes perfect sense for our situation"
    ]
    
    for i, user_input in enumerate(test_inputs):
        print(f"\nUser: {user_input}")
        response = analyzer.process_user_input(user_input)
        
        if response.get("conversation_complete"):
            print(f"\n{'='*60}")
            print("🎉 CONVERSATION COMPLETE!")
            print(f"{'='*60}")
            
            recommendations = response.get("recommendations", {})
            if recommendations:
                primary = recommendations["primary_agent"]
                print(f"\n🥇 PRIMARY RECOMMENDATION:")
                print(f"Agent: {primary['name']}")
                print(f"Confidence: {primary['confidence']:.1%}")
                print(f"Reasons: {', '.join(primary['reasons'])}")
                
                if recommendations["alternative_agents"]:
                    print(f"\n🥈 ALTERNATIVES:")
                    for alt in recommendations["alternative_agents"]:
                        print(f"- {alt['name']} (confidence: {alt['confidence']:.1%})")
                
                print(f"\n📊 ANALYSIS SUMMARY:")
                print(recommendations["analysis_summary"])
            
            break
        else:
            print(f"\n[Stage {response['stage_number']}/8] {response['stage_title']}")
            print(f"Progress: {response['progress']:.1f}%")
            print(f"\nAgent: {response['question']}")

if __name__ == "__main__":
    asyncio.run(main())
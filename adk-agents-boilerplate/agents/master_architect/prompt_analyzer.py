#!/usr/bin/env python3
"""
Master Agent Prompt Analyzer Script - Integrated with Master Architect V2

Parses any user prompt, selects relevant special agents,
and optionally outputs an orchestration config for ADK.
Enhanced to work with Master Architect's first-principles approach.
"""

import re
import json
from typing import Set, List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

# -- Agent Categories --
class AgentCategory(Enum):
    PLANNING = "planning"
    REASONING = "reasoning"
    MEMORY = "memory"
    EXECUTION = "execution"
    ETHICS = "ethics"
    INTERFACE = "interface"
    COLLABORATION = "collaboration"
    CONTENT = "content"
    MONITORING = "monitoring"

# -- Agent Definitions --
@dataclass
class AgentDefinition:
    id: int
    name: str
    category: AgentCategory
    keywords: List[str]
    description: str
    capabilities: List[str]

# Enhanced Agent Map with detailed definitions
AGENTS = [
    AgentDefinition(1, "Goal Planner Agent", AgentCategory.PLANNING, 
                   ["plan", "strategy", "goal", "objective", "roadmap"],
                   "Strategic planning and goal decomposition",
                   ["goal_setting", "milestone_tracking", "resource_planning"]),
    
    AgentDefinition(2, "Reasoning Engine Agent", AgentCategory.REASONING,
                   ["logic", "reason", "analyze", "deduce", "infer"],
                   "Logical reasoning and decision making",
                   ["logical_analysis", "causal_reasoning", "hypothesis_testing"]),
    
    AgentDefinition(3, "Memory & Recall Agent", AgentCategory.MEMORY,
                   ["memory", "history", "remember", "recall", "past"],
                   "Context retention and historical analysis",
                   ["context_storage", "pattern_recognition", "experience_learning"]),
    
    AgentDefinition(4, "Self-Reflection Agent", AgentCategory.REASONING,
                   ["reflect", "improve", "optimize", "evaluate", "assess"],
                   "Performance analysis and self-improvement",
                   ["performance_metrics", "improvement_suggestions", "bias_detection"]),
    
    AgentDefinition(5, "Multimodal Interpreter Agent", AgentCategory.INTERFACE,
                   ["image", "video", "audio", "visual", "media"],
                   "Processing and understanding multimodal content",
                   ["image_analysis", "video_processing", "audio_transcription"]),
    
    AgentDefinition(6, "Sensor Interface Agent", AgentCategory.INTERFACE,
                   ["sensor", "iot", "device", "hardware", "input"],
                   "Integration with external sensors and devices",
                   ["sensor_data_processing", "device_control", "real_time_monitoring"]),
    
    AgentDefinition(7, "Context Inference Agent", AgentCategory.REASONING,
                   ["context", "understand", "interpret", "situational"],
                   "Understanding situational context and implications",
                   ["context_extraction", "implication_analysis", "ambiguity_resolution"]),
    
    AgentDefinition(8, "Task Execution Agent", AgentCategory.EXECUTION,
                   ["execute", "perform", "implement", "deploy", "run"],
                   "Executing planned tasks and operations",
                   ["task_scheduling", "execution_monitoring", "error_handling"]),
    
    AgentDefinition(9, "Script Generator Agent", AgentCategory.CONTENT,
                   ["script", "code", "generate", "write", "create"],
                   "Generating scripts, code, and automated workflows",
                   ["code_generation", "template_creation", "automation_scripting"]),
    
    AgentDefinition(10, "Interaction Manager Agent", AgentCategory.INTERFACE,
                    ["interact", "respond", "communicate", "engage"],
                    "Managing user interactions and responses",
                    ["conversation_flow", "response_generation", "engagement_tracking"]),
    
    AgentDefinition(11, "Ethics Enforcer Agent", AgentCategory.ETHICS,
                    ["ethics", "moral", "safe", "responsible", "guidelines"],
                    "Ensuring ethical guidelines and safety",
                    ["ethical_validation", "safety_checks", "compliance_monitoring"]),
    
    AgentDefinition(12, "Bias Mitigation Agent", AgentCategory.ETHICS,
                    ["bias", "fair", "inclusive", "diverse", "equitable"],
                    "Detecting and mitigating biases",
                    ["bias_detection", "fairness_analysis", "inclusive_recommendations"]),
    
    AgentDefinition(13, "Risk Assessment Agent", AgentCategory.MONITORING,
                    ["risk", "threat", "danger", "security", "vulnerability"],
                    "Identifying and assessing risks",
                    ["risk_identification", "impact_analysis", "mitigation_strategies"]),
    
    AgentDefinition(14, "Trustworthiness Monitor Agent", AgentCategory.MONITORING,
                    ["trust", "verify", "validate", "authentic", "reliable"],
                    "Monitoring and ensuring trustworthiness",
                    ["source_verification", "fact_checking", "reliability_scoring"]),
    
    AgentDefinition(15, "API Integrator Agent", AgentCategory.INTERFACE,
                    ["api", "integrate", "connect", "service", "external"],
                    "Integration with external APIs and services",
                    ["api_connection", "data_transformation", "service_orchestration"]),
    
    AgentDefinition(16, "UI Interaction Agent", AgentCategory.INTERFACE,
                    ["ui", "interface", "gui", "display", "visual"],
                    "Managing user interface interactions",
                    ["ui_generation", "interaction_handling", "visual_feedback"]),
    
    AgentDefinition(17, "User Profiling Agent", AgentCategory.PLANNING,
                    ["user", "profile", "personalize", "customize", "adapt"],
                    "Understanding and adapting to user preferences",
                    ["preference_learning", "behavior_analysis", "personalization"]),
    
    AgentDefinition(18, "Scheduler & Habit Agent", AgentCategory.EXECUTION,
                    ["schedule", "routine", "habit", "time", "calendar"],
                    "Managing schedules and building habits",
                    ["schedule_optimization", "habit_tracking", "reminder_system"]),
    
    AgentDefinition(19, "Negotiation Agent", AgentCategory.COLLABORATION,
                    ["negotiate", "compromise", "resolve", "mediate"],
                    "Handling negotiations and conflict resolution",
                    ["negotiation_strategies", "compromise_finding", "conflict_resolution"]),
    
    AgentDefinition(20, "Simulation Validator Agent", AgentCategory.MONITORING,
                    ["simulate", "test", "validate", "verify", "check"],
                    "Running simulations and validations",
                    ["scenario_simulation", "validation_testing", "performance_verification"]),
    
    AgentDefinition(21, "Brand Tone Modeling Agent", AgentCategory.CONTENT,
                    ["brand", "tone", "voice", "style", "personality"],
                    "Maintaining consistent brand voice and tone",
                    ["tone_analysis", "style_consistency", "brand_alignment"]),
    
    AgentDefinition(22, "Content Virality Predictor Agent", AgentCategory.CONTENT,
                    ["viral", "trending", "popular", "engagement", "reach"],
                    "Predicting and optimizing content virality",
                    ["virality_prediction", "engagement_optimization", "trend_analysis"]),
    
    AgentDefinition(23, "Audience Segmentation Agent", AgentCategory.PLANNING,
                    ["audience", "segment", "target", "demographic", "market"],
                    "Analyzing and segmenting audiences",
                    ["demographic_analysis", "behavior_segmentation", "targeting_strategies"]),
    
    AgentDefinition(24, "Multi-Agent Collaboration Router", AgentCategory.COLLABORATION,
                    ["coordinate", "orchestrate", "delegate", "team", "collaborate"],
                    "Coordinating multiple agents for complex tasks",
                    ["agent_coordination", "task_delegation", "workflow_orchestration"])
]

# Create lookup structures
AGENT_MAP = {agent.id: agent for agent in AGENTS}
KEYWORD_AGENT_MAP = {}
for agent in AGENTS:
    for keyword in agent.keywords:
        if keyword not in KEYWORD_AGENT_MAP:
            KEYWORD_AGENT_MAP[keyword] = []
        KEYWORD_AGENT_MAP[keyword].append(agent.id)

class PromptAnalyzer:
    """Enhanced prompt analyzer with first-principles integration"""
    
    def __init__(self):
        self.agents = AGENTS
        self.agent_map = AGENT_MAP
        self.keyword_map = KEYWORD_AGENT_MAP
    
    def parse_prompt(self, prompt: str) -> Set[int]:
        """Parse prompt and select relevant agents"""
        selected = set()
        p = prompt.lower()
        
        # Keyword matching
        for word in p.split():
            if word in self.keyword_map:
                selected.update(self.keyword_map[word])
        
        # Contextual inference
        selected = self._infer_contextual_agents(prompt, selected)
        
        # Category-based inference
        selected = self._infer_category_agents(prompt, selected)
        
        return selected
    
    def _infer_contextual_agents(self, prompt: str, selected: Set[int]) -> Set[int]:
        """Contextual reasoning for agent selection"""
        p = prompt.lower()
        
        # Timeline planning
        if re.search(r"\b\d+(-)?(week|day|month|year)\b", p) or "calendar" in p:
            selected.add(18)  # Scheduler
            selected.add(1)   # Goal Planner
        
        # Growth metrics
        if "followers" in p or re.search(r"\b\d+[kmb]?\s*(followers|users|customers)\b", p):
            selected.update([1, 22, 23])  # Goal, Virality, Audience
        
        # Content creation
        if "content" in p and any(word in p for word in ["create", "generate", "write"]):
            selected.update([9, 21, 22])  # Script, Brand, Virality
        
        # Safety and ethics
        if any(word in p for word in ["safe", "ethical", "responsible", "secure"]):
            selected.update([11, 12, 13])  # Ethics, Bias, Risk
        
        # Collaboration
        if any(word in p for word in ["team", "together", "coordinate", "multiple"]):
            selected.add(24)  # Multi-Agent Router
        
        return selected
    
    def _infer_category_agents(self, prompt: str, selected: Set[int]) -> Set[int]:
        """Ensure category coverage for comprehensive solutions"""
        categories_present = {self.agent_map[aid].category for aid in selected}
        
        # If planning task, ensure execution
        if AgentCategory.PLANNING in categories_present:
            if AgentCategory.EXECUTION not in categories_present:
                selected.add(8)  # Task Execution
        
        # If reasoning, ensure memory
        if AgentCategory.REASONING in categories_present:
            if AgentCategory.MEMORY not in categories_present:
                selected.add(3)  # Memory & Recall
        
        # Always include ethics for safety
        if AgentCategory.ETHICS not in categories_present:
            selected.add(11)  # Ethics Enforcer
        
        return selected
    
    def analyze_depth(self, prompt: str) -> str:
        """Determine if prompt needs quick or deep analysis"""
        indicators = {
            "quick": ["simple", "basic", "just", "quickly"],
            "deep": ["complex", "comprehensive", "detailed", "thorough", "strategic"]
        }
        
        p = prompt.lower()
        
        for indicator in indicators["deep"]:
            if indicator in p:
                return "deep"
        
        for indicator in indicators["quick"]:
            if indicator in p:
                return "quick"
        
        # Default based on agent count
        agent_count = len(self.parse_prompt(prompt))
        return "deep" if agent_count > 5 else "standard"
    
    def render_analysis(self, prompt: str) -> Dict[str, Any]:
        """Complete analysis with recommendations"""
        agent_ids = sorted(self.parse_prompt(prompt))
        depth = self.analyze_depth(prompt)
        
        agents_detail = []
        categories = {}
        
        for aid in agent_ids:
            agent = self.agent_map[aid]
            agents_detail.append({
                "id": agent.id,
                "name": agent.name,
                "category": agent.category.value,
                "capabilities": agent.capabilities
            })
            
            if agent.category not in categories:
                categories[agent.category] = []
            categories[agent.category].append(agent.name)
        
        return {
            "prompt": prompt,
            "analysis_depth": depth,
            "selected_agents": agents_detail,
            "agent_count": len(agent_ids),
            "categories_covered": list(categories.keys()),
            "orchestration_mode": "multi_agent" if len(agent_ids) > 3 else "single_agent",
            "recommendations": self._generate_recommendations(agent_ids, depth)
        }
    
    def _generate_recommendations(self, agent_ids: List[int], depth: str) -> List[str]:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        if len(agent_ids) > 6:
            recommendations.append("Consider phased execution due to high agent count")
        
        if depth == "deep":
            recommendations.append("Use first-principles analysis for comprehensive design")
        
        categories = {self.agent_map[aid].category for aid in agent_ids}
        if AgentCategory.MONITORING not in categories:
            recommendations.append("Add monitoring agents for production deployment")
        
        return recommendations
    
    def generate_adk_config(self, agent_ids: List[int]) -> Dict[str, Any]:
        """Generate ADK-compatible configuration"""
        config = {
            "agents": [],
            "orchestration": {
                "mode": "multi_agent" if len(agent_ids) > 1 else "single_agent",
                "coordination": "parallel" if len(agent_ids) > 3 else "sequential"
            },
            "modules": []
        }
        
        for aid in agent_ids:
            agent = self.agent_map[aid]
            config["agents"].append({
                "id": agent.id,
                "name": agent.name,
                "type": agent.category.value,
                "capabilities": agent.capabilities,
                "priority": "high" if agent.category == AgentCategory.ETHICS else "normal"
            })
        
        return config
    
    def generate_master_architect_spec(self, prompt: str) -> Dict[str, Any]:
        """Generate spec compatible with Master Architect V2"""
        analysis = self.render_analysis(prompt)
        
        return {
            "use_case": prompt,
            "analysis_mode": analysis["analysis_depth"],
            "required_capabilities": [
                cap for agent in analysis["selected_agents"] 
                for cap in agent["capabilities"]
            ],
            "suggested_modules": self._map_to_modules(analysis["selected_agents"]),
            "orchestration_pattern": analysis["orchestration_mode"],
            "safety_requirements": self._extract_safety_requirements(analysis)
        }
    
    def _map_to_modules(self, agents: List[Dict]) -> List[str]:
        """Map agents to Master Architect modules"""
        module_mapping = {
            AgentCategory.REASONING: ["reasoning_loops", "first_principles_analyzer"],
            AgentCategory.ETHICS: ["bias_detector", "ethical_scaffolding"],
            AgentCategory.COLLABORATION: ["multi_agent_orchestration"],
            AgentCategory.CONTENT: ["prompt_generator", "output_designer"],
            AgentCategory.MONITORING: ["simulation_validator", "quality_assurance"]
        }
        
        modules = set()
        for agent in agents:
            category = AgentCategory(agent["category"])
            if category in module_mapping:
                modules.update(module_mapping[category])
        
        return list(modules)
    
    def _extract_safety_requirements(self, analysis: Dict) -> Dict[str, Any]:
        """Extract safety requirements from analysis"""
        safety_agents = [
            agent for agent in analysis["selected_agents"]
            if agent["category"] in ["ethics", "monitoring"]
        ]
        
        return {
            "bias_prevention": any(11 in [a["id"] for a in safety_agents]),
            "risk_assessment": any(13 in [a["id"] for a in safety_agents]),
            "ethics_enforcement": any(12 in [a["id"] for a in safety_agents]),
            "validation_required": len(safety_agents) > 0
        }


# CLI Interface
def main():
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description="Master Agent Prompt Analyzer")
    parser.add_argument("prompt", nargs="*", help="The prompt to analyze")
    parser.add_argument("--format", choices=["table", "json", "architect"], 
                       default="table", help="Output format")
    parser.add_argument("--save", help="Save output to file")
    
    args = parser.parse_args()
    
    prompt = " ".join(args.prompt) if args.prompt else input("Enter prompt: ")
    analyzer = PromptAnalyzer()
    
    if args.format == "table":
        analysis = analyzer.render_analysis(prompt)
        print("\n" + "="*60)
        print(f"PROMPT ANALYSIS")
        print("="*60)
        print(f"Prompt: {prompt}")
        print(f"Depth: {analysis['analysis_depth']}")
        print(f"Agents: {analysis['agent_count']}")
        print(f"Mode: {analysis['orchestration_mode']}")
        print("\n" + "-"*60)
        print("SELECTED AGENTS:")
        print("-"*60)
        
        for agent in analysis['selected_agents']:
            print(f"{agent['id']:3d} | {agent['name']:<30} | {agent['category']}")
        
        print("\n" + "-"*60)
        print("RECOMMENDATIONS:")
        print("-"*60)
        for rec in analysis['recommendations']:
            print(f"• {rec}")
        
    elif args.format == "json":
        agent_ids = sorted(analyzer.parse_prompt(prompt))
        config = analyzer.generate_adk_config(agent_ids)
        output = json.dumps(config, indent=2)
        print(output)
        
    elif args.format == "architect":
        spec = analyzer.generate_master_architect_spec(prompt)
        output = json.dumps(spec, indent=2)
        print(output)
    
    if args.save:
        with open(args.save, 'w') as f:
            if args.format == "table":
                f.write(str(analysis))
            else:
                f.write(output)
        print(f"\nSaved to: {args.save}")


if __name__ == "__main__":
    main()
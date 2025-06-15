"""Advanced agent patterns for sophisticated use cases."""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from agents.master_architect.patterns.agent_patterns import AgentPattern, AgentType, PatternLibrary


class AdvancedPatternLibrary(PatternLibrary):
    """Extended pattern library with advanced agent patterns."""
    
    def _initialize_patterns(self) -> Dict[str, AgentPattern]:
        """Initialize with both base and advanced patterns."""
        # Get base patterns
        patterns = super()._initialize_patterns()
        
        # Add advanced patterns
        advanced_patterns = {
            "meta_agent_orchestrator": AgentPattern(
                name="meta_agent_orchestrator",
                display_name="Meta-Agent Orchestrator",
                description="An agent that creates, manages, and coordinates other agents dynamically",
                base_type=AgentType.LLM_AGENT,
                category="meta",
                requires_sub_agents=True,
                workflow_stages=["analyze_need", "design_agent", "deploy_agent", "monitor_performance"],
                recommended_modules=[
                    "agent_factory_module",
                    "performance_monitor",
                    "dynamic_routing",
                    "agent_lifecycle_manager"
                ],
                required_tools=["agent_builder", "deployment_manager", "metrics_collector"],
                example_uses=[
                    "Self-scaling customer service system",
                    "Adaptive research team coordinator",
                    "Dynamic workflow optimizer"
                ],
                base_instruction_template=(
                    "You are a meta-agent orchestrator. Your role is to:\n"
                    "1. Analyze incoming requests to determine agent needs\n"
                    "2. Design and deploy specialized agents when needed\n"
                    "3. Route requests to appropriate agents\n"
                    "4. Monitor agent performance and adapt as needed\n"
                    "5. Decommission underperforming agents\n\n"
                    "Available agents: {agent_registry}"
                )
            ),
            
            "consensus_decision_maker": AgentPattern(
                name="consensus_decision_maker",
                display_name="Consensus Decision Maker",
                description="Multiple specialized agents vote on decisions for higher accuracy",
                base_type=AgentType.PARALLEL_AGENT,
                category="decision",
                requires_sub_agents=True,
                workflow_stages=["gather_opinions", "evaluate_consensus", "resolve_conflicts", "final_decision"],
                recommended_modules=[
                    "voting_module",
                    "conflict_resolution",
                    "expertise_weighting",
                    "decision_audit_trail"
                ],
                example_uses=[
                    "Investment decision system",
                    "Medical diagnosis validator",
                    "Risk assessment panel"
                ],
                imports_needed=[
                    "from google.adk.agents import ParallelAgent",
                    "from typing import List, Dict, Tuple"
                ]
            ),
            
            "adaptive_learning_agent": AgentPattern(
                name="adaptive_learning_agent",
                display_name="Adaptive Learning Agent",
                description="Agent that learns from interactions and improves over time",
                base_type=AgentType.LLM_AGENT,
                category="learning",
                workflow_stages=["process_request", "evaluate_response", "update_knowledge", "optimize_behavior"],
                recommended_modules=[
                    "memory_module",
                    "learning_optimizer",
                    "feedback_analyzer",
                    "knowledge_graph",
                    "performance_tracker"
                ],
                required_tools=["vector_store", "feedback_collector", "model_fine_tuner"],
                example_uses=[
                    "Personalized assistant",
                    "Domain expert system",
                    "Customer preference learner"
                ],
                supports_memory=True,
                base_instruction_template=(
                    "You are an adaptive learning agent. Learn from each interaction to improve.\n"
                    "Track patterns, preferences, and outcomes. Continuously optimize your responses.\n"
                    "Current knowledge state: {knowledge_summary}"
                )
            ),
            
            "hierarchical_team_lead": AgentPattern(
                name="hierarchical_team_lead",
                display_name="Hierarchical Team Lead",
                description="Manages a tree-structured team of specialized agents",
                base_type=AgentType.LLM_AGENT,
                category="orchestration",
                requires_sub_agents=True,
                workflow_stages=["task_decomposition", "delegation", "coordination", "synthesis"],
                recommended_modules=[
                    "hierarchy_manager",
                    "task_decomposer",
                    "workload_balancer",
                    "result_aggregator"
                ],
                example_uses=[
                    "Complex project manager",
                    "Multi-department coordinator",
                    "Research team leader"
                ],
                base_instruction_template=(
                    "You lead a hierarchical team. Break down complex tasks and delegate:\n"
                    "{team_structure}\n"
                    "Coordinate work and synthesize results from your team."
                )
            ),
            
            "event_driven_responder": AgentPattern(
                name="event_driven_responder",
                display_name="Event-Driven Responder",
                description="Reacts to external events and webhooks in real-time",
                base_type=AgentType.LLM_AGENT,
                category="reactive",
                workflow_stages=["event_monitoring", "event_classification", "response_generation", "action_execution"],
                recommended_modules=[
                    "webhook_listener",
                    "event_classifier",
                    "priority_queue",
                    "async_executor"
                ],
                required_tools=["webhook_server", "event_store", "notification_sender"],
                example_uses=[
                    "Alert response system",
                    "Real-time monitoring bot",
                    "Automated incident handler"
                ]
            ),
            
            "multi_modal_analyzer": AgentPattern(
                name="multi_modal_analyzer",
                display_name="Multi-Modal Analyzer",
                description="Processes and analyzes text, images, audio, and video inputs",
                base_type=AgentType.SEQUENTIAL_AGENT,
                category="specialized",
                workflow_stages=["input_detection", "modal_processing", "cross_modal_analysis", "unified_output"],
                recommended_modules=[
                    "vision_module",
                    "audio_processor",
                    "video_analyzer",
                    "modal_fusion",
                    "output_formatter"
                ],
                required_tools=["image_analyzer", "audio_transcriber", "video_processor"],
                example_uses=[
                    "Content moderation system",
                    "Medical imaging analyst",
                    "Security surveillance bot"
                ],
                imports_needed=[
                    "from google.adk.agents import SequentialAgent",
                    "import cv2",
                    "import numpy as np"
                ]
            ),
            
            "rag_enhanced_expert": AgentPattern(
                name="rag_enhanced_expert",
                display_name="RAG-Enhanced Expert",
                description="Expert system with retrieval-augmented generation capabilities",
                base_type=AgentType.LLM_AGENT,
                category="knowledge",
                workflow_stages=["query_understanding", "retrieval", "augmentation", "response_generation"],
                recommended_modules=[
                    "rag_module",
                    "vector_search",
                    "document_chunker",
                    "relevance_ranker",
                    "citation_module"
                ],
                required_tools=["vector_database", "embeddings_generator", "document_loader"],
                example_uses=[
                    "Technical documentation assistant",
                    "Legal research system",
                    "Academic paper analyzer"
                ],
                base_instruction_template=(
                    "You are a {domain} expert with access to a knowledge base.\n"
                    "Always cite sources and provide accurate, contextual information.\n"
                    "Available knowledge domains: {knowledge_domains}"
                )
            ),
            
            "pipeline_orchestrator": AgentPattern(
                name="pipeline_orchestrator",
                display_name="Dynamic Pipeline Orchestrator",
                description="Creates and manages complex, branching pipelines with conditional logic",
                base_type=AgentType.SEQUENTIAL_AGENT,
                category="workflow",
                workflow_stages=["pipeline_design", "condition_evaluation", "branch_execution", "merge_results"],
                recommended_modules=[
                    "pipeline_builder",
                    "conditional_logic",
                    "branch_manager",
                    "state_machine",
                    "rollback_handler"
                ],
                example_uses=[
                    "ETL pipeline manager",
                    "CI/CD orchestrator",
                    "Data processing workflow"
                ],
                imports_needed=[
                    "from google.adk.agents import SequentialAgent",
                    "from typing import Union, Optional"
                ]
            ),
            
            "autonomous_researcher": AgentPattern(
                name="autonomous_researcher",
                display_name="Autonomous Research Agent",
                description="Conducts comprehensive research with hypothesis generation and validation",
                base_type=AgentType.LOOP_AGENT,
                category="research",
                workflow_stages=["hypothesis_generation", "research_planning", "data_collection", "analysis", "validation", "reporting"],
                recommended_modules=[
                    "hypothesis_engine",
                    "research_planner",
                    "source_validator",
                    "statistical_analyzer",
                    "report_generator",
                    "citation_manager"
                ],
                required_tools=["web_search", "academic_search", "data_analyzer", "chart_generator"],
                example_uses=[
                    "Scientific research assistant",
                    "Market research analyst",
                    "Investigative journalist bot"
                ],
                imports_needed=["from google.adk.agents import LoopAgent"],
                base_instruction_template=(
                    "You are an autonomous researcher. Generate hypotheses, "
                    "plan research, collect data, and validate findings. "
                    "Maintain scientific rigor and cite all sources."
                )
            ),
            
            "compliance_guardian": AgentPattern(
                name="compliance_guardian",
                display_name="Compliance Guardian",
                description="Ensures all operations comply with regulations and policies",
                base_type=AgentType.LLM_AGENT,
                category="governance",
                workflow_stages=["request_analysis", "compliance_check", "risk_assessment", "approval_decision"],
                recommended_modules=[
                    "regulation_database",
                    "risk_calculator",
                    "audit_logger",
                    "compliance_reporter",
                    "policy_engine"
                ],
                required_tools=["regulation_checker", "audit_trail", "report_generator"],
                example_uses=[
                    "Financial compliance system",
                    "Healthcare regulation checker",
                    "Data privacy guardian"
                ],
                base_instruction_template=(
                    "You are a compliance guardian for {domain}. "
                    "Ensure all operations comply with: {regulations}. "
                    "Log all decisions and maintain audit trails."
                )
            )
        }
        
        # Merge with base patterns
        patterns.update(advanced_patterns)
        return patterns
    
    def get_meta_patterns(self) -> List[AgentPattern]:
        """Get all meta-agent patterns."""
        return self.get_patterns_by_category("meta")
    
    def get_learning_patterns(self) -> List[AgentPattern]:
        """Get all learning/adaptive patterns."""
        return self.get_patterns_by_category("learning")
    
    def get_orchestration_patterns(self) -> List[AgentPattern]:
        """Get all orchestration patterns."""
        return self.get_patterns_by_category("orchestration")
    
    def suggest_pattern(self, description: str, requirements: Dict[str, Any]) -> List[AgentPattern]:
        """AI-powered pattern suggestion based on requirements."""
        suggestions = []
        
        # Keywords for pattern matching
        pattern_keywords = {
            "meta_agent_orchestrator": ["create agents", "manage agents", "dynamic", "self-scaling"],
            "consensus_decision_maker": ["vote", "consensus", "multiple opinions", "accuracy"],
            "adaptive_learning_agent": ["learn", "improve", "personalize", "adapt"],
            "hierarchical_team_lead": ["team", "hierarchy", "delegate", "coordinate"],
            "event_driven_responder": ["webhook", "event", "real-time", "alert"],
            "multi_modal_analyzer": ["image", "video", "audio", "multi-modal"],
            "rag_enhanced_expert": ["knowledge base", "retrieval", "documents", "citations"],
            "pipeline_orchestrator": ["pipeline", "workflow", "conditional", "branch"],
            "autonomous_researcher": ["research", "hypothesis", "investigate", "analyze"],
            "compliance_guardian": ["compliance", "regulation", "audit", "policy"]
        }
        
        # Score patterns based on keyword matches
        scores = {}
        description_lower = description.lower()
        
        for pattern_name, keywords in pattern_keywords.items():
            score = sum(1 for keyword in keywords if keyword in description_lower)
            if score > 0:
                scores[pattern_name] = score
        
        # Sort by score and return top matches
        sorted_patterns = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        for pattern_name, score in sorted_patterns[:3]:
            pattern = self.get_pattern(pattern_name)
            if pattern:
                suggestions.append(pattern)
        
        # If no matches, fall back to search
        if not suggestions:
            suggestions = self.search_patterns(description)[:3]
        
        return suggestions
    
    def combine_patterns(self, primary: AgentPattern, secondary: AgentPattern) -> AgentPattern:
        """Combine two patterns into a hybrid pattern."""
        return AgentPattern(
            name=f"{primary.name}_{secondary.name}_hybrid",
            display_name=f"{primary.display_name} + {secondary.display_name}",
            description=f"Hybrid pattern combining {primary.display_name} with {secondary.display_name}",
            base_type=primary.base_type,  # Use primary's base type
            category="hybrid",
            requires_sub_agents=primary.requires_sub_agents or secondary.requires_sub_agents,
            workflow_stages=primary.workflow_stages + secondary.workflow_stages,
            recommended_modules=list(set(primary.recommended_modules + secondary.recommended_modules)),
            required_tools=list(set(primary.required_tools + secondary.required_tools)),
            example_uses=primary.example_uses[:2] + secondary.example_uses[:2],
            supports_streaming=primary.supports_streaming and secondary.supports_streaming,
            supports_memory=primary.supports_memory or secondary.supports_memory,
            imports_needed=list(set(primary.imports_needed + secondary.imports_needed))
        )
"""Pipeline Designer Sub-Agent for Master Architect v2.0

This sub-agent specializes in designing workflow pipelines, data processing flows,
and orchestration patterns for AI agents.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple, Set
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict

from agents.master_architect.sub_agents.base_sub_agent import BaseSubAgent
from agents.master_architect.models import AgentDesignSpec

logger = logging.getLogger(__name__)


class PipelineType(str, Enum):
    """Types of pipelines."""
    LINEAR = "linear"
    BRANCHING = "branching"
    PARALLEL = "parallel"
    CONDITIONAL = "conditional"
    LOOP = "loop"
    EVENT_DRIVEN = "event_driven"
    HYBRID = "hybrid"


class NodeType(str, Enum):
    """Types of pipeline nodes."""
    INPUT = "input"
    PROCESS = "process"
    DECISION = "decision"
    TRANSFORM = "transform"
    AGGREGATE = "aggregate"
    OUTPUT = "output"
    ERROR_HANDLER = "error_handler"
    CHECKPOINT = "checkpoint"


@dataclass
class PipelineNode:
    """Represents a node in the pipeline."""
    id: str
    name: str
    type: NodeType
    description: str
    inputs: List[str] = field(default_factory=list)
    outputs: List[str] = field(default_factory=list)
    config: Dict[str, Any] = field(default_factory=dict)
    error_handling: Dict[str, Any] = field(default_factory=dict)
    retry_policy: Optional[Dict[str, Any]] = None


@dataclass
class PipelineEdge:
    """Represents an edge connecting nodes."""
    from_node: str
    to_node: str
    condition: Optional[str] = None
    transform: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Pipeline:
    """Complete pipeline specification."""
    name: str
    type: PipelineType
    description: str
    nodes: Dict[str, PipelineNode]
    edges: List[PipelineEdge]
    triggers: List[Dict[str, Any]]
    error_handling: Dict[str, Any]
    monitoring: Dict[str, Any]
    optimization_hints: List[str]
    metadata: Dict[str, Any] = field(default_factory=dict)


class PipelineDesigner(BaseSubAgent):
    """
    Designs comprehensive workflow pipelines for AI agents including
    data flows, processing stages, and orchestration patterns.
    """
    
    def __init__(self):
        super().__init__(
            name="pipeline_designer",
            capabilities=[
                "Workflow pipeline design",
                "Data flow optimization",
                "Processing stage configuration",
                "Error handling patterns",
                "Parallel processing design",
                "Event-driven workflows",
                "State management design",
                "Pipeline orchestration"
            ]
        )
        
        # Common pipeline patterns
        self.pipeline_patterns = {
            "request_response": {
                "nodes": ["validate", "process", "transform", "respond"],
                "type": PipelineType.LINEAR,
                "use_case": "Synchronous API processing"
            },
            "streaming": {
                "nodes": ["ingest", "buffer", "process", "sink"],
                "type": PipelineType.EVENT_DRIVEN,
                "use_case": "Real-time data processing"
            },
            "batch_processing": {
                "nodes": ["collect", "validate", "transform", "aggregate", "store"],
                "type": PipelineType.LINEAR,
                "use_case": "Periodic data processing"
            },
            "ml_training": {
                "nodes": ["data_prep", "feature_eng", "train", "evaluate", "deploy"],
                "type": PipelineType.CONDITIONAL,
                "use_case": "Machine learning workflows"
            },
            "multi_stage_reasoning": {
                "nodes": ["understand", "analyze", "reason", "synthesize", "respond"],
                "type": PipelineType.BRANCHING,
                "use_case": "Complex AI reasoning"
            }
        }
        
        # Node templates
        self.node_templates = {
            "llm_call": {
                "type": NodeType.PROCESS,
                "config": {
                    "model": "configurable",
                    "temperature": 0.7,
                    "max_tokens": "configurable",
                    "timeout": 30
                },
                "error_handling": {
                    "retry_count": 3,
                    "fallback_model": "available"
                }
            },
            "data_validation": {
                "type": NodeType.DECISION,
                "config": {
                    "schema": "configurable",
                    "strict": True,
                    "error_messages": "detailed"
                }
            },
            "rate_limiter": {
                "type": NodeType.PROCESS,
                "config": {
                    "requests_per_minute": 60,
                    "burst_size": 10,
                    "queue_size": 100
                }
            }
        }
    
    async def process(self, context: Any, goal: str) -> Dict[str, Any]:
        """
        Design pipeline for the agent.
        
        Args:
            context: Planning context with requirements
            goal: Pipeline design goal
            
        Returns:
            Complete pipeline design specification
        """
        logger.info(f"Designing pipeline for: {goal}")
        
        # Analyze pipeline requirements
        requirements = await self._analyze_pipeline_requirements(context, goal)
        
        # Select pipeline type
        pipeline_type = await self._select_pipeline_type(requirements, context)
        
        # Design pipeline nodes
        nodes = await self._design_pipeline_nodes(requirements, pipeline_type, context)
        
        # Create pipeline edges
        edges = await self._create_pipeline_edges(nodes, pipeline_type, requirements)
        
        # Design error handling
        error_handling = await self._design_error_handling(nodes, requirements)
        
        # Configure triggers
        triggers = await self._configure_triggers(requirements, context)
        
        # Create monitoring strategy
        monitoring = await self._create_monitoring_strategy(nodes, requirements)
        
        # Generate optimization hints
        optimization_hints = await self._generate_optimization_hints(nodes, edges, requirements)
        
        # Compile pipeline
        pipeline = Pipeline(
            name=self._generate_pipeline_name(context, goal),
            type=pipeline_type,
            description=f"Pipeline for {goal}",
            nodes=nodes,
            edges=edges,
            triggers=triggers,
            error_handling=error_handling,
            monitoring=monitoring,
            optimization_hints=optimization_hints,
            metadata={
                "version": "1.0",
                "created_by": "pipeline_designer",
                "requirements": requirements
            }
        )
        
        return {
            "pipeline": pipeline,
            "execution_plan": await self._create_execution_plan(pipeline),
            "state_management": await self._design_state_management(pipeline),
            "resource_requirements": await self._analyze_resource_requirements(pipeline),
            "recommendations": await self._generate_recommendations(pipeline, context)
        }
    
    async def _analyze_pipeline_requirements(self, context: Any, goal: str) -> Dict[str, Any]:
        """Analyze pipeline requirements from context and goal."""
        requirements = {
            "processing_type": "batch",  # batch, streaming, real-time, hybrid
            "data_volume": "moderate",  # low, moderate, high, massive
            "latency_requirements": "standard",  # low, standard, high
            "parallelism": "moderate",  # none, moderate, high, massive
            "state_management": "minimal",  # none, minimal, moderate, complex
            "error_tolerance": "standard",  # low, standard, high
            "special_features": []
        }
        
        # Analyze processing type
        if any(term in goal.lower() for term in ["real-time", "streaming", "live"]):
            requirements["processing_type"] = "streaming"
            requirements["latency_requirements"] = "low"
        elif any(term in goal.lower() for term in ["batch", "periodic", "scheduled"]):
            requirements["processing_type"] = "batch"
        
        # Check for parallelism needs
        if any(term in goal.lower() for term in ["parallel", "concurrent", "distributed"]):
            requirements["parallelism"] = "high"
        elif any(term in goal.lower() for term in ["scale", "high-volume"]):
            requirements["parallelism"] = "massive"
        
        # State management needs
        if any(term in goal.lower() for term in ["stateful", "context", "session"]):
            requirements["state_management"] = "complex"
        elif any(term in goal.lower() for term in ["conversation", "multi-turn"]):
            requirements["state_management"] = "moderate"
        
        # Special features
        if "machine learning" in goal.lower() or "ml" in goal.lower():
            requirements["special_features"].append("ml_pipeline")
        if "event" in goal.lower():
            requirements["special_features"].append("event_driven")
        if "conditional" in goal.lower() or "decision" in goal.lower():
            requirements["special_features"].append("conditional_logic")
        
        # Extract from context
        if hasattr(context, 'discovered_requirements'):
            discovered = context.discovered_requirements
            if discovered.get('high_volume'):
                requirements["data_volume"] = "high"
            if discovered.get('low_latency'):
                requirements["latency_requirements"] = "low"
        
        return requirements
    
    async def _select_pipeline_type(self, 
                                  requirements: Dict[str, Any],
                                  context: Any) -> PipelineType:
        """Select appropriate pipeline type."""
        # Check special features first
        if "event_driven" in requirements["special_features"]:
            return PipelineType.EVENT_DRIVEN
        
        if "conditional_logic" in requirements["special_features"]:
            return PipelineType.CONDITIONAL
        
        # Based on processing needs
        if requirements["parallelism"] in ["high", "massive"]:
            return PipelineType.PARALLEL
        
        if requirements["processing_type"] == "streaming":
            return PipelineType.EVENT_DRIVEN
        
        if requirements["state_management"] == "complex":
            return PipelineType.BRANCHING
        
        # Check for specific patterns in context
        if hasattr(context, 'design_spec') and context.design_spec.core_tasks:
            tasks = context.design_spec.core_tasks
            if len(tasks) > 5 and any("then" in task for task in tasks):
                return PipelineType.BRANCHING
        
        # Default to linear for simple cases
        return PipelineType.LINEAR
    
    async def _design_pipeline_nodes(self,
                                   requirements: Dict[str, Any],
                                   pipeline_type: PipelineType,
                                   context: Any) -> Dict[str, PipelineNode]:
        """Design pipeline nodes based on requirements."""
        nodes = {}
        
        # Always start with input node
        nodes["input"] = PipelineNode(
            id="input",
            name="Input Handler",
            type=NodeType.INPUT,
            description="Receives and validates input",
            outputs=["raw_input"],
            config={
                "validation": "schema-based",
                "timeout": 5,
                "max_size": "10MB"
            }
        )
        
        # Add validation node if needed
        if requirements["error_tolerance"] != "low":
            nodes["validate"] = PipelineNode(
                id="validate",
                name="Input Validator",
                type=NodeType.DECISION,
                description="Validates input against schema",
                inputs=["raw_input"],
                outputs=["validated_input", "validation_errors"],
                config=self.node_templates["data_validation"]["config"]
            )
        
        # Add processing nodes based on context
        if hasattr(context, 'design_spec') and context.design_spec.core_tasks:
            for i, task in enumerate(context.design_spec.core_tasks[:10]):  # Limit to 10
                node_id = f"process_{i}"
                nodes[node_id] = PipelineNode(
                    id=node_id,
                    name=f"Process: {task[:30]}",
                    type=NodeType.PROCESS,
                    description=task,
                    inputs=[f"input_{i}"],
                    outputs=[f"output_{i}"],
                    config={
                        "task": task,
                        "timeout": 30,
                        "retries": 3
                    }
                )
        else:
            # Add generic processing nodes
            if "ml_pipeline" in requirements["special_features"]:
                # ML-specific nodes
                nodes.update(self._create_ml_pipeline_nodes())
            else:
                # Generic processing
                nodes["process_main"] = PipelineNode(
                    id="process_main",
                    name="Main Processing",
                    type=NodeType.PROCESS,
                    description="Core processing logic",
                    inputs=["validated_input"],
                    outputs=["processed_data"],
                    config={
                        "processor": "configurable",
                        "timeout": 60
                    }
                )
        
        # Add transformation nodes if needed
        if pipeline_type in [PipelineType.BRANCHING, PipelineType.CONDITIONAL]:
            nodes["transform"] = PipelineNode(
                id="transform",
                name="Data Transformer",
                type=NodeType.TRANSFORM,
                description="Transforms data between stages",
                inputs=["processed_data"],
                outputs=["transformed_data"],
                config={
                    "transformations": ["normalize", "enrich", "format"]
                }
            )
        
        # Add aggregation for parallel pipelines
        if pipeline_type == PipelineType.PARALLEL:
            nodes["aggregate"] = PipelineNode(
                id="aggregate",
                name="Result Aggregator",
                type=NodeType.AGGREGATE,
                description="Aggregates parallel processing results",
                inputs=["parallel_results"],
                outputs=["aggregated_result"],
                config={
                    "strategy": "merge",
                    "conflict_resolution": "latest"
                }
            )
        
        # Always end with output node
        nodes["output"] = PipelineNode(
            id="output",
            name="Output Handler",
            type=NodeType.OUTPUT,
            description="Formats and delivers output",
            inputs=["final_result"],
            outputs=[],
            config={
                "format": "json",
                "compression": "optional",
                "delivery": "synchronous"
            }
        )
        
        # Add error handler
        nodes["error_handler"] = PipelineNode(
            id="error_handler",
            name="Error Handler",
            type=NodeType.ERROR_HANDLER,
            description="Handles pipeline errors",
            inputs=["error"],
            outputs=["error_response"],
            error_handling={
                "log_errors": True,
                "notify": True,
                "fallback": "graceful"
            }
        )
        
        # Add checkpoints for long pipelines
        if len(nodes) > 10 or requirements["data_volume"] in ["high", "massive"]:
            checkpoint_positions = [len(nodes) // 3, 2 * len(nodes) // 3]
            for i, pos in enumerate(checkpoint_positions):
                nodes[f"checkpoint_{i}"] = PipelineNode(
                    id=f"checkpoint_{i}",
                    name=f"Checkpoint {i+1}",
                    type=NodeType.CHECKPOINT,
                    description="Saves intermediate state",
                    config={
                        "storage": "persistent",
                        "ttl": "1 hour"
                    }
                )
        
        return nodes
    
    async def _create_pipeline_edges(self,
                                   nodes: Dict[str, PipelineNode],
                                   pipeline_type: PipelineType,
                                   requirements: Dict[str, Any]) -> List[PipelineEdge]:
        """Create edges connecting pipeline nodes."""
        edges = []
        
        # Get node list (excluding error handler)
        node_list = [n for n in nodes.keys() if n != "error_handler"]
        
        if pipeline_type == PipelineType.LINEAR:
            # Simple linear flow
            for i in range(len(node_list) - 1):
                edges.append(PipelineEdge(
                    from_node=node_list[i],
                    to_node=node_list[i + 1]
                ))
        
        elif pipeline_type == PipelineType.BRANCHING:
            # Create branching logic
            edges.append(PipelineEdge(from_node="input", to_node="validate"))
            
            # Branch after validation
            edges.extend([
                PipelineEdge(
                    from_node="validate",
                    to_node="process_main",
                    condition="validation_success"
                ),
                PipelineEdge(
                    from_node="validate",
                    to_node="error_handler",
                    condition="validation_failure"
                )
            ])
            
            # Continue main flow
            if "transform" in nodes:
                edges.append(PipelineEdge(from_node="process_main", to_node="transform"))
                edges.append(PipelineEdge(from_node="transform", to_node="output"))
            else:
                edges.append(PipelineEdge(from_node="process_main", to_node="output"))
        
        elif pipeline_type == PipelineType.PARALLEL:
            # Parallel processing paths
            edges.append(PipelineEdge(from_node="input", to_node="validate"))
            
            # Fan out to parallel processes
            process_nodes = [n for n in nodes.keys() if n.startswith("process_")]
            for process_node in process_nodes:
                edges.append(PipelineEdge(
                    from_node="validate",
                    to_node=process_node,
                    metadata={"parallel": True}
                ))
            
            # Fan in to aggregator
            if "aggregate" in nodes:
                for process_node in process_nodes:
                    edges.append(PipelineEdge(
                        from_node=process_node,
                        to_node="aggregate"
                    ))
                edges.append(PipelineEdge(from_node="aggregate", to_node="output"))
        
        elif pipeline_type == PipelineType.CONDITIONAL:
            # Conditional flow with decision points
            edges.append(PipelineEdge(from_node="input", to_node="validate"))
            
            # Add conditional branches
            if "process_0" in nodes:
                edges.extend([
                    PipelineEdge(
                        from_node="validate",
                        to_node="process_0",
                        condition="condition_a"
                    ),
                    PipelineEdge(
                        from_node="validate",
                        to_node="process_1" if "process_1" in nodes else "output",
                        condition="condition_b"
                    )
                ])
        
        elif pipeline_type == PipelineType.EVENT_DRIVEN:
            # Event-based connections
            edges.append(PipelineEdge(
                from_node="input",
                to_node="validate",
                metadata={"trigger": "on_event"}
            ))
            
            # Event handlers
            for node_id in nodes:
                if node_id.startswith("process_"):
                    edges.append(PipelineEdge(
                        from_node="validate",
                        to_node=node_id,
                        metadata={"event_type": f"event_{node_id}"}
                    ))
        
        # Add error edges from all nodes
        for node_id in nodes:
            if node_id != "error_handler":
                edges.append(PipelineEdge(
                    from_node=node_id,
                    to_node="error_handler",
                    condition="on_error",
                    metadata={"error_flow": True}
                ))
        
        return edges
    
    async def _design_error_handling(self,
                                   nodes: Dict[str, PipelineNode],
                                   requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Design comprehensive error handling strategy."""
        error_handling = {
            "global_strategy": "graceful_degradation",
            "error_types": {},
            "retry_policies": {},
            "fallback_mechanisms": {},
            "monitoring": {}
        }
        
        # Define error types and handlers
        error_handling["error_types"] = {
            "validation_error": {
                "handler": "return_error_response",
                "log_level": "warning",
                "user_message": "Invalid input provided"
            },
            "processing_error": {
                "handler": "retry_with_backoff",
                "log_level": "error",
                "user_message": "Processing failed, retrying..."
            },
            "timeout_error": {
                "handler": "circuit_breaker",
                "log_level": "error",
                "user_message": "Request timed out"
            },
            "rate_limit_error": {
                "handler": "queue_and_retry",
                "log_level": "warning",
                "user_message": "Rate limit reached, queued for processing"
            }
        }
        
        # Retry policies based on requirements
        if requirements["error_tolerance"] == "high":
            error_handling["retry_policies"] = {
                "default": {
                    "max_retries": 5,
                    "backoff": "exponential",
                    "initial_delay": 1,
                    "max_delay": 60
                },
                "critical": {
                    "max_retries": 10,
                    "backoff": "exponential_jitter",
                    "initial_delay": 2,
                    "max_delay": 300
                }
            }
        else:
            error_handling["retry_policies"] = {
                "default": {
                    "max_retries": 3,
                    "backoff": "linear",
                    "delay": 5
                }
            }
        
        # Fallback mechanisms
        error_handling["fallback_mechanisms"] = {
            "llm_failure": "use_cached_response_or_simpler_model",
            "service_unavailable": "queue_for_later_processing",
            "data_corruption": "use_last_known_good_state"
        }
        
        # Monitoring and alerting
        error_handling["monitoring"] = {
            "error_rate_threshold": 0.05 if requirements["error_tolerance"] == "low" else 0.1,
            "alert_channels": ["logging", "metrics", "notifications"],
            "error_aggregation": "5_minute_window",
            "detailed_logging": True
        }
        
        return error_handling
    
    async def _configure_triggers(self,
                                requirements: Dict[str, Any],
                                context: Any) -> List[Dict[str, Any]]:
        """Configure pipeline triggers."""
        triggers = []
        
        # Based on processing type
        if requirements["processing_type"] == "streaming":
            triggers.append({
                "type": "stream",
                "source": "message_queue",
                "config": {
                    "topics": ["input_topic"],
                    "consumer_group": "pipeline_consumers",
                    "auto_commit": True
                }
            })
        
        elif requirements["processing_type"] == "batch":
            triggers.append({
                "type": "schedule",
                "schedule": "0 */6 * * *",  # Every 6 hours
                "config": {
                    "timezone": "UTC",
                    "retry_on_failure": True
                }
            })
        
        elif requirements["processing_type"] == "real-time":
            triggers.append({
                "type": "webhook",
                "endpoint": "/pipeline/trigger",
                "config": {
                    "authentication": "bearer_token",
                    "rate_limit": "1000/minute"
                }
            })
        
        # Event-driven triggers
        if "event_driven" in requirements["special_features"]:
            triggers.append({
                "type": "event",
                "events": ["data_available", "user_action", "system_event"],
                "config": {
                    "event_bus": "cloud_events",
                    "filter": "configurable"
                }
            })
        
        # Add manual trigger option
        triggers.append({
            "type": "manual",
            "config": {
                "require_approval": False,
                "allowed_roles": ["admin", "operator"]
            }
        })
        
        return triggers
    
    async def _create_monitoring_strategy(self,
                                        nodes: Dict[str, PipelineNode],
                                        requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Create monitoring strategy for the pipeline."""
        monitoring = {
            "metrics": {},
            "logging": {},
            "tracing": {},
            "alerting": {},
            "dashboards": []
        }
        
        # Define metrics
        monitoring["metrics"] = {
            "pipeline_level": [
                "execution_time",
                "success_rate",
                "error_rate",
                "throughput"
            ],
            "node_level": [
                "processing_time",
                "input_output_ratio",
                "resource_usage",
                "queue_depth"
            ],
            "custom": []
        }
        
        # Add custom metrics based on pipeline type
        if requirements["processing_type"] == "streaming":
            monitoring["metrics"]["custom"].extend([
                "event_lag",
                "backpressure",
                "checkpoint_frequency"
            ])
        
        # Logging configuration
        monitoring["logging"] = {
            "level": "INFO",
            "structured": True,
            "correlation_id": True,
            "sensitive_data_masking": True,
            "retention": "30_days"
        }
        
        # Distributed tracing
        monitoring["tracing"] = {
            "enabled": True,
            "sampling_rate": 0.1 if requirements["data_volume"] == "massive" else 1.0,
            "propagation": "w3c_trace_context",
            "backends": ["jaeger", "cloud_trace"]
        }
        
        # Alerting rules
        monitoring["alerting"] = {
            "rules": [
                {
                    "name": "high_error_rate",
                    "condition": "error_rate > 0.05",
                    "window": "5m",
                    "severity": "critical"
                },
                {
                    "name": "slow_processing",
                    "condition": "p95_latency > 5s",
                    "window": "10m",
                    "severity": "warning"
                },
                {
                    "name": "pipeline_stalled",
                    "condition": "throughput == 0",
                    "window": "5m",
                    "severity": "critical"
                }
            ],
            "channels": ["email", "slack", "pagerduty"]
        }
        
        # Dashboard configuration
        monitoring["dashboards"] = [
            {
                "name": "Pipeline Overview",
                "panels": ["throughput", "latency", "error_rate", "active_nodes"]
            },
            {
                "name": "Node Performance",
                "panels": ["node_latency_heatmap", "resource_usage", "queue_depths"]
            },
            {
                "name": "Error Analysis",
                "panels": ["error_types", "error_trends", "failed_nodes"]
            }
        ]
        
        return monitoring
    
    async def _generate_optimization_hints(self,
                                         nodes: Dict[str, PipelineNode],
                                         edges: List[PipelineEdge],
                                         requirements: Dict[str, Any]) -> List[str]:
        """Generate optimization hints for the pipeline."""
        hints = []
        
        # Parallelization opportunities
        parallel_candidates = self._find_parallelizable_nodes(nodes, edges)
        if parallel_candidates:
            hints.append(f"Consider parallelizing nodes: {', '.join(parallel_candidates)}")
        
        # Caching opportunities
        if len(nodes) > 5:
            hints.append("Implement caching between expensive operations")
        
        # Batch processing
        if requirements["data_volume"] in ["high", "massive"]:
            hints.append("Use batch processing to improve throughput")
            hints.append("Consider implementing backpressure mechanisms")
        
        # Resource optimization
        if requirements["latency_requirements"] == "low":
            hints.append("Pre-warm resources for low latency")
            hints.append("Use connection pooling for external services")
        
        # State management
        if requirements["state_management"] in ["moderate", "complex"]:
            hints.append("Use distributed state store for scalability")
            hints.append("Implement state snapshots for recovery")
        
        # Pipeline-specific optimizations
        process_nodes = [n for n in nodes.values() if n.type == NodeType.PROCESS]
        if len(process_nodes) > 3:
            hints.append("Consider using a workflow engine for complex orchestration")
        
        # Error handling optimization
        if requirements["error_tolerance"] == "high":
            hints.append("Implement circuit breakers for external dependencies")
            hints.append("Use bulkhead pattern to isolate failures")
        
        return hints
    
    async def _create_execution_plan(self, pipeline: Pipeline) -> Dict[str, Any]:
        """Create detailed execution plan for the pipeline."""
        plan = {
            "execution_order": [],
            "parallelization_groups": [],
            "resource_allocation": {},
            "estimated_duration": {},
            "optimization_opportunities": []
        }
        
        # Determine execution order using topological sort
        execution_order = self._topological_sort(pipeline.nodes, pipeline.edges)
        plan["execution_order"] = execution_order
        
        # Identify parallelization groups
        parallel_groups = self._identify_parallel_groups(pipeline.nodes, pipeline.edges)
        plan["parallelization_groups"] = parallel_groups
        
        # Resource allocation
        for node_id, node in pipeline.nodes.items():
            if node.type == NodeType.PROCESS:
                plan["resource_allocation"][node_id] = {
                    "cpu": "1 core",
                    "memory": "2GB",
                    "timeout": node.config.get("timeout", 30)
                }
            elif node.type == NodeType.AGGREGATE:
                plan["resource_allocation"][node_id] = {
                    "cpu": "2 cores",
                    "memory": "4GB",
                    "timeout": 60
                }
        
        # Estimate duration
        for node_id in execution_order:
            node = pipeline.nodes[node_id]
            if node.type == NodeType.PROCESS:
                plan["estimated_duration"][node_id] = "5-30s"
            elif node.type == NodeType.TRANSFORM:
                plan["estimated_duration"][node_id] = "1-5s"
            else:
                plan["estimated_duration"][node_id] = "<1s"
        
        return plan
    
    async def _design_state_management(self, pipeline: Pipeline) -> Dict[str, Any]:
        """Design state management for the pipeline."""
        state_management = {
            "state_store": "distributed_cache",
            "persistence": "optional",
            "state_schema": {},
            "checkpoint_strategy": {},
            "recovery_mechanism": {}
        }
        
        # Define state schema
        state_management["state_schema"] = {
            "pipeline_state": {
                "execution_id": "string",
                "status": "enum[running, paused, completed, failed]",
                "current_node": "string",
                "start_time": "timestamp",
                "context": "object"
            },
            "node_state": {
                "node_id": "string",
                "status": "enum[pending, running, completed, failed]",
                "input_data": "object",
                "output_data": "object",
                "error": "object"
            }
        }
        
        # Checkpoint strategy
        checkpoint_nodes = [n for n in pipeline.nodes.values() if n.type == NodeType.CHECKPOINT]
        if checkpoint_nodes:
            state_management["checkpoint_strategy"] = {
                "frequency": "after_critical_nodes",
                "storage": "persistent",
                "retention": "24_hours",
                "compression": True
            }
        
        # Recovery mechanism
        state_management["recovery_mechanism"] = {
            "strategy": "resume_from_checkpoint",
            "max_recovery_attempts": 3,
            "recovery_timeout": 300,
            "cleanup_on_success": True
        }
        
        return state_management
    
    async def _analyze_resource_requirements(self, pipeline: Pipeline) -> Dict[str, Any]:
        """Analyze resource requirements for the pipeline."""
        requirements = {
            "compute": {
                "total_cores": 0,
                "total_memory": 0,
                "peak_cores": 0,
                "peak_memory": 0
            },
            "storage": {
                "state_storage": "10GB",
                "temporary_storage": "50GB",
                "persistent_storage": "100GB"
            },
            "network": {
                "bandwidth": "moderate",
                "connections": len(pipeline.nodes) * 2
            },
            "external_services": []
        }
        
        # Calculate compute requirements
        parallel_groups = self._identify_parallel_groups(pipeline.nodes, pipeline.edges)
        
        for group in parallel_groups:
            group_cores = 0
            group_memory = 0
            
            for node_id in group:
                node = pipeline.nodes[node_id]
                if node.type == NodeType.PROCESS:
                    group_cores += 1
                    group_memory += 2  # GB
                elif node.type == NodeType.AGGREGATE:
                    group_cores += 2
                    group_memory += 4  # GB
            
            requirements["compute"]["peak_cores"] = max(
                requirements["compute"]["peak_cores"], 
                group_cores
            )
            requirements["compute"]["peak_memory"] = max(
                requirements["compute"]["peak_memory"], 
                group_memory
            )
        
        requirements["compute"]["total_cores"] = requirements["compute"]["peak_cores"]
        requirements["compute"]["total_memory"] = requirements["compute"]["peak_memory"]
        
        # Identify external services
        for node in pipeline.nodes.values():
            if "llm" in node.config.get("processor", "").lower():
                requirements["external_services"].append("LLM API")
            if "database" in str(node.config):
                requirements["external_services"].append("Database")
        
        return requirements
    
    async def _generate_recommendations(self, 
                                      pipeline: Pipeline,
                                      context: Any) -> List[str]:
        """Generate pipeline design recommendations."""
        recommendations = []
        
        # Type-specific recommendations
        if pipeline.type == PipelineType.PARALLEL:
            recommendations.append(
                "Implement work stealing for optimal parallel execution"
            )
            recommendations.append(
                "Monitor for data skew in parallel branches"
            )
        
        elif pipeline.type == PipelineType.EVENT_DRIVEN:
            recommendations.append(
                "Use event deduplication to prevent duplicate processing"
            )
            recommendations.append(
                "Implement event ordering guarantees if required"
            )
        
        # Complexity-based recommendations
        if len(pipeline.nodes) > 15:
            recommendations.append(
                "Consider breaking into smaller sub-pipelines for maintainability"
            )
            recommendations.append(
                "Implement comprehensive integration testing"
            )
        
        # Performance recommendations
        long_running_nodes = [n for n in pipeline.nodes.values() 
                             if n.config.get("timeout", 0) > 60]
        if long_running_nodes:
            recommendations.append(
                "Implement progress reporting for long-running operations"
            )
            recommendations.append(
                "Consider async processing for time-consuming tasks"
            )
        
        # Error handling recommendations
        if pipeline.error_handling.get("retry_policies", {}).get("default", {}).get("max_retries", 0) > 5:
            recommendations.append(
                "Implement exponential backoff with jitter for retries"
            )
            recommendations.append(
                "Add circuit breakers to prevent cascade failures"
            )
        
        # Monitoring recommendations
        if pipeline.monitoring.get("metrics", {}).get("custom", []):
            recommendations.append(
                "Set up custom dashboards for pipeline-specific metrics"
            )
            recommendations.append(
                "Implement SLO monitoring for critical paths"
            )
        
        return recommendations
    
    # Helper methods
    
    def _create_ml_pipeline_nodes(self) -> Dict[str, PipelineNode]:
        """Create nodes for ML pipeline."""
        return {
            "data_prep": PipelineNode(
                id="data_prep",
                name="Data Preparation",
                type=NodeType.PROCESS,
                description="Prepare and clean training data",
                outputs=["prepared_data"],
                config={
                    "operations": ["clean", "normalize", "split"],
                    "validation": True
                }
            ),
            "feature_eng": PipelineNode(
                id="feature_eng",
                name="Feature Engineering",
                type=NodeType.TRANSFORM,
                description="Engineer features for model",
                inputs=["prepared_data"],
                outputs=["features"],
                config={
                    "techniques": ["encoding", "scaling", "selection"]
                }
            ),
            "train": PipelineNode(
                id="train",
                name="Model Training",
                type=NodeType.PROCESS,
                description="Train ML model",
                inputs=["features"],
                outputs=["model", "metrics"],
                config={
                    "algorithm": "configurable",
                    "hyperparameters": "configurable",
                    "validation": "cross_validation"
                }
            ),
            "evaluate": PipelineNode(
                id="evaluate",
                name="Model Evaluation",
                type=NodeType.DECISION,
                description="Evaluate model performance",
                inputs=["model", "metrics"],
                outputs=["evaluation_result"],
                config={
                    "thresholds": {"accuracy": 0.9, "f1": 0.85},
                    "tests": ["performance", "fairness", "robustness"]
                }
            )
        }
    
    def _find_parallelizable_nodes(self, 
                                  nodes: Dict[str, PipelineNode],
                                  edges: List[PipelineEdge]) -> List[str]:
        """Find nodes that can be parallelized."""
        # Build adjacency lists
        incoming = defaultdict(list)
        outgoing = defaultdict(list)
        
        for edge in edges:
            if not edge.metadata.get("error_flow"):
                incoming[edge.to_node].append(edge.from_node)
                outgoing[edge.from_node].append(edge.to_node)
        
        # Find nodes with same parent and no dependencies between them
        parallelizable = []
        
        for node_id in nodes:
            siblings = []
            if node_id in incoming:
                parent = incoming[node_id][0] if incoming[node_id] else None
                if parent:
                    # Find siblings (same parent)
                    siblings = [n for n in outgoing.get(parent, []) if n != node_id]
                    
                    # Check if they can be parallel (no dependencies between them)
                    can_parallel = True
                    for sibling in siblings:
                        if sibling in incoming.get(node_id, []) or node_id in incoming.get(sibling, []):
                            can_parallel = False
                            break
                    
                    if can_parallel and siblings:
                        parallelizable.append(node_id)
        
        return parallelizable
    
    def _topological_sort(self, 
                         nodes: Dict[str, PipelineNode],
                         edges: List[PipelineEdge]) -> List[str]:
        """Perform topological sort on pipeline nodes."""
        # Build adjacency list
        graph = defaultdict(list)
        in_degree = defaultdict(int)
        
        for node_id in nodes:
            in_degree[node_id] = 0
        
        for edge in edges:
            if not edge.metadata.get("error_flow"):
                graph[edge.from_node].append(edge.to_node)
                in_degree[edge.to_node] += 1
        
        # Find nodes with no incoming edges
        queue = [node for node in nodes if in_degree[node] == 0]
        result = []
        
        while queue:
            node = queue.pop(0)
            result.append(node)
            
            # Reduce in-degree for neighbors
            for neighbor in graph[node]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        return result
    
    def _identify_parallel_groups(self,
                                nodes: Dict[str, PipelineNode],
                                edges: List[PipelineEdge]) -> List[List[str]]:
        """Identify groups of nodes that can execute in parallel."""
        # Build dependency information
        dependencies = defaultdict(set)
        dependents = defaultdict(set)
        
        for edge in edges:
            if not edge.metadata.get("error_flow"):
                dependencies[edge.to_node].add(edge.from_node)
                dependents[edge.from_node].add(edge.to_node)
        
        # Group nodes by their dependencies
        groups = []
        processed = set()
        
        for node_id in self._topological_sort(nodes, edges):
            if node_id not in processed:
                # Find all nodes with same dependencies
                group = [node_id]
                node_deps = dependencies[node_id]
                
                for other_id in nodes:
                    if other_id != node_id and other_id not in processed:
                        if dependencies[other_id] == node_deps:
                            # Check they don't depend on each other
                            if other_id not in dependents[node_id] and node_id not in dependents[other_id]:
                                group.append(other_id)
                
                groups.append(group)
                processed.update(group)
        
        return groups
    
    def _generate_pipeline_name(self, context: Any, goal: str) -> str:
        """Generate a descriptive pipeline name."""
        if hasattr(context, 'design_spec') and context.design_spec.name:
            base_name = context.design_spec.name
        else:
            # Extract key words from goal
            words = goal.lower().split()
            key_words = [w for w in words if len(w) > 4 and w not in 
                        ["pipeline", "workflow", "process", "create", "design"]]
            base_name = "_".join(key_words[:3]) or "agent"
        
        return f"{base_name}_pipeline"
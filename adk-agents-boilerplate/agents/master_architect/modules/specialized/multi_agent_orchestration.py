"""Multi-Agent Orchestration System for coordinating multiple agents."""

import logging
from typing import Dict, Any, List, Optional, Tuple, Callable, Set
import json
import asyncio
import time
import uuid
from collections import defaultdict, deque
from enum import Enum
from agents.master_architect.modules.base_module import BaseModule

logger = logging.getLogger(__name__)


class OrchestrationPattern(Enum):
    """Supported orchestration patterns."""
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    HIERARCHICAL = "hierarchical"
    PIPELINE = "pipeline"
    CONSENSUS = "consensus"
    ROUND_ROBIN = "round_robin"
    SCATTER_GATHER = "scatter_gather"


class MultiAgentOrchestration(BaseModule):
    """Orchestrates multiple agents to work together on complex tasks."""
    
    def __init__(self):
        super().__init__()
        self.name = "multi_agent_orchestration"
        self.description = "Coordinate multiple agents with task distribution, communication, and result aggregation"
        self.dependencies = ["networkx>=3.0", "aioredis>=2.0.0"]
        self.imports = ["logging", "json", "asyncio", "time", "uuid", "collections", "enum", "typing", "functools"]
    
    def generate_code(self, config: Dict[str, Any]) -> str:
        """Generate multi-agent orchestration code."""
        enable_task_distribution = config.get('enable_task_distribution', True)
        enable_communication_bus = config.get('enable_communication_bus', True)
        enable_result_aggregation = config.get('enable_result_aggregation', True)
        enable_conflict_resolution = config.get('enable_conflict_resolution', True)
        supported_patterns = config.get('supported_patterns', ['sequential', 'parallel', 'pipeline'])
        
        return f'''
    # Multi-Agent Orchestration Module
    
    def _initialize_multi_agent_orchestration(self):
        """Initialize multi-agent orchestration components."""
        self.enable_task_distribution = {enable_task_distribution}
        self.enable_communication_bus = {enable_communication_bus}
        self.enable_result_aggregation = {enable_result_aggregation}
        self.enable_conflict_resolution = {enable_conflict_resolution}
        self.supported_patterns = {supported_patterns}
        
        # Agent registry
        self.registered_agents = {{}}
        self.agent_capabilities = defaultdict(set)
        self.agent_workloads = defaultdict(int)
        self.agent_performance = defaultdict(lambda: {{"success_rate": 1.0, "avg_time": 0.0}})
        
        # Orchestration components
        self.orchestrations = {{}}
        self.task_queues = defaultdict(asyncio.Queue)
        self.result_buffers = defaultdict(list)
        self.communication_channels = defaultdict(asyncio.Queue)
        
        # Conflict resolution
        self.conflict_resolvers = self._initialize_conflict_resolvers()
        self.consensus_mechanisms = self._initialize_consensus_mechanisms()
        
        # Performance tracking
        self.orchestration_metrics = defaultdict(dict)
        
        logger.info(f"Multi-agent orchestration initialized with patterns: {{self.supported_patterns}}")
    
    def _initialize_conflict_resolvers(self) -> Dict[str, Callable]:
        """Initialize conflict resolution strategies."""
        return {{
            "voting": self._resolve_by_voting,
            "weighted_voting": self._resolve_by_weighted_voting,
            "expert_opinion": self._resolve_by_expert_opinion,
            "confidence_based": self._resolve_by_confidence,
            "average": self._resolve_by_average,
            "merge": self._resolve_by_merge
        }}
    
    def _initialize_consensus_mechanisms(self) -> Dict[str, Dict[str, Any]]:
        """Initialize consensus mechanisms."""
        return {{
            "simple_majority": {{
                "threshold": 0.5,
                "min_participants": 2,
                "timeout": 30
            }},
            "super_majority": {{
                "threshold": 0.67,
                "min_participants": 3,
                "timeout": 60
            }},
            "unanimous": {{
                "threshold": 1.0,
                "min_participants": 2,
                "timeout": 120
            }},
            "quorum": {{
                "threshold": 0.51,
                "min_participants": 3,
                "quorum_size": 0.6
            }}
        }}
    
    async def register_agent(self, agent_config: Dict[str, Any]) -> Dict[str, Any]:
        """Register an agent for orchestration.
        
        Args:
            agent_config: Agent configuration including capabilities
            
        Returns:
            Dict containing registration details
        """
        agent_id = agent_config.get("id", str(uuid.uuid4()))
        
        # Create agent entry
        agent = {{
            "id": agent_id,
            "name": agent_config.get("name", f"agent_{{agent_id[:8]}}"),
            "type": agent_config.get("type", "generic"),
            "capabilities": set(agent_config.get("capabilities", [])),
            "status": "available",
            "registered_at": time.time(),
            "metadata": agent_config.get("metadata", {{}})
        }}
        
        # Register agent
        self.registered_agents[agent_id] = agent
        
        # Update capability index
        for capability in agent["capabilities"]:
            self.agent_capabilities[capability].add(agent_id)
        
        logger.info(f"Registered agent {{agent_id}} with capabilities: {{agent['capabilities']}}")
        
        return {{
            "agent_id": agent_id,
            "status": "registered",
            "capabilities": list(agent["capabilities"])
        }}
    
    async def create_orchestration(self, orchestration_config: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new orchestration for coordinating agents.
        
        Args:
            orchestration_config: Configuration for the orchestration
            
        Returns:
            Dict containing orchestration details
        """
        orchestration_id = str(uuid.uuid4())
        pattern = orchestration_config.get("pattern", "parallel")
        
        if pattern not in self.supported_patterns:
            return {{"error": f"Unsupported pattern: {{pattern}}"}}
        
        # Create orchestration
        orchestration = {{
            "id": orchestration_id,
            "name": orchestration_config.get("name", f"orch_{{orchestration_id[:8]}}"),
            "pattern": pattern,
            "agents": orchestration_config.get("agents", []),
            "tasks": [],
            "status": "created",
            "created_at": time.time(),
            "config": orchestration_config
        }}
        
        # Validate agents
        for agent_id in orchestration["agents"]:
            if agent_id not in self.registered_agents:
                return {{"error": f"Agent {{agent_id}} not registered"}}
        
        # Store orchestration
        self.orchestrations[orchestration_id] = orchestration
        
        # Initialize orchestration-specific resources
        if self.enable_communication_bus:
            self.communication_channels[orchestration_id] = asyncio.Queue(maxsize=1000)
        
        logger.info(f"Created orchestration {{orchestration_id}} with pattern: {{pattern}}")
        
        return {{
            "orchestration_id": orchestration_id,
            "pattern": pattern,
            "agents": orchestration["agents"],
            "status": "ready"
        }}
    
    async def distribute_task(self, orchestration_id: str, task: Dict[str, Any]) -> Dict[str, Any]:
        """Distribute task to agents based on orchestration pattern.
        
        Args:
            orchestration_id: ID of the orchestration
            task: Task to distribute
            
        Returns:
            Dict containing distribution details
        """
        if not self.enable_task_distribution:
            return {{"error": "Task distribution is disabled"}}
        
        if orchestration_id not in self.orchestrations:
            return {{"error": "Orchestration not found"}}
        
        orchestration = self.orchestrations[orchestration_id]
        pattern = orchestration["pattern"]
        
        # Add task to orchestration
        task_id = str(uuid.uuid4())
        task_entry = {{
            "id": task_id,
            "task": task,
            "status": "distributed",
            "distributed_at": time.time(),
            "assignments": []
        }}
        orchestration["tasks"].append(task_entry)
        
        # Distribute based on pattern
        if pattern == "sequential":
            result = await self._distribute_sequential(orchestration_id, task_id, task)
        elif pattern == "parallel":
            result = await self._distribute_parallel(orchestration_id, task_id, task)
        elif pattern == "hierarchical":
            result = await self._distribute_hierarchical(orchestration_id, task_id, task)
        elif pattern == "pipeline":
            result = await self._distribute_pipeline(orchestration_id, task_id, task)
        elif pattern == "consensus":
            result = await self._distribute_consensus(orchestration_id, task_id, task)
        elif pattern == "round_robin":
            result = await self._distribute_round_robin(orchestration_id, task_id, task)
        elif pattern == "scatter_gather":
            result = await self._distribute_scatter_gather(orchestration_id, task_id, task)
        else:
            result = {{"error": f"Unknown pattern: {{pattern}}"}}
        
        # Update task status
        task_entry["assignments"] = result.get("assignments", [])
        
        return result
    
    async def _distribute_sequential(self, orchestration_id: str, task_id: str, 
                                   task: Dict[str, Any]) -> Dict[str, Any]:
        """Distribute task sequentially to agents."""
        orchestration = self.orchestrations[orchestration_id]
        agents = orchestration["agents"]
        
        if not agents:
            return {{"error": "No agents available"}}
        
        # Create sequential assignments
        assignments = []
        for i, agent_id in enumerate(agents):
            assignment = {{
                "agent_id": agent_id,
                "task_id": task_id,
                "order": i,
                "dependencies": [assignments[i-1]["assignment_id"]] if i > 0 else [],
                "assignment_id": str(uuid.uuid4()),
                "status": "pending" if i > 0 else "assigned"
            }}
            assignments.append(assignment)
            
            # Queue first task
            if i == 0:
                await self.task_queues[agent_id].put({{
                    "assignment": assignment,
                    "task": task,
                    "orchestration_id": orchestration_id
                }})
        
        return {{
            "pattern": "sequential",
            "assignments": assignments,
            "task_id": task_id
        }}
    
    async def _distribute_parallel(self, orchestration_id: str, task_id: str, 
                                 task: Dict[str, Any]) -> Dict[str, Any]:
        """Distribute task in parallel to all agents."""
        orchestration = self.orchestrations[orchestration_id]
        agents = orchestration["agents"]
        
        if not agents:
            return {{"error": "No agents available"}}
        
        # Create parallel assignments
        assignments = []
        distribution_tasks = []
        
        for agent_id in agents:
            assignment = {{
                "agent_id": agent_id,
                "task_id": task_id,
                "assignment_id": str(uuid.uuid4()),
                "status": "assigned"
            }}
            assignments.append(assignment)
            
            # Queue task for agent
            distribution_tasks.append(
                self.task_queues[agent_id].put({{
                    "assignment": assignment,
                    "task": task,
                    "orchestration_id": orchestration_id
                }})
            )
        
        # Distribute all tasks in parallel
        await asyncio.gather(*distribution_tasks)
        
        return {{
            "pattern": "parallel",
            "assignments": assignments,
            "task_id": task_id
        }}
    
    async def _distribute_hierarchical(self, orchestration_id: str, task_id: str, 
                                     task: Dict[str, Any]) -> Dict[str, Any]:
        """Distribute task hierarchically with supervisor-worker pattern."""
        orchestration = self.orchestrations[orchestration_id]
        agents = orchestration["agents"]
        
        if len(agents) < 2:
            return {{"error": "Hierarchical pattern requires at least 2 agents"}}
        
        # First agent is supervisor, rest are workers
        supervisor_id = agents[0]
        worker_ids = agents[1:]
        
        # Create supervisor assignment
        supervisor_assignment = {{
            "agent_id": supervisor_id,
            "task_id": task_id,
            "assignment_id": str(uuid.uuid4()),
            "role": "supervisor",
            "workers": worker_ids,
            "status": "assigned"
        }}
        
        # Create worker assignments
        worker_assignments = []
        for worker_id in worker_ids:
            worker_assignment = {{
                "agent_id": worker_id,
                "task_id": task_id,
                "assignment_id": str(uuid.uuid4()),
                "role": "worker",
                "supervisor": supervisor_id,
                "status": "pending"
            }}
            worker_assignments.append(worker_assignment)
        
        # Queue supervisor task
        await self.task_queues[supervisor_id].put({{
            "assignment": supervisor_assignment,
            "task": task,
            "orchestration_id": orchestration_id,
            "worker_assignments": worker_assignments
        }})
        
        return {{
            "pattern": "hierarchical",
            "assignments": [supervisor_assignment] + worker_assignments,
            "task_id": task_id
        }}
    
    async def _distribute_pipeline(self, orchestration_id: str, task_id: str, 
                                 task: Dict[str, Any]) -> Dict[str, Any]:
        """Distribute task as a pipeline with data flow between stages."""
        orchestration = self.orchestrations[orchestration_id]
        agents = orchestration["agents"]
        
        if not agents:
            return {{"error": "No agents available"}}
        
        # Define pipeline stages
        stages = task.get("pipeline_stages", [])
        if not stages:
            # Default: each agent is a stage
            stages = [{{"agent": agent_id}} for agent_id in agents]
        
        # Create pipeline assignments
        assignments = []
        for i, stage in enumerate(stages):
            agent_id = stage.get("agent", agents[i % len(agents)])
            
            assignment = {{
                "agent_id": agent_id,
                "task_id": task_id,
                "assignment_id": str(uuid.uuid4()),
                "stage": i,
                "stage_name": stage.get("name", f"stage_{{i}}"),
                "input_from": assignments[i-1]["assignment_id"] if i > 0 else None,
                "output_to": f"stage_{{i+1}}" if i < len(stages)-1 else None,
                "status": "pending" if i > 0 else "assigned"
            }}
            assignments.append(assignment)
            
            # Queue first stage
            if i == 0:
                await self.task_queues[agent_id].put({{
                    "assignment": assignment,
                    "task": task,
                    "orchestration_id": orchestration_id
                }})
        
        return {{
            "pattern": "pipeline",
            "assignments": assignments,
            "task_id": task_id,
            "stages": len(stages)
        }}
    
    async def _distribute_consensus(self, orchestration_id: str, task_id: str, 
                                  task: Dict[str, Any]) -> Dict[str, Any]:
        """Distribute task for consensus-based decision making."""
        orchestration = self.orchestrations[orchestration_id]
        agents = orchestration["agents"]
        
        if len(agents) < 2:
            return {{"error": "Consensus pattern requires at least 2 agents"}}
        
        # Define consensus parameters
        consensus_type = task.get("consensus_type", "simple_majority")
        consensus_config = self.consensus_mechanisms.get(consensus_type, 
                                                        self.consensus_mechanisms["simple_majority"])
        
        # Create consensus assignments
        assignments = []
        distribution_tasks = []
        
        for agent_id in agents:
            assignment = {{
                "agent_id": agent_id,
                "task_id": task_id,
                "assignment_id": str(uuid.uuid4()),
                "role": "voter",
                "consensus_type": consensus_type,
                "consensus_config": consensus_config,
                "status": "assigned"
            }}
            assignments.append(assignment)
            
            # Queue task for agent
            distribution_tasks.append(
                self.task_queues[agent_id].put({{
                    "assignment": assignment,
                    "task": task,
                    "orchestration_id": orchestration_id,
                    "consensus_required": True
                }})
            )
        
        # Distribute to all voters
        await asyncio.gather(*distribution_tasks)
        
        return {{
            "pattern": "consensus",
            "assignments": assignments,
            "task_id": task_id,
            "consensus_type": consensus_type,
            "required_votes": int(len(agents) * consensus_config["threshold"])
        }}
    
    async def _distribute_round_robin(self, orchestration_id: str, task_id: str, 
                                    task: Dict[str, Any]) -> Dict[str, Any]:
        """Distribute task using round-robin load balancing."""
        orchestration = self.orchestrations[orchestration_id]
        agents = orchestration["agents"]
        
        if not agents:
            return {{"error": "No agents available"}}
        
        # Get least loaded agent
        agent_loads = [(agent_id, self.agent_workloads[agent_id]) 
                      for agent_id in agents]
        agent_loads.sort(key=lambda x: x[1])
        selected_agent = agent_loads[0][0]
        
        # Create assignment
        assignment = {{
            "agent_id": selected_agent,
            "task_id": task_id,
            "assignment_id": str(uuid.uuid4()),
            "status": "assigned"
        }}
        
        # Update workload
        self.agent_workloads[selected_agent] += 1
        
        # Queue task
        await self.task_queues[selected_agent].put({{
            "assignment": assignment,
            "task": task,
            "orchestration_id": orchestration_id
        }})
        
        return {{
            "pattern": "round_robin",
            "assignments": [assignment],
            "task_id": task_id,
            "selected_agent": selected_agent
        }}
    
    async def _distribute_scatter_gather(self, orchestration_id: str, task_id: str, 
                                       task: Dict[str, Any]) -> Dict[str, Any]:
        """Distribute subtasks to multiple agents and gather results."""
        orchestration = self.orchestrations[orchestration_id]
        agents = orchestration["agents"]
        
        if not agents:
            return {{"error": "No agents available"}}
        
        # Split task into subtasks
        subtasks = task.get("subtasks", [])
        if not subtasks:
            # Default: create one subtask per agent
            subtasks = [{{f"subtask_{{i}}": task}} for i in range(len(agents))]
        
        # Create scatter assignments
        assignments = []
        distribution_tasks = []
        
        for i, (subtask, agent_id) in enumerate(zip(subtasks, agents)):
            assignment = {{
                "agent_id": agent_id,
                "task_id": task_id,
                "assignment_id": str(uuid.uuid4()),
                "subtask_index": i,
                "role": "worker",
                "gather_required": True,
                "status": "assigned"
            }}
            assignments.append(assignment)
            
            # Queue subtask
            distribution_tasks.append(
                self.task_queues[agent_id].put({{
                    "assignment": assignment,
                    "task": subtask,
                    "orchestration_id": orchestration_id,
                    "is_subtask": True
                }})
            )
        
        # Distribute all subtasks
        await asyncio.gather(*distribution_tasks)
        
        # Create gather assignment for first agent
        gather_assignment = {{
            "agent_id": agents[0],
            "task_id": task_id,
            "assignment_id": str(uuid.uuid4()),
            "role": "gatherer",
            "subtask_assignments": [a["assignment_id"] for a in assignments],
            "status": "pending"
        }}
        
        return {{
            "pattern": "scatter_gather",
            "assignments": assignments + [gather_assignment],
            "task_id": task_id,
            "subtask_count": len(subtasks)
        }}
    
    async def submit_result(self, orchestration_id: str, assignment_id: str, 
                          result: Dict[str, Any]) -> Dict[str, Any]:
        """Submit result from an agent.
        
        Args:
            orchestration_id: ID of the orchestration
            assignment_id: ID of the assignment
            result: Result from the agent
            
        Returns:
            Dict containing submission confirmation
        """
        if not self.enable_result_aggregation:
            return {{"error": "Result aggregation is disabled"}}
        
        if orchestration_id not in self.orchestrations:
            return {{"error": "Orchestration not found"}}
        
        # Store result
        result_entry = {{
            "assignment_id": assignment_id,
            "result": result,
            "submitted_at": time.time(),
            "agent_id": result.get("agent_id"),
            "confidence": result.get("confidence", 1.0)
        }}
        
        self.result_buffers[orchestration_id].append(result_entry)
        
        # Update agent workload
        agent_id = result.get("agent_id")
        if agent_id and agent_id in self.agent_workloads:
            self.agent_workloads[agent_id] = max(0, self.agent_workloads[agent_id] - 1)
        
        # Check if aggregation is needed
        orchestration = self.orchestrations[orchestration_id]
        pattern = orchestration["pattern"]
        
        if pattern in ["parallel", "consensus", "scatter_gather"]:
            # Check if all results are in
            await self._check_and_aggregate_results(orchestration_id)
        elif pattern in ["sequential", "pipeline"]:
            # Trigger next stage
            await self._trigger_next_stage(orchestration_id, assignment_id)
        
        return {{
            "status": "submitted",
            "assignment_id": assignment_id,
            "timestamp": time.time()
        }}
    
    async def _check_and_aggregate_results(self, orchestration_id: str) -> None:
        """Check if all results are in and aggregate if needed."""
        orchestration = self.orchestrations[orchestration_id]
        results = self.result_buffers[orchestration_id]
        
        # Get latest task
        if not orchestration["tasks"]:
            return
        
        latest_task = orchestration["tasks"][-1]
        expected_results = len(latest_task["assignments"])
        
        # Filter results for this task
        task_results = [r for r in results if any(
            a["assignment_id"] == r["assignment_id"] 
            for a in latest_task["assignments"]
        )]
        
        if len(task_results) >= expected_results:
            # All results in, aggregate
            aggregated = await self._aggregate_results(orchestration_id, task_results)
            
            # Store aggregated result
            latest_task["aggregated_result"] = aggregated
            latest_task["status"] = "completed"
            
            # Notify completion
            await self._notify_orchestration_complete(orchestration_id, aggregated)
    
    async def _aggregate_results(self, orchestration_id: str, 
                                results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate results based on orchestration pattern."""
        orchestration = self.orchestrations[orchestration_id]
        pattern = orchestration["pattern"]
        
        if pattern == "consensus":
            return await self._aggregate_consensus(results)
        elif pattern == "parallel":
            return await self._aggregate_parallel(results)
        elif pattern == "scatter_gather":
            return await self._aggregate_scatter_gather(results)
        else:
            # Default aggregation
            return {{
                "results": [r["result"] for r in results],
                "pattern": pattern,
                "count": len(results)
            }}
    
    async def _aggregate_consensus(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate results for consensus pattern."""
        if not self.enable_conflict_resolution:
            return {{"error": "Conflict resolution is disabled"}}
        
        # Extract votes/decisions
        votes = defaultdict(int)
        for result_entry in results:
            decision = result_entry["result"].get("decision")
            if decision:
                votes[str(decision)] += 1
        
        # Determine consensus
        total_votes = sum(votes.values())
        if total_votes == 0:
            return {{"consensus": None, "votes": {{}}, "reached": False}}
        
        # Find majority decision
        majority_decision = max(votes.items(), key=lambda x: x[1])
        consensus_reached = majority_decision[1] / total_votes >= 0.5
        
        return {{
            "consensus": majority_decision[0] if consensus_reached else None,
            "votes": dict(votes),
            "reached": consensus_reached,
            "confidence": majority_decision[1] / total_votes
        }}
    
    async def _aggregate_parallel(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate results for parallel pattern."""
        # Check if results conflict
        unique_results = set()
        for result_entry in results:
            result_str = json.dumps(result_entry["result"].get("output", {{}}), sort_keys=True)
            unique_results.add(result_str)
        
        if len(unique_results) == 1:
            # All agents agree
            return {{
                "aggregated": results[0]["result"],
                "agreement": True,
                "confidence": 1.0
            }}
        else:
            # Resolve conflicts
            if self.enable_conflict_resolution:
                resolved = await self._resolve_conflicts(results)
                return resolved
            else:
                # Return all results
                return {{
                    "results": [r["result"] for r in results],
                    "agreement": False,
                    "conflict_count": len(unique_results)
                }}
    
    async def _aggregate_scatter_gather(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate results for scatter-gather pattern."""
        # Separate worker results and gatherer result
        worker_results = [r for r in results if r["result"].get("role") != "gatherer"]
        gatherer_results = [r for r in results if r["result"].get("role") == "gatherer"]
        
        if gatherer_results:
            # Use gatherer's aggregation
            return gatherer_results[0]["result"]
        else:
            # Manual aggregation of worker results
            aggregated_data = {{}}
            for i, result_entry in enumerate(worker_results):
                aggregated_data[f"subtask_{{i}}"] = result_entry["result"]
            
            return {{
                "aggregated": aggregated_data,
                "subtask_count": len(worker_results),
                "pattern": "scatter_gather"
            }}
    
    async def _resolve_conflicts(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Resolve conflicts between agent results."""
        # Determine resolution strategy
        strategy = "confidence_based"  # Default
        
        resolver = self.conflict_resolvers.get(strategy)
        if resolver:
            return await resolver(results)
        else:
            return {{
                "error": f"Unknown conflict resolution strategy: {{strategy}}"
            }}
    
    async def _resolve_by_voting(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Resolve by simple voting."""
        votes = defaultdict(int)
        for result_entry in results:
            result_str = json.dumps(result_entry["result"].get("output", {{}}), sort_keys=True)
            votes[result_str] += 1
        
        winner = max(votes.items(), key=lambda x: x[1])
        winning_result = next(r for r in results 
                             if json.dumps(r["result"].get("output", {{}}), sort_keys=True) == winner[0])
        
        return {{
            "aggregated": winning_result["result"],
            "resolution_method": "voting",
            "votes": winner[1],
            "total_votes": len(results)
        }}
    
    async def _resolve_by_weighted_voting(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Resolve by weighted voting based on agent performance."""
        weighted_votes = defaultdict(float)
        
        for result_entry in results:
            agent_id = result_entry.get("agent_id")
            weight = self.agent_performance[agent_id]["success_rate"]
            result_str = json.dumps(result_entry["result"].get("output", {{}}), sort_keys=True)
            weighted_votes[result_str] += weight
        
        winner = max(weighted_votes.items(), key=lambda x: x[1])
        winning_result = next(r for r in results 
                             if json.dumps(r["result"].get("output", {{}}), sort_keys=True) == winner[0])
        
        return {{
            "aggregated": winning_result["result"],
            "resolution_method": "weighted_voting",
            "weighted_score": winner[1]
        }}
    
    async def _resolve_by_expert_opinion(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Resolve by selecting expert agent's opinion."""
        # Find agent with highest success rate
        best_agent = None
        best_performance = 0.0
        
        for result_entry in results:
            agent_id = result_entry.get("agent_id")
            performance = self.agent_performance[agent_id]["success_rate"]
            if performance > best_performance:
                best_performance = performance
                best_agent = result_entry
        
        return {{
            "aggregated": best_agent["result"] if best_agent else results[0]["result"],
            "resolution_method": "expert_opinion",
            "expert_performance": best_performance
        }}
    
    async def _resolve_by_confidence(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Resolve by selecting highest confidence result."""
        highest_confidence = max(results, key=lambda x: x.get("confidence", 0))
        
        return {{
            "aggregated": highest_confidence["result"],
            "resolution_method": "confidence_based",
            "confidence": highest_confidence.get("confidence", 0)
        }}
    
    async def _resolve_by_average(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Resolve by averaging numeric results."""
        numeric_values = []
        for result_entry in results:
            value = result_entry["result"].get("value")
            if isinstance(value, (int, float)):
                numeric_values.append(value)
        
        if numeric_values:
            average = sum(numeric_values) / len(numeric_values)
            return {{
                "aggregated": {{"value": average}},
                "resolution_method": "average",
                "sample_size": len(numeric_values)
            }}
        else:
            return {{
                "error": "No numeric values to average"
            }}
    
    async def _resolve_by_merge(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Resolve by merging all results."""
        merged = {{}}
        for result_entry in results:
            output = result_entry["result"].get("output", {{}})
            if isinstance(output, dict):
                merged.update(output)
        
        return {{
            "aggregated": {{"output": merged}},
            "resolution_method": "merge",
            "source_count": len(results)
        }}
    
    async def _trigger_next_stage(self, orchestration_id: str, completed_assignment_id: str) -> None:
        """Trigger next stage in sequential/pipeline patterns."""
        orchestration = self.orchestrations[orchestration_id]
        
        # Find completed assignment
        completed_task = None
        completed_assignment = None
        
        for task in orchestration["tasks"]:
            for assignment in task["assignments"]:
                if assignment["assignment_id"] == completed_assignment_id:
                    completed_assignment = assignment
                    completed_task = task
                    break
        
        if not completed_assignment:
            return
        
        # Find next assignment
        next_assignment = None
        if orchestration["pattern"] == "sequential":
            # Find assignment with order = current + 1
            current_order = completed_assignment.get("order", -1)
            for assignment in completed_task["assignments"]:
                if assignment.get("order") == current_order + 1:
                    next_assignment = assignment
                    break
        
        elif orchestration["pattern"] == "pipeline":
            # Find assignment for next stage
            current_stage = completed_assignment.get("stage", -1)
            for assignment in completed_task["assignments"]:
                if assignment.get("stage") == current_stage + 1:
                    next_assignment = assignment
                    break
        
        if next_assignment:
            # Get result from completed stage
            completed_result = next(
                (r for r in self.result_buffers[orchestration_id] 
                 if r["assignment_id"] == completed_assignment_id), 
                None
            )
            
            # Queue next task with previous result
            next_agent_id = next_assignment["agent_id"]
            await self.task_queues[next_agent_id].put({{
                "assignment": next_assignment,
                "task": completed_task["task"],
                "orchestration_id": orchestration_id,
                "previous_result": completed_result["result"] if completed_result else None
            }})
            
            # Update assignment status
            next_assignment["status"] = "assigned"
    
    async def _notify_orchestration_complete(self, orchestration_id: str, 
                                           final_result: Dict[str, Any]) -> None:
        """Notify that orchestration is complete."""
        orchestration = self.orchestrations[orchestration_id]
        orchestration["status"] = "completed"
        orchestration["completed_at"] = time.time()
        orchestration["final_result"] = final_result
        
        # Update metrics
        duration = orchestration["completed_at"] - orchestration["created_at"]
        self.orchestration_metrics[orchestration_id] = {{
            "duration": duration,
            "pattern": orchestration["pattern"],
            "agent_count": len(orchestration["agents"]),
            "task_count": len(orchestration["tasks"])
        }}
        
        logger.info(f"Orchestration {{orchestration_id}} completed in {{duration:.2f}}s")
    
    async def broadcast_message(self, orchestration_id: str, message: Dict[str, Any]) -> Dict[str, Any]:
        """Broadcast message to all agents in orchestration.
        
        Args:
            orchestration_id: ID of the orchestration
            message: Message to broadcast
            
        Returns:
            Dict containing broadcast confirmation
        """
        if not self.enable_communication_bus:
            return {{"error": "Communication bus is disabled"}}
        
        if orchestration_id not in self.orchestrations:
            return {{"error": "Orchestration not found"}}
        
        orchestration = self.orchestrations[orchestration_id]
        channel = self.communication_channels.get(orchestration_id)
        
        if not channel:
            return {{"error": "No communication channel for orchestration"}}
        
        # Add metadata
        message["broadcast"] = True
        message["timestamp"] = time.time()
        message["orchestration_id"] = orchestration_id
        
        # Send to all agents
        for agent_id in orchestration["agents"]:
            await channel.put({{
                "recipient": agent_id,
                "message": message
            }})
        
        return {{
            "status": "broadcast",
            "recipients": orchestration["agents"],
            "timestamp": message["timestamp"]
        }}
    
    async def get_orchestration_status(self, orchestration_id: str) -> Dict[str, Any]:
        """Get current status of an orchestration.
        
        Args:
            orchestration_id: ID of the orchestration
            
        Returns:
            Dict containing orchestration status
        """
        if orchestration_id not in self.orchestrations:
            return {{"error": "Orchestration not found"}}
        
        orchestration = self.orchestrations[orchestration_id]
        
        # Calculate task progress
        total_tasks = sum(len(t["assignments"]) for t in orchestration["tasks"])
        completed_tasks = len(self.result_buffers[orchestration_id])
        
        status = {{
            "orchestration_id": orchestration_id,
            "name": orchestration["name"],
            "pattern": orchestration["pattern"],
            "status": orchestration["status"],
            "agents": orchestration["agents"],
            "task_count": len(orchestration["tasks"]),
            "assignment_count": total_tasks,
            "completed_assignments": completed_tasks,
            "progress": completed_tasks / total_tasks if total_tasks > 0 else 0,
            "created_at": orchestration["created_at"]
        }}
        
        if orchestration["status"] == "completed":
            status["completed_at"] = orchestration.get("completed_at")
            status["duration"] = status["completed_at"] - status["created_at"]
            status["final_result"] = orchestration.get("final_result")
        
        return status
    
    async def update_agent_performance(self, agent_id: str, success: bool, 
                                     execution_time: float) -> None:
        """Update agent performance metrics.
        
        Args:
            agent_id: ID of the agent
            success: Whether the task was successful
            execution_time: Time taken to execute
        """
        if agent_id not in self.agent_performance:
            self.agent_performance[agent_id] = {{
                "success_rate": 1.0,
                "avg_time": execution_time,
                "task_count": 0
            }}
        
        perf = self.agent_performance[agent_id]
        perf["task_count"] += 1
        
        # Update success rate (exponential moving average)
        alpha = 0.1
        perf["success_rate"] = (1 - alpha) * perf["success_rate"] + alpha * (1.0 if success else 0.0)
        
        # Update average time
        perf["avg_time"] = (perf["avg_time"] * (perf["task_count"] - 1) + execution_time) / perf["task_count"]
'''
    
    def generate_imports(self) -> List[str]:
        """Generate import statements."""
        return [
            "import logging",
            "import json",
            "import asyncio", 
            "import time",
            "import uuid",
            "import functools",
            "from collections import defaultdict, deque",
            "from enum import Enum",
            "from typing import Dict, Any, List, Optional, Tuple, Callable, Set"
        ]
    
    def get_initialization_code(self, config: Dict[str, Any]) -> str:
        """Generate initialization code."""
        return """
        # Initialize multi-agent orchestration
        self._initialize_multi_agent_orchestration()
        self.orchestration_enabled = True"""
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate multi-agent orchestration configuration."""
        # Boolean validations
        boolean_options = ['enable_task_distribution', 'enable_communication_bus', 
                          'enable_result_aggregation', 'enable_conflict_resolution']
        
        for option in boolean_options:
            value = config.get(option, True)
            if not isinstance(value, bool):
                logger.error(f"{option} must be a boolean")
                return False
        
        # Validate supported patterns
        supported_patterns = config.get('supported_patterns', [])
        if not isinstance(supported_patterns, list):
            logger.error("supported_patterns must be a list")
            return False
        
        valid_patterns = ['sequential', 'parallel', 'hierarchical', 'pipeline', 
                         'consensus', 'round_robin', 'scatter_gather']
        for pattern in supported_patterns:
            if pattern not in valid_patterns:
                logger.error(f"Invalid orchestration pattern: {pattern}")
                return False
        
        return True
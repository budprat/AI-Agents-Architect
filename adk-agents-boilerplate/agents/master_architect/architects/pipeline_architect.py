"""Pipeline Architect - First Principles Pipeline Construction"""

from typing import Dict, List, Any, Optional, Tuple, Set
import logging
from dataclasses import dataclass
from enum import Enum
from agents.master_architect.analyzers.first_principles_analyzer import UseCaseAnalysis

logger = logging.getLogger(__name__)


class ProcessingNode:
    """Represents a node in the processing pipeline"""
    def __init__(self, node_id: str, node_type: str, operation: str):
        self.id = node_id
        self.type = node_type
        self.operation = operation
        self.inputs: List[str] = []
        self.outputs: List[str] = []
        self.dependencies: Set[str] = set()
        self.conditions: List[Dict[str, Any]] = []
        self.error_handlers: List[Dict[str, Any]] = []
        self.metadata: Dict[str, Any] = {}


class PipelinePattern(Enum):
    """Derived pipeline patterns (not templates!)"""
    LINEAR = "linear"  # A → B → C
    BRANCHING = "branching"  # A → (B|C) → D
    PARALLEL = "parallel"  # A → [B,C] → D
    LOOP = "loop"  # A → B → C → A (conditional)
    EVENT_DRIVEN = "event_driven"  # Event → Handler
    COMPOSITE = "composite"  # Combination of patterns


@dataclass
class LogicalPipeline:
    """Represents a pipeline built from first principles"""
    nodes: Dict[str, ProcessingNode]
    edges: List[Tuple[str, str]]  # (from_node, to_node)
    entry_points: List[str]
    exit_points: List[str]
    decision_points: Dict[str, Dict[str, Any]]
    error_flows: Dict[str, List[str]]
    data_flow: Dict[str, List[str]]  # data_item -> [nodes that process it]
    pattern: PipelinePattern
    optimization_notes: List[str]
    constraints_satisfied: List[str]


class PipelineArchitect:
    """
    Constructs optimal pipelines from first principles based on
    logical data flow and problem requirements.
    """
    
    def __init__(self):
        self.current_pipeline = None
        self.node_counter = 0
    
    async def design_from_first_principles(self, 
                                         problem_analysis: UseCaseAnalysis,
                                         domain_requirements: Dict[str, Any]) -> LogicalPipeline:
        """
        Design pipeline from logical requirements rather than patterns.
        
        Args:
            problem_analysis: First-principles problem analysis
            domain_requirements: Discovered domain requirements
            
        Returns:
            Optimally constructed pipeline
        """
        logger.info("Designing pipeline from first principles")
        
        # Step 1: Trace logical data flow
        logical_flow = await self._trace_data_flow(
            inputs=problem_analysis.inputs,
            transformations=problem_analysis.transformations,
            outputs=problem_analysis.outputs
        )
        
        # Step 2: Build decision tree
        decision_tree = await self._build_decision_logic(
            decisions=problem_analysis.decisions,
            constraints=problem_analysis.hard_constraints,
            data_flow=logical_flow
        )
        
        # Step 3: Identify parallelization opportunities
        parallel_ops = await self._identify_parallel_operations(
            transformations=problem_analysis.transformations,
            data_dependencies=logical_flow["dependencies"]
        )
        
        # Step 4: Design error handling flows
        error_flows = await self._design_error_handling(
            failure_scenarios=problem_analysis.failure_scenarios,
            critical_paths=logical_flow["critical_paths"],
            constraints=problem_analysis.hard_constraints
        )
        
        # Step 5: Optimize for constraints
        optimized_flow = await self._optimize_for_constraints(
            initial_flow=logical_flow,
            performance_reqs=problem_analysis.non_functional_requirements.get("performance", {}),
            resource_constraints=problem_analysis.trade_offs
        )
        
        # Step 6: Construct final pipeline
        pipeline = await self._construct_pipeline(
            logical_flow=optimized_flow,
            decision_tree=decision_tree,
            parallel_ops=parallel_ops,
            error_flows=error_flows,
            domain_requirements=domain_requirements
        )
        
        # Step 7: Validate pipeline satisfies requirements
        validation = await self._validate_pipeline(pipeline, problem_analysis)
        if not validation["valid"]:
            # Reconstruct with adjustments
            pipeline = await self._adjust_pipeline(pipeline, validation["issues"])
        
        return pipeline
    
    async def _trace_data_flow(self, 
                             inputs: Dict[str, Any],
                             transformations: List[Dict[str, Any]],
                             outputs: Dict[str, Any]) -> Dict[str, Any]:
        """Trace how data flows from inputs to outputs"""
        
        flow = {
            "nodes": {},
            "edges": [],
            "data_paths": {},  # data_item -> path through system
            "dependencies": {},  # node -> required inputs
            "critical_paths": []
        }
        
        # Create input nodes
        for input_name, input_spec in inputs.items():
            node = ProcessingNode(
                node_id=f"input_{input_name}",
                node_type="input",
                operation=f"receive_{input_name}"
            )
            node.outputs = [input_name]
            flow["nodes"][node.id] = node
        
        # Trace through transformations
        for i, transformation in enumerate(transformations):
            node_id = f"transform_{i}"
            node = ProcessingNode(
                node_id=node_id,
                node_type="transformation",
                operation=transformation.get("description", f"step_{i}")
            )
            
            # Determine inputs and outputs
            node_inputs = await self._determine_transformation_inputs(
                transformation, 
                available_data=self._get_available_data(flow, i)
            )
            node_outputs = await self._determine_transformation_outputs(
                transformation,
                target_outputs=outputs
            )
            
            node.inputs = node_inputs
            node.outputs = node_outputs
            
            # Add dependencies
            for input_data in node_inputs:
                source_nodes = self._find_data_sources(flow, input_data)
                for source in source_nodes:
                    flow["edges"].append((source, node_id))
                    node.dependencies.add(source)
            
            flow["nodes"][node_id] = node
            
            # Update data paths
            for output in node_outputs:
                if output not in flow["data_paths"]:
                    flow["data_paths"][output] = []
                flow["data_paths"][output].append(node_id)
        
        # Create output nodes
        for output_name, output_spec in outputs.items():
            node = ProcessingNode(
                node_id=f"output_{output_name}",
                node_type="output",
                operation=f"deliver_{output_name}"
            )
            node.inputs = [output_name]
            
            # Connect to producers
            producers = self._find_data_sources(flow, output_name)
            for producer in producers:
                flow["edges"].append((producer, node.id))
                node.dependencies.add(producer)
            
            flow["nodes"][node.id] = node
        
        # Identify critical paths
        flow["critical_paths"] = await self._identify_critical_paths(flow)
        
        return flow
    
    async def _build_decision_logic(self,
                                  decisions: List[Dict[str, Any]],
                                  constraints: List[str],
                                  data_flow: Dict[str, Any]) -> Dict[str, Any]:
        """Build decision tree from decision points"""
        
        decision_tree = {
            "decision_nodes": {},
            "conditions": {},
            "branches": {},
            "merge_points": {}
        }
        
        for i, decision in enumerate(decisions):
            decision_id = f"decision_{i}"
            
            # Create decision node
            node = ProcessingNode(
                node_id=decision_id,
                node_type="decision",
                operation=decision.get("decision", f"decide_{i}")
            )
            
            # Determine what data is needed for decision
            required_data = await self._extract_decision_requirements(decision, data_flow)
            node.inputs = required_data
            
            # Define branches
            branches = await self._define_decision_branches(decision, constraints)
            decision_tree["branches"][decision_id] = branches
            
            # Create condition logic
            conditions = await self._create_decision_conditions(decision, required_data)
            decision_tree["conditions"][decision_id] = conditions
            
            # Identify merge points
            merge_point = await self._find_merge_point(decision, data_flow)
            if merge_point:
                decision_tree["merge_points"][decision_id] = merge_point
            
            decision_tree["decision_nodes"][decision_id] = node
        
        return decision_tree
    
    async def _identify_parallel_operations(self,
                                          transformations: List[Dict[str, Any]],
                                          data_dependencies: Dict[str, Any]) -> List[Set[str]]:
        """Identify operations that can run in parallel"""
        
        parallel_groups = []
        
        # Build dependency graph
        dep_graph = self._build_dependency_graph(transformations, data_dependencies)
        
        # Find independent operation sets
        analyzed = set()
        for i, transform in enumerate(transformations):
            if i in analyzed:
                continue
                
            # Find all transforms that can run parallel to this one
            parallel_set = {i}
            for j, other_transform in enumerate(transformations[i+1:], start=i+1):
                if not self._has_dependency(dep_graph, i, j) and not self._has_dependency(dep_graph, j, i):
                    parallel_set.add(j)
            
            if len(parallel_set) > 1:
                parallel_groups.append(parallel_set)
                analyzed.update(parallel_set)
        
        return parallel_groups
    
    async def _design_error_handling(self,
                                   failure_scenarios: List[str],
                                   critical_paths: List[List[str]],
                                   constraints: List[str]) -> Dict[str, List[str]]:
        """Design error handling flows"""
        
        error_flows = {}
        
        for scenario in failure_scenarios:
            # Determine where this failure could occur
            failure_points = await self._identify_failure_points(scenario, critical_paths)
            
            for point in failure_points:
                # Design recovery strategy
                recovery_flow = await self._design_recovery_flow(
                    failure_point=point,
                    failure_type=scenario,
                    constraints=constraints
                )
                
                error_flows[f"{point}_{scenario}"] = recovery_flow
        
        # Add general error handlers
        error_flows["unhandled_error"] = await self._design_fallback_handler(constraints)
        
        return error_flows
    
    async def _optimize_for_constraints(self,
                                      initial_flow: Dict[str, Any],
                                      performance_reqs: Dict[str, Any],
                                      resource_constraints: Dict[str, str]) -> Dict[str, Any]:
        """Optimize pipeline for constraints"""
        
        optimized = initial_flow.copy()
        optimization_notes = []
        
        # Performance optimizations
        if "response_time" in performance_reqs:
            latency_target = self._parse_time_requirement(performance_reqs["response_time"])
            critical_path_latency = await self._estimate_critical_path_latency(initial_flow)
            
            if critical_path_latency > latency_target:
                # Apply optimizations
                optimizations = await self._apply_latency_optimizations(
                    initial_flow, 
                    target=latency_target
                )
                optimized.update(optimizations["changes"])
                optimization_notes.extend(optimizations["notes"])
        
        # Resource optimizations
        if "memory" in resource_constraints:
            memory_optimizations = await self._apply_memory_optimizations(initial_flow)
            optimized.update(memory_optimizations["changes"])
            optimization_notes.extend(memory_optimizations["notes"])
        
        # Throughput optimizations
        if "throughput" in performance_reqs:
            throughput_optimizations = await self._apply_throughput_optimizations(
                initial_flow,
                target=performance_reqs["throughput"]
            )
            optimized.update(throughput_optimizations["changes"])
            optimization_notes.extend(throughput_optimizations["notes"])
        
        optimized["optimization_notes"] = optimization_notes
        
        return optimized
    
    async def _construct_pipeline(self,
                                logical_flow: Dict[str, Any],
                                decision_tree: Dict[str, Any],
                                parallel_ops: List[Set[str]],
                                error_flows: Dict[str, List[str]],
                                domain_requirements: Dict[str, Any]) -> LogicalPipeline:
        """Construct final pipeline from components"""
        
        # Merge all nodes
        all_nodes = {}
        all_nodes.update(logical_flow["nodes"])
        all_nodes.update(decision_tree["decision_nodes"])
        
        # Add error handling nodes
        for error_id, flow in error_flows.items():
            for i, step in enumerate(flow):
                node_id = f"error_{error_id}_{i}"
                node = ProcessingNode(
                    node_id=node_id,
                    node_type="error_handler",
                    operation=step
                )
                all_nodes[node_id] = node
        
        # Merge edges
        all_edges = logical_flow["edges"].copy()
        
        # Add decision edges
        for decision_id, branches in decision_tree["branches"].items():
            for branch_name, target_node in branches.items():
                all_edges.append((decision_id, target_node))
        
        # Add error edges
        for error_id, flow in error_flows.items():
            if "_" in error_id:
                source_node = error_id.split("_")[0]
                if flow:
                    all_edges.append((source_node, f"error_{error_id}_0"))
        
        # Determine pattern
        pattern = await self._determine_pipeline_pattern(
            nodes=all_nodes,
            edges=all_edges,
            parallel_ops=parallel_ops,
            decision_nodes=decision_tree["decision_nodes"]
        )
        
        # Identify entry and exit points
        entry_points = [node_id for node_id, node in all_nodes.items() 
                       if node.type == "input"]
        exit_points = [node_id for node_id, node in all_nodes.items() 
                      if node.type == "output"]
        
        # Verify constraints are satisfied
        constraints_satisfied = await self._verify_constraints_satisfied(
            all_nodes, 
            all_edges,
            domain_requirements
        )
        
        return LogicalPipeline(
            nodes=all_nodes,
            edges=all_edges,
            entry_points=entry_points,
            exit_points=exit_points,
            decision_points=decision_tree["decision_nodes"],
            error_flows=error_flows,
            data_flow=logical_flow["data_paths"],
            pattern=pattern,
            optimization_notes=logical_flow.get("optimization_notes", []),
            constraints_satisfied=constraints_satisfied
        )
    
    async def _validate_pipeline(self, 
                               pipeline: LogicalPipeline,
                               problem_analysis: UseCaseAnalysis) -> Dict[str, Any]:
        """Validate pipeline satisfies all requirements"""
        
        validation = {
            "valid": True,
            "issues": [],
            "warnings": []
        }
        
        # Check all inputs are handled
        for input_name in problem_analysis.inputs:
            if not any(input_name in node.outputs for node in pipeline.nodes.values()):
                validation["valid"] = False
                validation["issues"].append(f"Input '{input_name}' not processed")
        
        # Check all outputs are produced
        for output_name in problem_analysis.outputs:
            if not any(output_name in node.inputs for node in pipeline.nodes.values() 
                      if node.type == "output"):
                validation["valid"] = False
                validation["issues"].append(f"Output '{output_name}' not produced")
        
        # Check all decisions are made
        for decision in problem_analysis.decisions:
            if not any(decision["decision"] in node.operation for node in pipeline.nodes.values() 
                      if node.type == "decision"):
                validation["valid"] = False
                validation["issues"].append(f"Decision '{decision['decision']}' not implemented")
        
        # Check constraints
        for constraint in problem_analysis.hard_constraints:
            if constraint not in pipeline.constraints_satisfied:
                validation["valid"] = False
                validation["issues"].append(f"Constraint '{constraint}' not satisfied")
        
        # Check for unreachable nodes
        reachable = self._find_reachable_nodes(pipeline)
        for node_id in pipeline.nodes:
            if node_id not in reachable:
                validation["warnings"].append(f"Node '{node_id}' is unreachable")
        
        return validation
    
    def generate_pipeline_visualization(self, pipeline: LogicalPipeline) -> str:
        """Generate visual representation of pipeline"""
        
        viz = """## Pipeline Architecture (Built from First Principles)

### Logical Flow:
"""
        
        # Show entry points
        viz += "**Entry Points**:\n"
        for entry in pipeline.entry_points:
            viz += f"  → {pipeline.nodes[entry].operation}\n"
        
        # Show main flow
        viz += "\n**Processing Flow**:\n"
        
        # Group by levels (topological sort)
        levels = self._topological_levels(pipeline)
        
        for level_num, level_nodes in enumerate(levels):
            viz += f"\nLevel {level_num + 1}:\n"
            for node_id in level_nodes:
                node = pipeline.nodes[node_id]
                if node.type == "transformation":
                    viz += f"  [{node.operation}]\n"
                elif node.type == "decision":
                    viz += f"  <{node.operation}>\n"
                    # Show branches
                    for edge in pipeline.edges:
                        if edge[0] == node_id:
                            target = pipeline.nodes.get(edge[1])
                            if target:
                                viz += f"    ├─→ {target.operation}\n"
        
        # Show exit points
        viz += "\n**Exit Points**:\n"
        for exit_point in pipeline.exit_points:
            viz += f"  → {pipeline.nodes[exit_point].operation}\n"
        
        # Show pattern
        viz += f"\n**Derived Pattern**: {pipeline.pattern.value}\n"
        
        # Show optimizations
        if pipeline.optimization_notes:
            viz += "\n**Optimizations Applied**:\n"
            for note in pipeline.optimization_notes:
                viz += f"  • {note}\n"
        
        return viz
    
    # Helper methods
    
    async def _determine_transformation_inputs(self, 
                                             transformation: Dict[str, Any],
                                             available_data: Set[str]) -> List[str]:
        """Determine what inputs a transformation needs"""
        # Analyze transformation description
        desc = transformation.get("description", "").lower()
        
        inputs = []
        for data in available_data:
            if data.lower() in desc or any(word in desc for word in data.lower().split("_")):
                inputs.append(data)
        
        return inputs
    
    async def _determine_transformation_outputs(self,
                                              transformation: Dict[str, Any],
                                              target_outputs: Dict[str, Any]) -> List[str]:
        """Determine what outputs a transformation produces"""
        desc = transformation.get("description", "").lower()
        
        outputs = []
        for output_name in target_outputs:
            if output_name.lower() in desc or "process" in desc:
                outputs.append(f"processed_{output_name}")
        
        # Default output if none detected
        if not outputs:
            outputs.append(f"result_{transformation.get('step', 0)}")
        
        return outputs
    
    def _get_available_data(self, flow: Dict[str, Any], up_to_step: int) -> Set[str]:
        """Get all data available up to a certain step"""
        available = set()
        
        for node in flow["nodes"].values():
            available.update(node.outputs)
        
        return available
    
    def _find_data_sources(self, flow: Dict[str, Any], data_item: str) -> List[str]:
        """Find nodes that produce a data item"""
        sources = []
        
        for node_id, node in flow["nodes"].items():
            if data_item in node.outputs:
                sources.append(node_id)
        
        return sources
    
    async def _identify_critical_paths(self, flow: Dict[str, Any]) -> List[List[str]]:
        """Identify critical paths through the pipeline"""
        critical_paths = []
        
        # Find paths from each input to each output
        for input_node in [n for n, node in flow["nodes"].items() if node.type == "input"]:
            for output_node in [n for n, node in flow["nodes"].items() if node.type == "output"]:
                paths = self._find_all_paths(flow["edges"], input_node, output_node)
                critical_paths.extend(paths)
        
        # Return longest paths (most critical)
        critical_paths.sort(key=len, reverse=True)
        return critical_paths[:3]  # Top 3 critical paths
    
    def _find_all_paths(self, edges: List[Tuple[str, str]], start: str, end: str) -> List[List[str]]:
        """Find all paths between two nodes"""
        # Build adjacency list
        graph = {}
        for src, dst in edges:
            if src not in graph:
                graph[src] = []
            graph[src].append(dst)
        
        # DFS to find paths
        paths = []
        
        def dfs(current: str, target: str, path: List[str]):
            if current == target:
                paths.append(path.copy())
                return
            
            if current in graph:
                for neighbor in graph[current]:
                    if neighbor not in path:  # Avoid cycles
                        path.append(neighbor)
                        dfs(neighbor, target, path)
                        path.pop()
        
        dfs(start, end, [start])
        return paths
    
    def _build_dependency_graph(self, 
                              transformations: List[Dict[str, Any]],
                              data_dependencies: Dict[str, Any]) -> Dict[int, Set[int]]:
        """Build dependency graph for transformations"""
        dep_graph = {i: set() for i in range(len(transformations))}
        
        # Simple heuristic: later transforms depend on earlier ones if they mention similar data
        for i in range(len(transformations)):
            for j in range(i + 1, len(transformations)):
                if self._transforms_share_data(transformations[i], transformations[j]):
                    dep_graph[j].add(i)
        
        return dep_graph
    
    def _transforms_share_data(self, t1: Dict[str, Any], t2: Dict[str, Any]) -> bool:
        """Check if two transformations share data"""
        # Simple word overlap check
        words1 = set(t1.get("description", "").lower().split())
        words2 = set(t2.get("description", "").lower().split())
        
        # Remove common words
        common_words = {"the", "a", "an", "and", "or", "to", "from", "of", "in", "for"}
        words1 -= common_words
        words2 -= common_words
        
        return len(words1 & words2) > 0
    
    def _has_dependency(self, dep_graph: Dict[int, Set[int]], i: int, j: int) -> bool:
        """Check if node i depends on node j"""
        return j in dep_graph.get(i, set())
    
    async def _determine_pipeline_pattern(self,
                                        nodes: Dict[str, ProcessingNode],
                                        edges: List[Tuple[str, str]],
                                        parallel_ops: List[Set[str]],
                                        decision_nodes: Dict[str, Any]) -> PipelinePattern:
        """Determine the overall pipeline pattern"""
        
        # Check for parallelism
        if parallel_ops and any(len(group) > 1 for group in parallel_ops):
            if decision_nodes:
                return PipelinePattern.COMPOSITE
            return PipelinePattern.PARALLEL
        
        # Check for branching
        if decision_nodes:
            return PipelinePattern.BRANCHING
        
        # Check for loops
        if self._has_cycles(edges):
            return PipelinePattern.LOOP
        
        # Check for event-driven
        if any(node.type == "event" for node in nodes.values()):
            return PipelinePattern.EVENT_DRIVEN
        
        # Default to linear
        return PipelinePattern.LINEAR
    
    def _has_cycles(self, edges: List[Tuple[str, str]]) -> bool:
        """Check if graph has cycles"""
        # Simple DFS cycle detection
        visited = set()
        rec_stack = set()
        
        def has_cycle_util(node: str, graph: Dict[str, List[str]]) -> bool:
            visited.add(node)
            rec_stack.add(node)
            
            for neighbor in graph.get(node, []):
                if neighbor not in visited:
                    if has_cycle_util(neighbor, graph):
                        return True
                elif neighbor in rec_stack:
                    return True
            
            rec_stack.remove(node)
            return False
        
        # Build adjacency list
        graph = {}
        for src, dst in edges:
            if src not in graph:
                graph[src] = []
            graph[src].append(dst)
        
        # Check each unvisited node
        for node in graph:
            if node not in visited:
                if has_cycle_util(node, graph):
                    return True
        
        return False
    
    def _topological_levels(self, pipeline: LogicalPipeline) -> List[List[str]]:
        """Group nodes into topological levels"""
        # Build in-degree map
        in_degree = {node: 0 for node in pipeline.nodes}
        for _, dst in pipeline.edges:
            in_degree[dst] = in_degree.get(dst, 0) + 1
        
        # Process level by level
        levels = []
        processed = set()
        
        while len(processed) < len(pipeline.nodes):
            current_level = []
            
            for node in pipeline.nodes:
                if node not in processed and in_degree[node] == 0:
                    current_level.append(node)
            
            if not current_level:
                # Handle cycles or disconnected nodes
                remaining = set(pipeline.nodes) - processed
                current_level = list(remaining)[:1]
            
            levels.append(current_level)
            processed.update(current_level)
            
            # Update in-degrees
            for node in current_level:
                for src, dst in pipeline.edges:
                    if src == node:
                        in_degree[dst] -= 1
        
        return levels
    
    def _find_reachable_nodes(self, pipeline: LogicalPipeline) -> Set[str]:
        """Find all reachable nodes from entry points"""
        reachable = set()
        to_visit = list(pipeline.entry_points)
        
        while to_visit:
            current = to_visit.pop()
            if current in reachable:
                continue
            
            reachable.add(current)
            
            # Add all neighbors
            for src, dst in pipeline.edges:
                if src == current and dst not in reachable:
                    to_visit.append(dst)
        
        return reachable
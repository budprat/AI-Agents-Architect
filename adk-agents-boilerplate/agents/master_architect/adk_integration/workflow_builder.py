"""Workflow Builder for Master Architect V2.0 Enhanced.

Builds ADK workflows from agent configurations.
"""

from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum
import logging
import json

from ..routing.agent_definitions import AgentDefinition, UNIVERSAL_24_AGENTS

logger = logging.getLogger(__name__)


class WorkflowType(str, Enum):
    """Types of workflows."""
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    CONDITIONAL = "conditional"
    LOOP = "loop"
    HYBRID = "hybrid"


@dataclass
class WorkflowNode:
    """Node in a workflow."""
    id: str
    agent_id: int
    agent_name: str
    inputs: Dict[str, Any]
    outputs: List[str]
    conditions: Optional[Dict[str, Any]] = None
    retry_policy: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'id': self.id,
            'agent_id': self.agent_id,
            'agent_name': self.agent_name,
            'inputs': self.inputs,
            'outputs': self.outputs,
            'conditions': self.conditions,
            'retry_policy': self.retry_policy
        }


@dataclass
class WorkflowEdge:
    """Edge connecting workflow nodes."""
    from_node: str
    to_node: str
    condition: Optional[str] = None
    transform: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'from': self.from_node,
            'to': self.to_node,
            'condition': self.condition,
            'transform': self.transform
        }


@dataclass
class WorkflowConfig:
    """Complete workflow configuration."""
    name: str
    description: str
    workflow_type: WorkflowType
    nodes: List[WorkflowNode]
    edges: List[WorkflowEdge]
    global_timeout: int = 300
    retry_policy: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'name': self.name,
            'description': self.description,
            'workflow_type': self.workflow_type.value,
            'nodes': [node.to_dict() for node in self.nodes],
            'edges': [edge.to_dict() for edge in self.edges],
            'global_timeout': self.global_timeout,
            'retry_policy': self.retry_policy,
            'metadata': self.metadata or {}
        }


class WorkflowBuilder:
    """Builder for creating ADK workflows."""
    
    def __init__(self):
        self.agent_definitions = UNIVERSAL_24_AGENTS
        self.workflow_templates = self._load_templates()
        self.node_counter = 0
    
    def _load_templates(self) -> Dict[str, Any]:
        """Load workflow templates."""
        return {
            'simple_sequential': {
                'type': WorkflowType.SEQUENTIAL,
                'description': 'Simple sequential execution'
            },
            'parallel_analysis': {
                'type': WorkflowType.PARALLEL,
                'description': 'Parallel analysis with synthesis'
            },
            'conditional_routing': {
                'type': WorkflowType.CONDITIONAL,
                'description': 'Conditional execution based on results'
            },
            'iterative_improvement': {
                'type': WorkflowType.LOOP,
                'description': 'Iterative improvement loop'
            }
        }
    
    def build_workflow(self, name: str, agent_ids: List[int], 
                      workflow_type: WorkflowType = WorkflowType.SEQUENTIAL,
                      config: Optional[Dict[str, Any]] = None) -> WorkflowConfig:
        """
        Build workflow from agent IDs.
        
        Args:
            name: Workflow name
            agent_ids: List of agent IDs to include
            workflow_type: Type of workflow
            config: Additional configuration
            
        Returns:
            WorkflowConfig instance
        """
        logger.info(f"Building {workflow_type.value} workflow: {name}")
        
        # Create nodes
        nodes = self._create_nodes(agent_ids, config)
        
        # Create edges based on workflow type
        edges = self._create_edges(nodes, workflow_type, config)
        
        # Create workflow config
        workflow_config = WorkflowConfig(
            name=name,
            description=f"{workflow_type.value} workflow with {len(nodes)} agents",
            workflow_type=workflow_type,
            nodes=nodes,
            edges=edges,
            global_timeout=config.get('timeout', 300) if config else 300,
            retry_policy=config.get('retry_policy') if config else None,
            metadata=config.get('metadata') if config else None
        )
        
        logger.debug(f"Created workflow with {len(nodes)} nodes and {len(edges)} edges")
        
        return workflow_config
    
    def _create_nodes(self, agent_ids: List[int], 
                     config: Optional[Dict[str, Any]]) -> List[WorkflowNode]:
        """Create workflow nodes from agent IDs."""
        nodes = []
        
        for agent_id in agent_ids:
            if agent_id not in self.agent_definitions:
                logger.warning(f"Agent {agent_id} not found, skipping")
                continue
            
            agent_def = self.agent_definitions[agent_id]
            node_id = f"node_{self.node_counter}"
            self.node_counter += 1
            
            # Create node
            node = WorkflowNode(
                id=node_id,
                agent_id=agent_id,
                agent_name=agent_def.name,
                inputs=self._get_node_inputs(agent_def, config),
                outputs=self._get_node_outputs(agent_def),
                conditions=self._get_node_conditions(agent_def, config),
                retry_policy=self._get_retry_policy(agent_def, config)
            )
            
            nodes.append(node)
        
        return nodes
    
    def _create_edges(self, nodes: List[WorkflowNode], 
                     workflow_type: WorkflowType,
                     config: Optional[Dict[str, Any]]) -> List[WorkflowEdge]:
        """Create edges based on workflow type."""
        edges = []
        
        if workflow_type == WorkflowType.SEQUENTIAL:
            # Connect nodes sequentially
            for i in range(len(nodes) - 1):
                edge = WorkflowEdge(
                    from_node=nodes[i].id,
                    to_node=nodes[i + 1].id
                )
                edges.append(edge)
                
        elif workflow_type == WorkflowType.PARALLEL:
            # Create hub pattern
            if len(nodes) > 2:
                # First node distributes to all others
                for i in range(1, len(nodes) - 1):
                    edge = WorkflowEdge(
                        from_node=nodes[0].id,
                        to_node=nodes[i].id
                    )
                    edges.append(edge)
                
                # All converge to last node
                for i in range(1, len(nodes) - 1):
                    edge = WorkflowEdge(
                        from_node=nodes[i].id,
                        to_node=nodes[-1].id
                    )
                    edges.append(edge)
                    
        elif workflow_type == WorkflowType.CONDITIONAL:
            # Create conditional branches
            if len(nodes) > 1:
                # First node decides routing
                for i in range(1, len(nodes)):
                    edge = WorkflowEdge(
                        from_node=nodes[0].id,
                        to_node=nodes[i].id,
                        condition=f"condition_{i}"
                    )
                    edges.append(edge)
                    
        elif workflow_type == WorkflowType.LOOP:
            # Create loop structure
            if len(nodes) > 1:
                # Sequential with loop back
                for i in range(len(nodes) - 1):
                    edge = WorkflowEdge(
                        from_node=nodes[i].id,
                        to_node=nodes[i + 1].id
                    )
                    edges.append(edge)
                
                # Loop back edge
                edge = WorkflowEdge(
                    from_node=nodes[-1].id,
                    to_node=nodes[0].id,
                    condition="continue_loop"
                )
                edges.append(edge)
        
        return edges
    
    def _get_node_inputs(self, agent_def: AgentDefinition, 
                        config: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Get inputs for a node."""
        inputs = {
            'prompt': '{{workflow.prompt}}',
            'context': '{{workflow.context}}'
        }
        
        # Add agent-specific inputs
        if agent_def.category == "MEMORY":
            inputs['memory_key'] = '{{agent.memory_key}}'
        elif agent_def.category == "EXECUTION":
            inputs['task'] = '{{workflow.task}}'
        
        # Override with config
        if config and 'node_inputs' in config:
            node_config = config['node_inputs'].get(str(agent_def.id), {})
            inputs.update(node_config)
        
        return inputs
    
    def _get_node_outputs(self, agent_def: AgentDefinition) -> List[str]:
        """Get outputs for a node."""
        # Default outputs
        outputs = ['result', 'metadata']
        
        # Add category-specific outputs
        if agent_def.category == "PLANNING":
            outputs.extend(['plan', 'timeline'])
        elif agent_def.category == "REASONING":
            outputs.extend(['analysis', 'confidence'])
        elif agent_def.category == "MONITORING":
            outputs.extend(['metrics', 'alerts'])
        
        return outputs
    
    def _get_node_conditions(self, agent_def: AgentDefinition,
                           config: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Get execution conditions for a node."""
        if not config or 'node_conditions' not in config:
            return None
        
        return config['node_conditions'].get(str(agent_def.id))
    
    def _get_retry_policy(self, agent_def: AgentDefinition,
                         config: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Get retry policy for a node."""
        # Default retry policy based on agent complexity
        if agent_def.complexity_weight > 0.8:
            default_policy = {
                'max_retries': 3,
                'backoff': 'exponential',
                'initial_delay': 1
            }
        else:
            default_policy = {
                'max_retries': 2,
                'backoff': 'linear',
                'initial_delay': 0.5
            }
        
        # Override with config
        if config and 'retry_policies' in config:
            node_policy = config['retry_policies'].get(str(agent_def.id))
            if node_policy:
                default_policy.update(node_policy)
        
        return default_policy
    
    def build_from_template(self, template_name: str, 
                          agent_ids: List[int],
                          customizations: Optional[Dict[str, Any]] = None) -> WorkflowConfig:
        """Build workflow from a template."""
        if template_name not in self.workflow_templates:
            raise ValueError(f"Unknown template: {template_name}")
        
        template = self.workflow_templates[template_name]
        
        # Apply customizations
        config = {}
        if customizations:
            config.update(customizations)
        
        return self.build_workflow(
            name=f"{template_name}_workflow",
            agent_ids=agent_ids,
            workflow_type=template['type'],
            config=config
        )
    
    def optimize_workflow(self, workflow: WorkflowConfig) -> WorkflowConfig:
        """Optimize workflow for performance."""
        logger.info(f"Optimizing workflow: {workflow.name}")
        
        # Identify parallelization opportunities
        independent_nodes = self._find_independent_nodes(workflow)
        
        if len(independent_nodes) > 1:
            # Convert sequential segments to parallel
            workflow = self._parallelize_nodes(workflow, independent_nodes)
        
        # Add caching for expensive operations
        workflow = self._add_caching(workflow)
        
        # Optimize retry policies
        workflow = self._optimize_retries(workflow)
        
        return workflow
    
    def _find_independent_nodes(self, workflow: WorkflowConfig) -> List[List[str]]:
        """Find nodes that can run in parallel."""
        # Build dependency graph
        dependencies = {}
        for edge in workflow.edges:
            if edge.to_node not in dependencies:
                dependencies[edge.to_node] = []
            dependencies[edge.to_node].append(edge.from_node)
        
        # Find independent node groups
        independent_groups = []
        processed = set()
        
        for node in workflow.nodes:
            if node.id in processed:
                continue
            
            # Find nodes with same dependencies
            node_deps = set(dependencies.get(node.id, []))
            group = [node.id]
            
            for other in workflow.nodes:
                if other.id != node.id and other.id not in processed:
                    other_deps = set(dependencies.get(other.id, []))
                    if node_deps == other_deps:
                        group.append(other.id)
            
            if len(group) > 1:
                independent_groups.append(group)
                processed.update(group)
        
        return independent_groups
    
    def _parallelize_nodes(self, workflow: WorkflowConfig, 
                          independent_groups: List[List[str]]) -> WorkflowConfig:
        """Convert independent nodes to parallel execution."""
        # This would modify the workflow structure
        # For now, just log the opportunity
        for group in independent_groups:
            logger.info(f"Can parallelize nodes: {group}")
        
        return workflow
    
    def _add_caching(self, workflow: WorkflowConfig) -> WorkflowConfig:
        """Add caching to expensive operations."""
        for node in workflow.nodes:
            agent_def = self.agent_definitions.get(node.agent_id)
            if agent_def and agent_def.complexity_weight > 0.7:
                # Add caching metadata
                if not workflow.metadata:
                    workflow.metadata = {}
                if 'caching' not in workflow.metadata:
                    workflow.metadata['caching'] = {}
                
                workflow.metadata['caching'][node.id] = {
                    'enabled': True,
                    'ttl': 3600  # 1 hour
                }
        
        return workflow
    
    def _optimize_retries(self, workflow: WorkflowConfig) -> WorkflowConfig:
        """Optimize retry policies based on node characteristics."""
        for node in workflow.nodes:
            if not node.retry_policy:
                continue
            
            agent_def = self.agent_definitions.get(node.agent_id)
            if agent_def:
                # Reduce retries for fast operations
                if agent_def.complexity_weight < 0.3:
                    node.retry_policy['max_retries'] = 1
                    node.retry_policy['initial_delay'] = 0.1
        
        return workflow
    
    def export_to_adk_config(self, workflow: WorkflowConfig) -> str:
        """Export workflow to ADK configuration format."""
        config = {
            'version': '1.0',
            'workflow': workflow.to_dict(),
            'runtime': {
                'project_id': 'master-architect-v2',
                'region': 'us-central1'
            }
        }
        
        return json.dumps(config, indent=2)
    
    def validate_workflow(self, workflow: WorkflowConfig) -> List[str]:
        """Validate workflow configuration."""
        issues = []
        
        # Check all nodes have valid agents
        for node in workflow.nodes:
            if node.agent_id not in self.agent_definitions:
                issues.append(f"Invalid agent ID: {node.agent_id}")
        
        # Check edges reference valid nodes
        node_ids = {node.id for node in workflow.nodes}
        for edge in workflow.edges:
            if edge.from_node not in node_ids:
                issues.append(f"Invalid from_node: {edge.from_node}")
            if edge.to_node not in node_ids:
                issues.append(f"Invalid to_node: {edge.to_node}")
        
        # Check for cycles in non-loop workflows
        if workflow.workflow_type != WorkflowType.LOOP:
            if self._has_cycle(workflow):
                issues.append("Workflow contains unexpected cycle")
        
        # Check timeout is reasonable
        if workflow.global_timeout > 3600:
            issues.append("Global timeout exceeds 1 hour")
        
        return issues
    
    def _has_cycle(self, workflow: WorkflowConfig) -> bool:
        """Check if workflow has cycles."""
        # Build adjacency list
        graph = {}
        for edge in workflow.edges:
            if edge.from_node not in graph:
                graph[edge.from_node] = []
            graph[edge.from_node].append(edge.to_node)
        
        # DFS to detect cycle
        visited = set()
        rec_stack = set()
        
        def has_cycle_util(node):
            visited.add(node)
            rec_stack.add(node)
            
            for neighbor in graph.get(node, []):
                if neighbor not in visited:
                    if has_cycle_util(neighbor):
                        return True
                elif neighbor in rec_stack:
                    return True
            
            rec_stack.remove(node)
            return False
        
        for node in workflow.nodes:
            if node.id not in visited:
                if has_cycle_util(node.id):
                    return True
        
        return False
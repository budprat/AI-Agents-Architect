"""Asynchronous Coordinator for parallel sub-agent execution.

This module enables concurrent execution of multiple sub-agents to dramatically
reduce planning time and improve responsiveness.
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional, Callable, Set, Tuple
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
import traceback

from agents.master_architect.sub_agents.sub_agent_registry import SubAgentRegistry

logger = logging.getLogger(__name__)


class TaskStatus(str, Enum):
    """Status of a parallel task."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class ParallelTask:
    """Represents a task to be executed in parallel."""
    task_id: str
    name: str
    agent_name: str
    input_data: Any
    dependencies: List[str] = None
    priority: int = 1
    timeout: float = 30.0
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[Any] = None
    error: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []


class DependencyGraph:
    """Manages task dependencies for parallel execution."""
    
    def __init__(self):
        self.tasks: Dict[str, ParallelTask] = {}
        self.dependencies: Dict[str, Set[str]] = {}
        self.dependents: Dict[str, Set[str]] = {}
    
    def add_task(self, task: ParallelTask):
        """Add a task to the dependency graph."""
        self.tasks[task.task_id] = task
        self.dependencies[task.task_id] = set(task.dependencies)
        
        # Update dependents mapping
        for dep in task.dependencies:
            if dep not in self.dependents:
                self.dependents[dep] = set()
            self.dependents[dep].add(task.task_id)
    
    def get_ready_tasks(self) -> List[ParallelTask]:
        """Get tasks that are ready to run (no pending dependencies)."""
        ready = []
        
        for task_id, task in self.tasks.items():
            if task.status == TaskStatus.PENDING:
                # Check if all dependencies are completed
                deps_completed = all(
                    self.tasks.get(dep_id, ParallelTask("", "", "", "")).status == TaskStatus.COMPLETED
                    for dep_id in self.dependencies[task_id]
                )
                
                if deps_completed:
                    ready.append(task)
        
        # Sort by priority (higher first)
        ready.sort(key=lambda t: t.priority, reverse=True)
        return ready
    
    def mark_completed(self, task_id: str):
        """Mark a task as completed."""
        if task_id in self.tasks:
            self.tasks[task_id].status = TaskStatus.COMPLETED
            self.tasks[task_id].end_time = datetime.utcnow()
    
    def mark_failed(self, task_id: str, error: str):
        """Mark a task as failed."""
        if task_id in self.tasks:
            self.tasks[task_id].status = TaskStatus.FAILED
            self.tasks[task_id].error = error
            self.tasks[task_id].end_time = datetime.utcnow()
    
    def get_dependent_tasks(self, task_id: str) -> Set[str]:
        """Get tasks that depend on the given task."""
        return self.dependents.get(task_id, set())


class AsyncCoordinator:
    """
    Coordinates parallel execution of sub-agents with dependency management,
    progress tracking, and error handling.
    """
    
    def __init__(self, max_concurrent: int = 6):
        self.registry = SubAgentRegistry()
        self.max_concurrent = max_concurrent
        self.active_tasks: Dict[str, asyncio.Task] = {}
        self.execution_metrics: Dict[str, Any] = {}
        
    async def execute_parallel(self, 
                             tasks: List[Dict[str, Any]], 
                             context: Any,
                             progress_callback: Optional[Callable] = None) -> Dict[str, Any]:
        """
        Execute multiple tasks in parallel with dependency management.
        
        Args:
            tasks: List of task definitions
            context: Shared context for all tasks
            progress_callback: Optional callback for progress updates
            
        Returns:
            Dictionary of results keyed by task name
        """
        start_time = datetime.utcnow()
        
        # Convert to ParallelTask objects
        parallel_tasks = self._create_parallel_tasks(tasks)
        
        # Build dependency graph
        dep_graph = DependencyGraph()
        for task in parallel_tasks:
            dep_graph.add_task(task)
        
        # Execute tasks
        results = await self._execute_with_dependencies(
            dep_graph, 
            context, 
            progress_callback
        )
        
        # Calculate metrics
        end_time = datetime.utcnow()
        self.execution_metrics = {
            "total_time": (end_time - start_time).total_seconds(),
            "tasks_completed": len([t for t in parallel_tasks if t.status == TaskStatus.COMPLETED]),
            "tasks_failed": len([t for t in parallel_tasks if t.status == TaskStatus.FAILED]),
            "average_task_time": self._calculate_average_time(parallel_tasks)
        }
        
        logger.info(f"Parallel execution completed: {self.execution_metrics}")
        
        return results
    
    async def execute_simple(self, 
                           agent_tasks: List[Tuple[str, str, Any]],
                           timeout: float = 30.0) -> Dict[str, Any]:
        """
        Simple parallel execution without dependencies.
        
        Args:
            agent_tasks: List of (task_name, agent_name, input_data) tuples
            timeout: Timeout for each task
            
        Returns:
            Dictionary of results
        """
        tasks = []
        for task_name, agent_name, input_data in agent_tasks:
            task = ParallelTask(
                task_id=task_name,
                name=task_name,
                agent_name=agent_name,
                input_data=input_data,
                timeout=timeout
            )
            tasks.append(task)
        
        # Create coroutines
        coroutines = [
            self._execute_single_task(task, {})
            for task in tasks
        ]
        
        # Run all tasks concurrently
        results = await asyncio.gather(*coroutines, return_exceptions=True)
        
        # Format results
        formatted_results = {}
        for task, result in zip(tasks, results):
            if isinstance(result, Exception):
                formatted_results[task.name] = {
                    "error": str(result),
                    "status": "failed"
                }
            else:
                formatted_results[task.name] = result
        
        return formatted_results
    
    async def _execute_with_dependencies(self,
                                       dep_graph: DependencyGraph,
                                       context: Any,
                                       progress_callback: Optional[Callable]) -> Dict[str, Any]:
        """Execute tasks respecting dependencies."""
        results = {}
        semaphore = asyncio.Semaphore(self.max_concurrent)
        
        while True:
            # Get ready tasks
            ready_tasks = dep_graph.get_ready_tasks()
            
            if not ready_tasks:
                # Check if we're done
                pending = [t for t in dep_graph.tasks.values() 
                          if t.status in [TaskStatus.PENDING, TaskStatus.RUNNING]]
                if not pending:
                    break
                
                # Wait a bit for running tasks to complete
                await asyncio.sleep(0.1)
                continue
            
            # Start ready tasks
            for task in ready_tasks:
                task.status = TaskStatus.RUNNING
                task.start_time = datetime.utcnow()
                
                # Create coroutine with semaphore
                coro = self._execute_task_with_semaphore(
                    task, context, dep_graph, results, semaphore
                )
                
                # Start task
                asyncio_task = asyncio.create_task(coro)
                self.active_tasks[task.task_id] = asyncio_task
                
                # Progress callback
                if progress_callback:
                    await progress_callback({
                        "event": "task_started",
                        "task": task.name,
                        "total": len(dep_graph.tasks),
                        "completed": len(results)
                    })
        
        # Wait for all tasks to complete
        if self.active_tasks:
            await asyncio.gather(*self.active_tasks.values(), return_exceptions=True)
        
        return results
    
    async def _execute_task_with_semaphore(self,
                                         task: ParallelTask,
                                         context: Any,
                                         dep_graph: DependencyGraph,
                                         results: Dict[str, Any],
                                         semaphore: asyncio.Semaphore):
        """Execute a single task with semaphore control."""
        async with semaphore:
            try:
                # Get dependency results
                dep_results = {
                    dep_id: results.get(dep_id)
                    for dep_id in task.dependencies
                }
                
                # Execute task
                result = await self._execute_single_task(task, context, dep_results)
                
                # Store result
                results[task.task_id] = result
                task.result = result
                dep_graph.mark_completed(task.task_id)
                
            except Exception as e:
                error_msg = f"Task {task.name} failed: {str(e)}\n{traceback.format_exc()}"
                logger.error(error_msg)
                
                results[task.task_id] = {"error": str(e), "status": "failed"}
                dep_graph.mark_failed(task.task_id, str(e))
                
                # Cancel dependent tasks
                await self._cancel_dependent_tasks(task.task_id, dep_graph)
            
            finally:
                # Remove from active tasks
                self.active_tasks.pop(task.task_id, None)
    
    async def _execute_single_task(self,
                                 task: ParallelTask,
                                 context: Any,
                                 dep_results: Optional[Dict[str, Any]] = None) -> Any:
        """Execute a single task with timeout."""
        # Get sub-agent
        agent = self.registry.get_agent(task.agent_name)
        if not agent:
            raise ValueError(f"Sub-agent '{task.agent_name}' not found")
        
        # Prepare input with dependency results
        if dep_results:
            enhanced_input = {
                "input": task.input_data,
                "dependencies": dep_results,
                "context": context
            }
        else:
            enhanced_input = task.input_data
        
        # Execute with timeout
        try:
            result = await asyncio.wait_for(
                agent.process(context, enhanced_input),
                timeout=task.timeout
            )
            return result
            
        except asyncio.TimeoutError:
            raise TimeoutError(f"Task {task.name} timed out after {task.timeout}s")
    
    async def _cancel_dependent_tasks(self, 
                                    failed_task_id: str, 
                                    dep_graph: DependencyGraph):
        """Cancel tasks that depend on a failed task."""
        dependents = dep_graph.get_dependent_tasks(failed_task_id)
        
        for dep_id in dependents:
            if dep_id in self.active_tasks:
                self.active_tasks[dep_id].cancel()
            
            if dep_id in dep_graph.tasks:
                dep_graph.tasks[dep_id].status = TaskStatus.CANCELLED
                dep_graph.tasks[dep_id].error = f"Cancelled due to failure of {failed_task_id}"
    
    def _create_parallel_tasks(self, task_definitions: List[Dict[str, Any]]) -> List[ParallelTask]:
        """Create ParallelTask objects from task definitions."""
        tasks = []
        
        for i, task_def in enumerate(task_definitions):
            task = ParallelTask(
                task_id=task_def.get("id", f"task_{i}"),
                name=task_def.get("name", f"Task {i}"),
                agent_name=task_def.get("agent"),
                input_data=task_def.get("input", ""),
                dependencies=task_def.get("dependencies", []),
                priority=task_def.get("priority", 1),
                timeout=task_def.get("timeout", 30.0)
            )
            tasks.append(task)
        
        return tasks
    
    def _calculate_average_time(self, tasks: List[ParallelTask]) -> float:
        """Calculate average execution time for completed tasks."""
        completed_times = []
        
        for task in tasks:
            if task.status == TaskStatus.COMPLETED and task.start_time and task.end_time:
                duration = (task.end_time - task.start_time).total_seconds()
                completed_times.append(duration)
        
        return sum(completed_times) / len(completed_times) if completed_times else 0.0
    
    def get_execution_metrics(self) -> Dict[str, Any]:
        """Get metrics from the last execution."""
        return self.execution_metrics
    
    async def cancel_all_tasks(self):
        """Cancel all active tasks."""
        for task_id, task in self.active_tasks.items():
            if not task.done():
                task.cancel()
                logger.info(f"Cancelled task: {task_id}")
        
        self.active_tasks.clear()
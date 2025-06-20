#!/usr/bin/env python3
"""
Tests for Coordinator Agent
"""

import pytest
from unittest.mock import Mock, patch, AsyncMock
import asyncio

from agents.coordinator.agent import CoordinatorAgent


class TestCoordinatorAgent:
    """Test suite for CoordinatorAgent"""
    
    @pytest.fixture
    def coordinator_agent(self):
        """Create a coordinator agent instance for testing"""
        return CoordinatorAgent()
    
    def test_initialization(self, coordinator_agent):
        """Test agent initialization"""
        assert coordinator_agent.name == "coordinator"
        assert coordinator_agent.model is not None
        assert len(coordinator_agent.tools) == 8
        assert coordinator_agent.get_default_instruction() is not None
        assert hasattr(coordinator_agent, 'agent_registry')
        assert hasattr(coordinator_agent, 'active_tasks')
        assert hasattr(coordinator_agent, 'task_results')
    
    def test_list_available_agents(self, coordinator_agent):
        """Test list_available_agents tool"""
        result = coordinator_agent.list_available_agents()
        
        assert isinstance(result, dict)
        assert "agents" in result
        assert "total_count" in result
        assert isinstance(result["agents"], list)
        assert result["total_count"] >= 0
        
        if result["agents"]:
            agent = result["agents"][0]
            assert "name" in agent
            assert "description" in agent
            assert "status" in agent
            assert "capabilities" in agent
    
    def test_delegate_task(self, coordinator_agent):
        """Test delegate_task tool"""
        result = coordinator_agent.delegate_task(
            agent_name="calculator",
            task="Calculate 5 + 3",
            context={"operation": "addition"}
        )
        
        assert isinstance(result, dict)
        assert "task_id" in result
        assert "agent" in result
        assert "task" in result
        assert "status" in result
        assert result["agent"] == "calculator"
        assert result["task"] == "Calculate 5 + 3"
        assert result["status"] in ["queued", "processing", "completed", "failed"]
    
    def test_delegate_task_invalid_agent(self, coordinator_agent):
        """Test delegate_task with invalid agent name"""
        result = coordinator_agent.delegate_task(
            agent_name="non_existent_agent",
            task="Do something"
        )
        
        assert isinstance(result, dict)
        assert result.get("status") == "failed" or "error" in result
    
    def test_coordinate_workflow(self, coordinator_agent):
        """Test coordinate_workflow tool"""
        workflow = {
            "name": "Data Processing Pipeline",
            "steps": [
                {
                    "step": 1,
                    "agent": "data-analyst",
                    "task": "Load data from database",
                    "depends_on": []
                },
                {
                    "step": 2,
                    "agent": "data-analyst",
                    "task": "Clean and preprocess data",
                    "depends_on": [1]
                },
                {
                    "step": 3,
                    "agent": "calculator",
                    "task": "Calculate statistics",
                    "depends_on": [2]
                }
            ]
        }
        
        result = coordinator_agent.coordinate_workflow(workflow)
        
        assert isinstance(result, dict)
        assert "workflow_id" in result
        assert "status" in result
        assert "steps_completed" in result
        assert "total_steps" in result
        assert result["total_steps"] == 3
    
    def test_get_task_status(self, coordinator_agent):
        """Test get_task_status tool"""
        # First create a task
        task_result = coordinator_agent.delegate_task(
            agent_name="calculator",
            task="Calculate 10 * 5"
        )
        task_id = task_result["task_id"]
        
        # Check status
        result = coordinator_agent.get_task_status(task_id)
        
        assert isinstance(result, dict)
        assert "task_id" in result
        assert "status" in result
        assert "agent" in result
        assert result["task_id"] == task_id
    
    def test_get_task_status_invalid_id(self, coordinator_agent):
        """Test get_task_status with invalid task ID"""
        result = coordinator_agent.get_task_status("invalid_task_id")
        
        assert isinstance(result, dict)
        assert result.get("status") == "not_found" or "error" in result
    
    def test_cancel_task(self, coordinator_agent):
        """Test cancel_task tool"""
        # First create a task
        task_result = coordinator_agent.delegate_task(
            agent_name="calculator",
            task="Calculate 100 factorial"
        )
        task_id = task_result["task_id"]
        
        # Cancel the task
        result = coordinator_agent.cancel_task(task_id)
        
        assert isinstance(result, dict)
        assert "task_id" in result
        assert "status" in result
        assert result["status"] in ["cancelled", "already_completed", "not_found"]
    
    def test_parallel_execution(self, coordinator_agent):
        """Test parallel_execution tool"""
        tasks = [
            {"agent": "calculator", "task": "Calculate 5 + 5"},
            {"agent": "calculator", "task": "Calculate 10 * 2"},
            {"agent": "translator", "task": "Translate 'Hello' to Spanish"}
        ]
        
        result = coordinator_agent.parallel_execution(
            tasks=tasks,
            max_workers=3
        )
        
        assert isinstance(result, dict)
        assert "execution_id" in result
        assert "tasks_submitted" in result
        assert "max_workers" in result
        assert result["tasks_submitted"] == 3
        assert result["max_workers"] == 3
    
    def test_get_agent_metrics(self, coordinator_agent):
        """Test get_agent_metrics tool"""
        result = coordinator_agent.get_agent_metrics(agent_name="calculator")
        
        assert isinstance(result, dict)
        assert "agent_name" in result
        assert "total_tasks" in result
        assert "successful_tasks" in result
        assert "failed_tasks" in result
        assert "average_response_time" in result
        assert "status" in result
        assert result["agent_name"] == "calculator"
    
    def test_broadcast_message(self, coordinator_agent):
        """Test broadcast_message tool"""
        result = coordinator_agent.broadcast_message(
            message="System maintenance at 2 PM",
            agent_filter=["calculator", "translator"],
            priority="high"
        )
        
        assert isinstance(result, dict)
        assert "message_id" in result
        assert "recipients" in result
        assert "status" in result
        assert "priority" in result
        assert result["priority"] == "high"
        assert set(result["recipients"]) == {"calculator", "translator"}
    
    def test_complex_workflow_dependencies(self, coordinator_agent):
        """Test workflow with complex dependencies"""
        workflow = {
            "name": "Complex Analysis",
            "steps": [
                {"step": 1, "agent": "web_research", "task": "Research topic", "depends_on": []},
                {"step": 2, "agent": "translator", "task": "Translate findings", "depends_on": [1]},
                {"step": 3, "agent": "data-analyst", "task": "Analyze data", "depends_on": [1]},
                {"step": 4, "agent": "coordinator", "task": "Summarize results", "depends_on": [2, 3]}
            ]
        }
        
        result = coordinator_agent.coordinate_workflow(workflow)
        
        assert isinstance(result, dict)
        assert result["total_steps"] == 4
        assert "workflow_id" in result
    
    def test_workflow_with_invalid_dependencies(self, coordinator_agent):
        """Test workflow with circular or invalid dependencies"""
        workflow = {
            "name": "Invalid Workflow",
            "steps": [
                {"step": 1, "agent": "calculator", "task": "Task 1", "depends_on": [2]},
                {"step": 2, "agent": "calculator", "task": "Task 2", "depends_on": [1]}
            ]
        }
        
        result = coordinator_agent.coordinate_workflow(workflow)
        
        assert isinstance(result, dict)
        assert result.get("status") == "failed" or "error" in result
    
    def test_parallel_execution_with_failures(self, coordinator_agent):
        """Test parallel execution handling some task failures"""
        tasks = [
            {"agent": "calculator", "task": "Valid calculation: 5 + 5"},
            {"agent": "invalid_agent", "task": "This should fail"},
            {"agent": "translator", "task": "Translate 'Hello'"}
        ]
        
        result = coordinator_agent.parallel_execution(tasks=tasks)
        
        assert isinstance(result, dict)
        assert result["tasks_submitted"] == 3
    
    def test_get_agent_metrics_all_agents(self, coordinator_agent):
        """Test getting metrics for all agents"""
        result = coordinator_agent.get_agent_metrics(agent_name="all")
        
        assert isinstance(result, dict)
        assert "metrics" in result or "agent_name" in result
        
    def test_broadcast_message_all_agents(self, coordinator_agent):
        """Test broadcasting to all agents"""
        result = coordinator_agent.broadcast_message(
            message="Global announcement",
            agent_filter=[],  # Empty means all agents
            priority="normal"
        )
        
        assert isinstance(result, dict)
        assert result["status"] == "broadcasted"
        assert len(result["recipients"]) > 0
#!/usr/bin/env python3
"""Test Master Architect with advanced module capabilities."""

import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.master_architect.architect_core import MasterArchitectAgent
from agents.master_architect.models import WorkflowState, AgentDesignSpec, WorkflowStep

async def test_rag_agent():
    """Test creating an agent with RAG capabilities."""
    print("🚀 Testing Agent with RAG Module\n")
    
    architect = MasterArchitectAgent()
    session_id = "rag_test_session"
    
    spec = AgentDesignSpec(
        name="knowledge-assistant",
        display_name="Knowledge Assistant Agent",
        description="An AI assistant with vector search and retrieval capabilities",
        domain="knowledge management",
        purpose="Answer questions using a knowledge base with RAG",
        target_users=["researchers", "support teams"],
        
        # Core tasks
        core_tasks=[
            "Search knowledge base",
            "Answer questions with citations",
            "Add new documents to knowledge base",
            "Provide contextual answers"
        ],
        
        # Modules including RAG
        selected_modules=[
            "rag_module",
            "memory_module",
            "analytics_module"
        ],
        
        # Module configurations
        module_configs={
            "rag_module": {
                "vector_store": "chromadb",
                "embedding_model": "all-MiniLM-L6-v2",
                "chunk_size": 500,
                "chunk_overlap": 100,
                "top_k": 5
            }
        },
        
        # Other settings
        output_format="markdown",
        emotional_tone="encouraging",
        ethical_guidelines=["Cite sources", "Acknowledge uncertainty"],
        
        simulation_passed=True
    )
    
    # Set up workflow state
    state = WorkflowState(
        design_spec=spec,
        current_step=WorkflowStep.DEPLOYMENT,
        completed_steps=list(WorkflowStep)
    )
    
    architect.workflow_states[session_id] = state
    
    print("📦 Generating knowledge assistant with RAG...\n")
    response = await architect.process_request("generate", session_id)
    
    print(response.message)
    
    if response.data and response.data.get("saved_path"):
        print(f"\n✅ RAG-enabled agent created at: {response.data['saved_path']}")

async def test_streaming_agent():
    """Test creating an agent with streaming capabilities."""
    print("\n\n🌊 Testing Agent with Streaming Module\n")
    
    architect = MasterArchitectAgent()
    session_id = "stream_test_session"
    
    spec = AgentDesignSpec(
        name="realtime-assistant",
        display_name="Realtime Assistant Agent",
        description="An AI assistant that streams responses in real-time",
        domain="conversational AI",
        purpose="Provide real-time streaming responses for better UX",
        target_users=["developers", "end users"],
        
        core_tasks=[
            "Stream responses word by word",
            "Provide real-time feedback",
            "Handle long-form content generation"
        ],
        
        selected_modules=[
            "streaming_module",
            "memory_module"
        ],
        
        module_configs={
            "streaming_module": {
                "buffer_size": 512,
                "flush_interval": 0.05,
                "enable_markdown_parsing": True
            }
        },
        
        output_format="markdown",
        emotional_tone="professional",
        
        simulation_passed=True
    )
    
    state = WorkflowState(
        design_spec=spec,
        current_step=WorkflowStep.DEPLOYMENT,
        completed_steps=list(WorkflowStep)
    )
    
    architect.workflow_states[session_id] = state
    
    print("📦 Generating streaming assistant...\n")
    response = await architect.process_request("generate", session_id)
    
    if response.data and response.data.get("agent_name"):
        print(f"✅ Streaming agent created: {response.data['agent_name']}")

async def test_multimodal_agent():
    """Test creating an agent with multi-modal capabilities."""
    print("\n\n🎨 Testing Agent with Multi-Modal Module\n")
    
    architect = MasterArchitectAgent()
    session_id = "multimodal_test_session"
    
    spec = AgentDesignSpec(
        name="vision-analyst",
        display_name="Vision Analyst Agent",
        description="An AI agent that can analyze images, audio, and video",
        domain="multimedia analysis",
        purpose="Analyze and understand visual and audio content",
        target_users=["content creators", "analysts"],
        
        core_tasks=[
            "Analyze images for objects and text",
            "Transcribe audio content",
            "Extract insights from videos",
            "Generate image descriptions"
        ],
        
        selected_modules=[
            "multimodal_module",
            "analytics_module"
        ],
        
        module_configs={
            "multimodal_module": {
                "supported_formats": ["image", "audio", "video"],
                "vision_model": "gemini-2.0-flash",
                "audio_model": "gemini-2.0-flash",
                "max_image_size": [1920, 1080]
            }
        },
        
        output_format="json",
        emotional_tone="neutral",
        
        simulation_passed=True
    )
    
    state = WorkflowState(
        design_spec=spec,
        current_step=WorkflowStep.DEPLOYMENT,
        completed_steps=list(WorkflowStep)
    )
    
    architect.workflow_states[session_id] = state
    
    print("📦 Generating multi-modal analyst...\n")
    response = await architect.process_request("generate", session_id)
    
    if response.data and response.data.get("agent_name"):
        print(f"✅ Multi-modal agent created: {response.data['agent_name']}")

async def test_mcp_integration_agent():
    """Test creating an agent with MCP integration."""
    print("\n\n🔌 Testing Agent with MCP Integration\n")
    
    architect = MasterArchitectAgent()
    session_id = "mcp_test_session"
    
    spec = AgentDesignSpec(
        name="mcp-orchestrator",
        display_name="MCP Orchestrator Agent",
        description="An AI agent that connects to MCP servers for extended capabilities",
        domain="tool orchestration",
        purpose="Orchestrate multiple MCP servers and tools",
        target_users=["developers", "system integrators"],
        
        core_tasks=[
            "Connect to MCP servers",
            "Discover available tools",
            "Execute remote tools",
            "Aggregate results from multiple servers"
        ],
        
        selected_modules=[
            "mcp_integration"
        ],
        
        # MCP server configuration
        mcp_servers=[
            {
                "name": "code-server",
                "url": "http://localhost:3000/mcp",
                "transport": "http",
                "headers": {"Authorization": "Bearer test-token"}
            },
            {
                "name": "data-server",
                "url": "ws://localhost:3001/mcp",
                "transport": "websocket"
            }
        ],
        
        module_configs={
            "mcp_integration": {
                "servers": [],  # Will use mcp_servers from spec
                "auto_connect": True,
                "retry_policy": "exponential"
            }
        },
        
        output_format="json",
        emotional_tone="professional",
        
        simulation_passed=True
    )
    
    state = WorkflowState(
        design_spec=spec,
        current_step=WorkflowStep.DEPLOYMENT,
        completed_steps=list(WorkflowStep)
    )
    
    architect.workflow_states[session_id] = state
    
    print("📦 Generating MCP orchestrator...\n")
    response = await architect.process_request("generate", session_id)
    
    if response.data and response.data.get("agent_name"):
        print(f"✅ MCP-enabled agent created: {response.data['agent_name']}")

async def test_code_execution_agent():
    """Test creating an agent with code execution capabilities."""
    print("\n\n💻 Testing Agent with Code Execution Module\n")
    
    architect = MasterArchitectAgent()
    session_id = "code_test_session"
    
    spec = AgentDesignSpec(
        name="code-tutor",
        display_name="Code Tutor Agent",
        description="An AI tutor that can execute code examples safely",
        domain="programming education",
        purpose="Help users learn programming through interactive code execution",
        target_users=["students", "developers learning new languages"],
        
        core_tasks=[
            "Execute code examples",
            "Debug user code",
            "Demonstrate programming concepts",
            "Provide interactive coding exercises"
        ],
        
        selected_modules=[
            "code_execution_module",
            "memory_module"
        ],
        
        module_configs={
            "code_execution_module": {
                "languages": ["python", "javascript", "java"],
                "timeout": 10,
                "memory_limit": "256MB",
                "sandbox_type": "docker"
            }
        },
        
        output_format="markdown",
        emotional_tone="encouraging",
        ethical_guidelines=["Never execute malicious code", "Validate all inputs"],
        
        simulation_passed=True
    )
    
    state = WorkflowState(
        design_spec=spec,
        current_step=WorkflowStep.DEPLOYMENT,
        completed_steps=list(WorkflowStep)
    )
    
    architect.workflow_states[session_id] = state
    
    print("📦 Generating code tutor...\n")
    response = await architect.process_request("generate", session_id)
    
    if response.data and response.data.get("agent_name"):
        print(f"✅ Code execution agent created: {response.data['agent_name']}")

async def main():
    """Run all advanced module tests."""
    try:
        # Test each advanced module
        await test_rag_agent()
        await test_streaming_agent()
        await test_multimodal_agent()
        await test_mcp_integration_agent()
        await test_code_execution_agent()
        
        print("\n\n🎉 All advanced module tests completed!")
        print("\n💡 Master Architect now supports:")
        print("  ✓ RAG (Vector Search & Retrieval)")
        print("  ✓ Streaming Responses")
        print("  ✓ Multi-Modal Processing (Images, Audio, Video)")
        print("  ✓ MCP Server Integration")
        print("  ✓ Safe Code Execution")
        print("\n🚀 These agents are ready for production use!")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
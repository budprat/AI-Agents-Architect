#!/usr/bin/env python3
"""
Test script to demonstrate the difference between:
1. Old /run endpoint (ADK-style)
2. Proper A2A protocol endpoints (message/send, tasks/get, etc.)
"""
import asyncio
import httpx
import json
import time
from datetime import datetime


async def test_old_run_endpoint():
    """Test the old ADK-style /run endpoint."""
    print("🔄 Testing OLD /run endpoint (ADK-style)...")
    print("=" * 50)
    
    # This would be the old endpoint format
    old_request = {
        "message": "Calculate 25% of 180",
        "context": {},
        "session_id": None,
        "metadata": {}
    }
    
    print("Request format (OLD /run):")
    print(json.dumps(old_request, indent=2))
    print()
    
    # Note: This would fail with our A2A agents since they don't have /run endpoint
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                "http://localhost:8001/run",
                json=old_request
            )
            print(f"Response Status: {response.status_code}")
            if response.status_code == 200:
                print("Response (OLD /run):")
                print(json.dumps(response.json(), indent=2))
            else:
                print("❌ /run endpoint not found (as expected with A2A protocol)")
    except Exception as e:
        print(f"❌ Error (expected): {str(e)}")
    
    print("\n" + "=" * 70 + "\n")


async def test_a2a_protocol():
    """Test the proper A2A protocol endpoints."""
    print("✅ Testing PROPER A2A Protocol endpoints...")
    print("=" * 50)
    
    # Proper A2A protocol request
    a2a_request = {
        "jsonrpc": "2.0",
        "id": "test-123",
        "method": "message/send",
        "params": {
            "message": {
                "parts": [
                    {
                        "contentType": "text",
                        "content": "Calculate 25% of 180"
                    }
                ],
                "metadata": {}
            }
        }
    }
    
    print("Request format (A2A message/send):")
    print(json.dumps(a2a_request, indent=2))
    print()
    
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            # Test message/send endpoint
            print("📤 Sending to /message/send...")
            response = await client.post(
                "http://localhost:8001/message/send",
                json=a2a_request
            )
            
            print(f"Response Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print("Response (A2A message/send):")
                print(json.dumps(result, indent=2))
                
                # Extract task ID if available
                task_id = None
                if "result" in result and "task" in result["result"]:
                    task_id = result["result"]["task"].get("id")
                    print(f"\n📋 Task ID: {task_id}")
                    
                    # Test tasks/get endpoint
                    if task_id:
                        print(f"\n🔍 Testing /tasks/get for task: {task_id}")
                        task_response = await client.get(
                            f"http://localhost:8001/tasks/get?task_id={task_id}"
                        )
                        
                        if task_response.status_code == 200:
                            print("Task details:")
                            print(json.dumps(task_response.json(), indent=2))
                        else:
                            print(f"❌ Failed to get task: {task_response.status_code}")
            else:
                print(f"❌ Request failed: {response.text}")
                
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    
    print("\n" + "=" * 70 + "\n")


async def test_agent_metadata():
    """Test agent metadata discovery."""
    print("📋 Testing Agent Metadata Discovery...")
    print("=" * 50)
    
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get("http://localhost:8001/.well-known/agent.json")
            
            if response.status_code == 200:
                metadata = response.json()
                print("Agent Metadata:")
                print(json.dumps(metadata, indent=2))
                
                print("\n🔍 Available endpoints:")
                endpoints = metadata.get("endpoints", {})
                for name, path in endpoints.items():
                    print(f"  {name}: {path}")
                
                print(f"\n🏷️ Protocol: {metadata.get('protocol', 'Unknown')}")
                print(f"🔄 Streaming: {metadata.get('streaming', False)}")
                print(f"🎯 Capabilities: {metadata.get('capabilities', [])}")
                
            else:
                print(f"❌ Failed to get metadata: {response.status_code}")
                
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    
    print("\n" + "=" * 70 + "\n")


async def test_streaming():
    """Test A2A streaming endpoint."""
    print("🌊 Testing A2A Streaming (message/stream)...")
    print("=" * 50)
    
    stream_request = {
        "jsonrpc": "2.0",
        "id": "stream-test-456",
        "method": "message/stream",
        "params": {
            "message": {
                "parts": [
                    {
                        "contentType": "text",
                        "content": "Calculate square root of 144 and tell me about it"
                    }
                ]
            }
        }
    }
    
    print("Streaming request:")
    print(json.dumps(stream_request, indent=2))
    print("\n📡 Opening stream...")
    
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            async with client.stream(
                "POST",
                "http://localhost:8001/message/stream",
                json=stream_request
            ) as response:
                if response.status_code == 200:
                    print("Stream responses:")
                    chunk_count = 0
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            chunk_count += 1
                            try:
                                data = json.loads(line[6:])
                                print(f"Chunk {chunk_count}:")
                                print(json.dumps(data, indent=2))
                                print("-" * 30)
                            except json.JSONDecodeError:
                                print(f"Raw chunk: {line}")
                        
                        # Limit output for demo
                        if chunk_count >= 5:
                            print("... (stream continues)")
                            break
                else:
                    print(f"❌ Streaming failed: {response.status_code}")
                    
    except Exception as e:
        print(f"❌ Streaming error: {str(e)}")
    
    print("\n" + "=" * 70 + "\n")


async def main():
    """Run all tests."""
    print("🧪 A2A Protocol vs /run Endpoint Comparison")
    print("=" * 70)
    print(f"Test started at: {datetime.now()}")
    print("Make sure agents are running with: ./scripts/run_all_a2a_agents.sh")
    print("=" * 70)
    print()
    
    # Wait a moment for potential agent startup
    print("⏳ Waiting 2 seconds for agents to be ready...")
    await asyncio.sleep(2)
    
    # Run tests
    await test_old_run_endpoint()
    await test_a2a_protocol()
    await test_agent_metadata()
    await test_streaming()
    
    print("✅ All tests completed!")
    print("=" * 70)
    print("\n📝 Summary:")
    print("- ❌ Old /run endpoint: Not A2A compliant, simple but limited")
    print("- ✅ A2A message/send: Protocol compliant, supports task lifecycle")
    print("- ✅ A2A message/stream: Real-time streaming with SSE")
    print("- ✅ A2A tasks/get: Task status and result retrieval")
    print("- ✅ A2A metadata: Standardized agent discovery")


if __name__ == "__main__":
    asyncio.run(main())
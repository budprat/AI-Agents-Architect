#!/usr/bin/env python3
"""
Example: Vision Agent Usage
Demonstrates image analysis, document processing, and multi-modal capabilities.
"""

import asyncio
import base64
from agents import AgentFactory
from common.a2a_client import A2AClient


async def example_image_analysis():
    """Example: Basic image analysis."""
    print("=== Image Analysis Example ===")
    
    # Create vision agent
    agent_wrapper = AgentFactory.create("vision")
    agent = agent_wrapper.agent
    
    # Create a simple test image (1x1 pixel PNG in base64)
    test_image_base64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    
    # Analyze image with context
    response = await agent._run_agent(
        "What do you see in this image?",
        {
            "files": [{
                "name": "test.png",
                "type": "image",
                "content": test_image_base64,
                "encoding": "base64",
                "mimeType": "image/png"
            }]
        },
        "example_session_1"
    )
    
    print(f"Status: {response['status']}")
    print(f"Response: {response['message'][:500]}...")
    if 'vision_analysis' in response['data']:
        print(f"Image format: {response['data']['vision_analysis']['image_info']['format']}")


async def example_url_image_analysis():
    """Example: Analyze image from URL."""
    print("\n=== URL Image Analysis Example ===")
    
    agent_wrapper = AgentFactory.create("vision")
    agent = agent_wrapper.agent
    
    # Analyze image from URL
    response = await agent._run_agent(
        "Analyze this image: https://via.placeholder.com/300x200.png?text=Sample+Image",
        {},
        "example_session_2"
    )
    
    print(f"Status: {response['status']}")
    print(f"Response: {response['message'][:300]}...")


async def example_chart_analysis():
    """Example: Chart and graph analysis."""
    print("\n=== Chart Analysis Example ===")
    
    agent_wrapper = AgentFactory.create("vision")
    agent = agent_wrapper.agent
    
    # Create mock chart data
    chart_image = test_image_base64  # In real usage, this would be an actual chart
    
    response = await agent._run_agent(
        "Analyze this sales chart and extract the key trends",
        {
            "files": [{
                "name": "sales_chart.png",
                "type": "image",
                "content": chart_image,
                "encoding": "base64",
                "mimeType": "image/png"
            }]
        },
        "example_session_3"
    )
    
    print(f"Status: {response['status']}")
    print(f"Analysis type: Chart analysis")
    print(f"Response: {response['message'][:400]}...")


async def example_ocr_text_extraction():
    """Example: OCR text extraction."""
    print("\n=== OCR Text Extraction Example ===")
    
    agent_wrapper = AgentFactory.create("vision")
    agent = agent_wrapper.agent
    
    response = await agent._run_agent(
        "Extract all text from this image",
        {
            "files": [{
                "name": "document_scan.png",
                "type": "image",
                "content": test_image_base64,
                "encoding": "base64",
                "mimeType": "image/png"
            }]
        },
        "example_session_4"
    )
    
    print(f"Status: {response['status']}")
    print(f"Response: {response['message'][:400]}...")


async def example_document_analysis():
    """Example: Document processing."""
    print("\n=== Document Analysis Example ===")
    
    agent_wrapper = AgentFactory.create("vision")
    agent = agent_wrapper.agent
    
    # Mock PDF document (base64 encoded)
    mock_pdf = "JVBERi0xLjQKJcOkw7zDtsO1CjEgMCBvYmoKPDwKL1R5cGUgL0NhdGFsb2cKL1BhZ2VzIDIgMCBSCj4+CmVuZG9iago"
    
    response = await agent._run_agent(
        "Analyze this document and answer: What is the main topic? What are the key points?",
        {
            "files": [{
                "name": "report.pdf",
                "type": "document",
                "content": mock_pdf,
                "encoding": "base64",
                "mimeType": "application/pdf"
            }]
        },
        "example_session_5"
    )
    
    print(f"Status: {response['status']}")
    print(f"Response: {response['message'][:500]}...")


async def example_multi_modal_conversation():
    """Example: Multi-modal conversation with vision agent."""
    print("\n=== Multi-modal Conversation Example ===")
    
    agent_wrapper = AgentFactory.create("vision")
    agent = agent_wrapper.agent
    
    # First, analyze an image
    response1 = await agent._run_agent(
        "Describe this image in detail",
        {
            "files": [{
                "name": "photo.jpg",
                "type": "image",
                "content": test_image_base64,
                "encoding": "base64",
                "mimeType": "image/jpeg"
            }]
        },
        "multi_modal_session"
    )
    
    print("First analysis:")
    print(f"Response: {response1['message'][:300]}...")
    
    # Follow up with a question
    response2 = await agent._run_agent(
        "Based on that image, what recommendations would you make?",
        {},
        "multi_modal_session"
    )
    
    print("\nFollow-up question:")
    print(f"Response: {response2['message'][:300]}...")


async def example_a2a_vision_protocol():
    """Example: Using vision agent via A2A protocol."""
    print("\n=== A2A Vision Protocol Example ===")
    
    # This would require the vision agent to be running on a port
    # For demonstration, we'll show the A2A message structure
    
    from common.a2a_protocol_server import A2AMessageRequest, A2AMessage, MessagePart
    
    # Create A2A request with image
    a2a_request = A2AMessageRequest(
        method="message/send",
        params={
            "message": {
                "parts": [
                    MessagePart(
                        contentType="text",
                        content="Analyze this product image for marketing purposes"
                    ),
                    MessagePart(
                        contentType="image",
                        content=test_image_base64,
                        encoding="base64",
                        mimeType="image/png",
                        name="product.png",
                        size=len(test_image_base64)
                    )
                ]
            }
        }
    )
    
    print("A2A Request structure created:")
    print(f"Method: {a2a_request.method}")
    print(f"Message parts: {len(a2a_request.params['message']['parts'])}")
    print(f"Content types: {[part.contentType for part in a2a_request.params['message']['parts']]}")
    
    # In a real scenario, this would be sent to the running agent:
    # client = A2AClient("http://localhost:8006")  # Vision agent port
    # response = await client.send_a2a_message(a2a_request)


async def example_vision_capabilities():
    """Example: Demonstrate all vision capabilities."""
    print("\n=== Vision Capabilities Demo ===")
    
    agent_wrapper = AgentFactory.create("vision")
    agent = agent_wrapper.agent
    
    print(f"Vision Agent: {agent.name}")
    print(f"Description: {agent.description}")
    print(f"Capabilities: {', '.join(agent.get_capabilities())}")
    
    # Test with no visual content
    response = await agent._run_agent(
        "What can you help me with?",
        {},
        "capabilities_session"
    )
    
    print(f"\nCapabilities response:")
    print(f"{response['message']}")


# Test image data (1x1 pixel PNG)
test_image_base64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="


async def main():
    """Run all vision agent examples."""
    await example_vision_capabilities()
    await example_image_analysis()
    await example_url_image_analysis()
    await example_chart_analysis()
    await example_ocr_text_extraction()
    await example_document_analysis()
    await example_multi_modal_conversation()
    await example_a2a_vision_protocol()


if __name__ == "__main__":
    asyncio.run(main())
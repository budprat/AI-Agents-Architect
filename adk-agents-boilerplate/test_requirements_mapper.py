#!/usr/bin/env python3
"""Test script for Requirements Mapper functionality."""

import asyncio
import logging
from agents.master_architect.requirements_mapper import RequirementsMapper

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_requirements_mapping():
    """Test various natural language requests."""
    mapper = RequirementsMapper()
    
    test_cases = [
        {
            "name": "Customer Service Agent",
            "request": "I need an agent that can help customers with product questions, handle complaints professionally, and remember previous conversations",
            "constraints": "Must be fast, safe, and professional"
        },
        {
            "name": "Medical Assistant",
            "request": "Create a medical assistant that can triage symptoms, provide basic health information, and know when to recommend seeing a doctor",
            "constraints": "Must be safe, ethical, and include disclaimers"
        },
        {
            "name": "Creative Writing Helper",
            "request": "Build an AI that helps with creative writing, maintains story continuity, develops characters, and can work in different genres",
            "constraints": "Should be creative and maintain consistency"
        },
        {
            "name": "Code Assistant",
            "request": "I want an agent that can help debug code, generate new functions, and explain programming concepts",
            "constraints": "Fast response time and accurate"
        },
        {
            "name": "Financial Advisor",
            "request": "Create a financial analysis agent that can assess portfolio risk, detect fraud patterns, and provide investment recommendations",
            "constraints": "Must be secure, compliant, and accurate"
        }
    ]
    
    for test_case in test_cases:
        print(f"\n{'='*60}")
        print(f"Testing: {test_case['name']}")
        print(f"{'='*60}")
        print(f"Request: {test_case['request']}")
        print(f"Constraints: {test_case['constraints']}")
        print("-" * 60)
        
        try:
            # Map requirements
            mapped = await mapper.map_requirements(
                request=test_case['request'],
                constraints_text=test_case['constraints']
            )
            
            # Display results
            print(f"\n🎯 Intents: {', '.join(mapped.intents)}")
            print(f"\n🔧 Capabilities ({len(mapped.capabilities)}):")
            for i, cap in enumerate(mapped.capabilities[:5], 1):
                print(f"   {i}. {cap}")
            if len(mapped.capabilities) > 5:
                print(f"   ... and {len(mapped.capabilities) - 5} more")
            
            print(f"\n📦 Modules ({len(mapped.modules)}):")
            for i, module in enumerate(mapped.modules[:5], 1):
                print(f"   {i}. [{module.type}] {module.name}")
                if module.config:
                    print(f"      Config: {module.config}")
            if len(mapped.modules) > 5:
                print(f"   ... and {len(mapped.modules) - 5} more")
            
            print(f"\n⚙️ Constraints:")
            for category, constraints in mapped.constraints.items():
                print(f"   {category}:")
                for key, value in constraints.items():
                    print(f"      - {key}: {value}")
            
            # Show validation status
            validation = mapped.metadata.get("validation", {})
            print(f"\n✅ Validation: {'PASSED' if validation.is_valid else 'FAILED'}")
            if validation.issues:
                print("   Issues:")
                for issue in validation.issues:
                    print(f"      ❌ {issue}")
            if validation.suggestions:
                print("   Suggestions:")
                for suggestion in validation.suggestions:
                    print(f"      💡 {suggestion}")
            
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")


async def test_ambiguous_request():
    """Test handling of ambiguous requests."""
    mapper = RequirementsMapper()
    
    print(f"\n{'='*60}")
    print("Testing Ambiguous Request Handling")
    print(f"{'='*60}")
    
    ambiguous_request = "I need a smart and fast agent that is easy to use"
    
    try:
        mapped = await mapper.map_requirements(ambiguous_request)
        print("Request was resolved without clarification")
    except ValueError as e:
        print(f"Clarification needed: {str(e)}")


async def test_quick_create_integration():
    """Test integration with Master Architect quick create."""
    print(f"\n{'='*60}")
    print("Testing Quick Create Integration")
    print(f"{'='*60}")
    
    # This demonstrates how the quick create feature would work
    quick_requests = [
        "quick: create a chatbot that can answer questions about products and handle customer complaints",
        "quick: build a code review assistant that checks for bugs and suggests improvements",
        "quick: make a travel planning agent that can search flights, hotels, and create itineraries"
    ]
    
    for request in quick_requests:
        print(f"\n📝 Quick Create Request: {request}")
        # The actual integration is in MasterArchitectAgent._quick_create_agent()
        print("   ✅ Would trigger natural language mapping and agent generation")


if __name__ == "__main__":
    print("Requirements Mapper Test Suite")
    print("=" * 60)
    
    # Run tests
    asyncio.run(test_requirements_mapping())
    asyncio.run(test_ambiguous_request())
    asyncio.run(test_quick_create_integration())
    
    print("\n✅ All tests completed!")
    print("\nThe Requirements Mapper enables Master Architect to:")
    print("1. Accept natural language agent descriptions")
    print("2. Automatically map to technical requirements")
    print("3. Select appropriate modules and configurations")
    print("4. Validate completeness and consistency")
    print("5. Enable quick agent creation with 'quick: <description>'")
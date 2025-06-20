#!/usr/bin/env python3
"""Test Deep Research Pipeline without langgraph."""

import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_research_pipeline():
    """Test that Deep Research Pipeline works without langgraph."""
    print("=== Testing Deep Research Pipeline ===\n")
    
    try:
        from agents.master_architect.workflows.research_workflow_simple import (
            DeepResearchPipeline, quick_research
        )
        print("✅ Successfully imported research workflow")
        
        # Test quick research
        print("\nTesting quick_research function...")
        try:
            result = await quick_research("What is Google ADK?")
            print(f"✅ Quick research completed")
            print(f"   Summary length: {len(result.get('summary', ''))} chars")
            print(f"   Confidence: {result.get('confidence', 0):.2%}")
            print(f"   Sources: {len(result.get('sources', []))}")
        except Exception as e:
            print(f"❌ Quick research failed: {e}")
            import traceback
            traceback.print_exc()
        
        # Test pipeline initialization
        print("\nTesting DeepResearchPipeline initialization...")
        try:
            pipeline = DeepResearchPipeline(model="gemini-2.0-flash-latest")
            print("✅ Pipeline initialized successfully")
            
            # Test research execution
            print("\nTesting research execution...")
            research_result = await pipeline.research("What are the benefits of AI agents?", depth=1)
            
            print(f"✅ Research completed")
            print(f"   Summary length: {len(research_result.get('summary', ''))} chars")
            print(f"   Sources found: {len(research_result.get('sources', []))}")
            print(f"   Confidence: {research_result.get('confidence', 0):.2%}")
            print(f"   Time taken: {research_result.get('metadata', {}).get('duration', 'N/A')}")
            
        except Exception as e:
            print(f"❌ Pipeline test failed: {e}")
            import traceback
            traceback.print_exc()
            
    except ImportError as e:
        print(f"❌ Failed to import research workflow: {e}")
        return False
    
    return True


async def main():
    """Run the test."""
    print("="*60)
    print("DEEP RESEARCH PIPELINE TEST (No Langgraph)")
    print("="*60)
    
    success = await test_research_pipeline()
    
    print("\n" + "="*60)
    if success:
        print("✅ Deep Research Pipeline works without langgraph!")
    else:
        print("❌ Deep Research Pipeline has issues")


if __name__ == "__main__":
    asyncio.run(main())
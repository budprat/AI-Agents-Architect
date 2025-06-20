#!/usr/bin/env python3
"""Test the enhanced Deep Research Pipeline inspired by Google's approach."""

import asyncio
import logging
import json
from agents.master_architect.workflows.research_workflow import (
    DeepResearchPipeline, conduct_research, quick_research
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_basic_research():
    """Test basic research functionality."""
    print("\n=== Testing Basic Research ===")
    
    # Test quick research
    result = await quick_research("What are the latest advances in AI agents?")
    
    print(f"\nQuick Research Summary:")
    print(f"- Summary: {result['summary'][:200]}...")
    print(f"- Top Sources: {len(result['top_sources'])}")
    print(f"- Confidence: {result['confidence']:.2%}")
    
    for i, source in enumerate(result['top_sources'][:3], 1):
        print(f"\n  Source {i}: {source['title']}")
        print(f"  URL: {source['url']}")


async def test_deep_research():
    """Test deep research with iterative refinement."""
    print("\n\n=== Testing Deep Research ===")
    
    pipeline = DeepResearchPipeline(model="gemini-2.0-flash-latest")
    
    # Research topic
    topic = "How do Google's Deep Research agents work with Gemini and LangGraph?"
    
    print(f"\nResearching: {topic}")
    print("This will perform iterative research with reflection...")
    
    # Conduct deep research
    result = await pipeline.research(
        query=topic,
        depth=3,  # Up to 3 research loops
        enable_code_execution=False
    )
    
    # Display results
    print(f"\n{'='*60}")
    print("RESEARCH RESULTS")
    print(f"{'='*60}")
    
    print(f"\nSummary:")
    print(result.summary[:500] + "..." if len(result.summary) > 500 else result.summary)
    
    print(f"\n\nStatistics:")
    for key, value in result.statistics.items():
        print(f"  - {key}: {value}")
    
    print(f"\nConfidence Score: {result.confidence_score:.2%}")
    print(f"Research Depth: {result.research_depth}")
    print(f"Execution Time: {result.execution_time:.2f}s")
    
    print(f"\n\nTop Citations:")
    for i, citation in enumerate(result.citations[:5], 1):
        print(f"\n  {i}. {citation.title}")
        print(f"     URL: {citation.url}")
        print(f"     Relevance: {citation.relevance_score:.2f}")
    
    if result.code_examples:
        print(f"\n\nCode Examples Found: {len(result.code_examples)}")
        for i, example in enumerate(result.code_examples[:2], 1):
            print(f"\n  Example {i} ({example.language}):")
            print(f"  Description: {example.description}")
            print(f"  Code preview: {example.code[:100]}...")
    
    if result.assets:
        print(f"\n\nGenerated Assets: {len(result.assets)}")
        for asset in result.assets:
            print(f"  - {asset.title} ({asset.asset_type})")
            if asset.file_path:
                print(f"    File: {asset.file_path}")
    
    # Export results
    print("\n\nExporting results...")
    
    # Export as JSON
    json_export = await pipeline.export_research(result, format="json")
    with open("research_results.json", "w") as f:
        json.dump(json_export, f, indent=2)
    print("✓ Exported to research_results.json")
    
    # Export as Markdown
    md_export = await pipeline.export_research(result, format="markdown")
    with open("research_results.md", "w") as f:
        f.write(md_export["content"])
    print("✓ Exported to research_results.md")
    
    # Export as HTML
    html_export = await pipeline.export_research(result, format="html")
    with open("research_results.html", "w") as f:
        f.write(html_export["content"])
    print("✓ Exported to research_results.html")


async def test_research_loop_visualization():
    """Test and visualize the research loop process."""
    print("\n\n=== Testing Research Loop Visualization ===")
    
    pipeline = DeepResearchPipeline()
    
    # Simple topic to show the loop
    topic = "What is LangGraph?"
    
    print(f"\nResearching: {topic}")
    print("Watch the iterative research process...\n")
    
    # Override some methods to add logging
    original_generate = pipeline._generate_search_queries
    original_reflect = pipeline._reflect_on_research
    
    async def logged_generate(state):
        print(f"📝 Generating search queries for loop {state['research_loop_count'] + 1}...")
        queries = await original_generate(state)
        print(f"   Generated {len(queries)} queries:")
        for q in queries:
            print(f"   - {q}")
        return queries
    
    async def logged_reflect(state):
        print(f"\n🤔 Reflecting on {len(state['web_research_results'])} research results...")
        result = await original_reflect(state)
        print(f"   Is sufficient: {result['is_sufficient']}")
        if result.get('knowledge_gap'):
            print(f"   Knowledge gap: {result['knowledge_gap']}")
        if result.get('follow_up_queries'):
            print(f"   Follow-up queries: {len(result['follow_up_queries'])}")
        return result
    
    pipeline._generate_search_queries = logged_generate
    pipeline._reflect_on_research = logged_reflect
    
    # Run research
    result = await pipeline.research(topic, depth=2)
    
    print(f"\n✅ Research completed in {result.research_depth} loops")
    print(f"   Total queries: {result.statistics.get('search_queries', 0)}")
    print(f"   Sources found: {result.statistics.get('total_sources', 0)}")


async def main():
    """Run all tests."""
    print("=" * 80)
    print("DEEP RESEARCH PIPELINE TEST")
    print("Inspired by Google's Gemini Deep Research Implementation")
    print("=" * 80)
    
    try:
        # Run tests
        await test_basic_research()
        await test_deep_research()
        await test_research_loop_visualization()
        
        print("\n\n✅ All tests completed successfully!")
        
    except Exception as e:
        print(f"\n\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
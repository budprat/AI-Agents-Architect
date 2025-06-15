"""Demonstrate advanced patterns without full infrastructure."""

from agents.master_architect.patterns.advanced_patterns import AdvancedPatternLibrary


def demo_advanced_patterns():
    """Demonstrate the advanced pattern library."""
    print("=" * 60)
    print("MASTER ARCHITECT - ADVANCED PATTERNS DEMONSTRATION")
    print("=" * 60)
    
    library = AdvancedPatternLibrary()
    
    # 1. Show all available patterns by category
    print("\n📚 PATTERN LIBRARY OVERVIEW\n")
    categories = library.list_categories()
    
    total_patterns = 0
    for category in sorted(categories):
        patterns = library.get_patterns_by_category(category)
        total_patterns += len(patterns)
        print(f"\n{category.upper()} PATTERNS ({len(patterns)}):")
        print("-" * 40)
        
        for pattern in patterns:
            print(f"\n📌 {pattern.display_name}")
            print(f"   Type: {pattern.base_type.value}")
            print(f"   Description: {pattern.description}")
            if pattern.example_uses:
                print(f"   Examples: {', '.join(pattern.example_uses[:2])}")
    
    print(f"\n\nTotal Patterns Available: {total_patterns}")
    
    # 2. Demonstrate AI-powered pattern suggestion
    print("\n\n🤖 AI-POWERED PATTERN SUGGESTIONS")
    print("-" * 60)
    
    test_scenarios = [
        {
            "requirement": "I need an agent that monitors our systems, detects anomalies, and automatically creates tickets",
            "expected": ["Event-Driven Responder", "Meta-Agent Orchestrator"]
        },
        {
            "requirement": "Build a system where multiple AI agents vote on investment decisions",
            "expected": ["Consensus Decision Maker"]
        },
        {
            "requirement": "Create an agent that learns from every customer interaction and improves over time",
            "expected": ["Adaptive Learning Agent"]
        },
        {
            "requirement": "I want to analyze images, videos, and documents together for content moderation",
            "expected": ["Multi-Modal Analyzer"]
        }
    ]
    
    for scenario in test_scenarios:
        print(f"\n📝 Requirement: \"{scenario['requirement']}\"")
        suggestions = library.suggest_pattern(scenario['requirement'], {})
        
        print("\n   Suggested Patterns:")
        for i, pattern in enumerate(suggestions[:3], 1):
            print(f"   {i}. {pattern.display_name}")
            print(f"      - {pattern.description}")
            if pattern.recommended_modules:
                print(f"      - Key modules: {', '.join(pattern.recommended_modules[:3])}")
    
    # 3. Demonstrate pattern combination
    print("\n\n🔄 PATTERN COMBINATION DEMONSTRATION")
    print("-" * 60)
    
    # Combine Research Assistant with Adaptive Learning
    research = library.get_pattern("research_assistant")
    learning = library.get_pattern("adaptive_learning_agent")
    
    if research and learning:
        hybrid = library.combine_patterns(research, learning)
        
        print(f"\nCombining: {research.display_name} + {learning.display_name}")
        print(f"\nResult: {hybrid.display_name}")
        print(f"Description: {hybrid.description}")
        print(f"\nCombined Capabilities:")
        print(f"- Workflow stages: {len(hybrid.workflow_stages)}")
        print(f"- Recommended modules: {len(hybrid.recommended_modules)}")
        print(f"- Required tools: {len(hybrid.required_tools)}")
        
        print("\nUnique modules from combination:")
        unique_modules = set(hybrid.recommended_modules)
        for module in list(unique_modules)[:6]:
            print(f"  • {module.replace('_', ' ').title()}")
    
    # 4. Show meta-patterns specifically
    print("\n\n🔮 META-AGENT PATTERNS")
    print("-" * 60)
    
    meta_patterns = library.get_meta_patterns()
    for pattern in meta_patterns:
        print(f"\n{pattern.display_name}")
        print(f"Purpose: {pattern.description}")
        print("\nKey Capabilities:")
        for stage in pattern.workflow_stages:
            print(f"  → {stage.replace('_', ' ').title()}")
        print(f"\nExample Use Cases:")
        for use_case in pattern.example_uses:
            print(f"  • {use_case}")
    
    # 5. Pattern statistics
    print("\n\n📊 PATTERN STATISTICS")
    print("-" * 60)
    
    from collections import Counter
    
    # Count by agent type
    type_counter = Counter(p.base_type.value for p in library.patterns.values())
    print("\nPatterns by Agent Type:")
    for agent_type, count in type_counter.most_common():
        print(f"  {agent_type}: {count}")
    
    # Patterns requiring sub-agents
    sub_agent_patterns = [p for p in library.patterns.values() if p.requires_sub_agents]
    print(f"\nPatterns requiring sub-agents: {len(sub_agent_patterns)}")
    
    # Most common modules
    all_modules = []
    for pattern in library.patterns.values():
        all_modules.extend(pattern.recommended_modules)
    
    module_counter = Counter(all_modules)
    print("\nMost Common Modules:")
    for module, count in module_counter.most_common(5):
        print(f"  {module.replace('_', ' ').title()}: {count} patterns")
    
    print("\n" + "=" * 60)
    print("✅ DEMONSTRATION COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    demo_advanced_patterns()
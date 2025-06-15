"""Test advanced patterns and workflows for Master Architect."""

import asyncio
from agents.master_architect.patterns.advanced_patterns import AdvancedPatternLibrary
from agents.master_architect.workflows.advanced_design_workflow import (
    AdvancedDesignWorkflow, AdvancedDesignApproach
)
from agents.master_architect.modules.specialized.meta_modules import (
    AgentLifecycleModule, DynamicRoutingModule, ConsensusModule, AgentFactoryModule
)


async def test_advanced_patterns():
    """Test the advanced pattern library."""
    print("🧪 Testing Advanced Pattern Library\n")
    
    library = AdvancedPatternLibrary()
    
    # Test pattern categories
    print("📚 Available Pattern Categories:")
    categories = library.list_categories()
    for category in categories:
        patterns = library.get_patterns_by_category(category)
        print(f"\n{category.upper()} ({len(patterns)} patterns):")
        for pattern in patterns:
            print(f"  - {pattern.display_name}")
    
    # Test AI-powered pattern suggestion
    print("\n\n🤖 Testing AI Pattern Suggestion:")
    test_requirements = [
        "I need an agent that monitors our systems and creates tickets",
        "Build something that can learn from customer interactions",
        "Create multiple agents that vote on investment decisions",
        "I want to analyze images, videos, and documents together"
    ]
    
    for req in test_requirements:
        print(f"\nRequirement: '{req}'")
        suggestions = library.suggest_pattern(req, {})
        print("Suggested patterns:")
        for pattern in suggestions:
            print(f"  ✓ {pattern.display_name}")
    
    # Test pattern combination
    print("\n\n🔄 Testing Pattern Combination:")
    research_pattern = library.get_pattern("research_assistant")
    learning_pattern = library.get_pattern("adaptive_learning_agent")
    
    if research_pattern and learning_pattern:
        hybrid = library.combine_patterns(research_pattern, learning_pattern)
        print(f"Created hybrid: {hybrid.display_name}")
        print(f"Combined modules: {len(hybrid.recommended_modules)}")
        print(f"Workflow stages: {', '.join(hybrid.workflow_stages[:5])}...")


async def test_meta_modules():
    """Test meta-agent modules."""
    print("\n\n🔮 Testing Meta-Agent Modules\n")
    
    # Test Agent Lifecycle Module
    print("📊 Agent Lifecycle Manager:")
    lifecycle = AgentLifecycleModule()
    
    # Deploy test agents
    agent_specs = [
        {"name": "search_agent", "type": "LlmAgent", "purpose": "Web search"},
        {"name": "analyst_agent", "type": "DataAgent", "purpose": "Data analysis"}
    ]
    
    deployed_ids = []
    for spec in agent_specs:
        agent_id = await lifecycle.deploy_agent(spec)
        deployed_ids.append(agent_id)
        print(f"  ✓ Deployed: {agent_id}")
    
    # Test scaling
    print("\n📈 Testing Agent Scaling:")
    replicas = await lifecycle.scale_agent(deployed_ids[0], scale_factor=3)
    print(f"  ✓ Created {len(replicas)} replicas")
    
    # Test Dynamic Routing
    print("\n🚦 Dynamic Routing Module:")
    router = DynamicRoutingModule()
    
    # Register agents with capabilities
    await router.register_agent("agent_1", ["search", "research"])
    await router.register_agent("agent_2", ["analyze", "data"])
    await router.register_agent("agent_3", ["support", "help"])
    
    # Test routing
    test_requests = [
        {"text": "search for information about AI"},
        {"text": "analyze this dataset"},
        {"text": "I need help with my account"}
    ]
    
    for request in test_requests:
        routed_to = await router.route_request(request)
        print(f"  Request: '{request['text'][:30]}...' → {routed_to}")
    
    # Test Consensus Module
    print("\n🗳️ Consensus Module:")
    consensus = ConsensusModule()
    
    # Simulate voting
    votes = {
        "agent_1": {"decision": "option_a", "confidence": 0.9},
        "agent_2": {"decision": "option_a", "confidence": 0.8},
        "agent_3": {"decision": "option_b", "confidence": 0.7}
    }
    
    result = await consensus.reach_consensus(votes)
    print(f"  Consensus: {result['consensus']} (confidence: {result['confidence']:.2f})")
    
    # Test Agent Factory
    print("\n🏭 Agent Factory Module:")
    factory = AgentFactoryModule()
    
    requirements = "I need an agent that can search the web and analyze data"
    spec = await factory.analyze_requirements(requirements)
    print(f"  Analyzed requirements → {spec['type']} with {len(spec['capabilities'])} capabilities")
    
    agent_config = await factory.create_agent("auto_agent_1", spec)
    print(f"  ✓ Created agent: {agent_config['name']}")


async def test_advanced_workflow():
    """Test advanced design workflow."""
    print("\n\n🎨 Testing Advanced Design Workflow\n")
    
    workflow = AdvancedDesignWorkflow()
    
    # Test AI-assisted design
    print("🤖 AI-Assisted Design:")
    session_data = {}
    
    response = await workflow._start_ai_assisted_design(session_data)
    print(response.message[:200] + "...")
    
    # Simulate user providing requirements
    requirements = "I need a system that monitors multiple data sources, detects anomalies, and alerts the team"
    response = await workflow.process_ai_requirements(requirements, session_data)
    print(f"\nSuggested {response.metadata.get('patterns_suggested', 0)} patterns")
    
    # Test team design
    print("\n\n👥 Team Design:")
    session_data = {}
    response = await workflow._start_team_design(session_data)
    print(response.message[:200] + "...")
    
    # Simulate team requirements
    team_req = "Customer service team with triage, technical support, billing, and escalation agents"
    team_spec = workflow._parse_team_requirements(team_req)
    print(f"\nParsed team with {len(team_spec['agents'])} agents:")
    for agent in team_spec['agents']:
        print(f"  - {agent['name']} ({agent['pattern']})")
    
    # Visualize team
    viz = await workflow.visualize_team_structure(team_spec)
    print("\nTeam Structure:")
    print(viz)


async def demonstrate_meta_agent():
    """Demonstrate a complete meta-agent scenario."""
    print("\n\n🌟 Meta-Agent Demonstration\n")
    
    print("Scenario: E-commerce platform needs adaptive customer service\n")
    
    # 1. Meta-agent analyzes traffic
    print("1️⃣ Meta-agent detects increased traffic...")
    lifecycle = AgentLifecycleModule()
    
    # 2. Deploy initial agents
    print("\n2️⃣ Deploying initial agent team:")
    initial_agents = [
        {"name": "greeter", "type": "LlmAgent", "purpose": "Initial greeting"},
        {"name": "order_support", "type": "LlmAgent", "purpose": "Order inquiries"},
        {"name": "tech_support", "type": "LlmAgent", "purpose": "Technical issues"}
    ]
    
    for spec in initial_agents:
        agent_id = await lifecycle.deploy_agent(spec)
        print(f"   ✓ {spec['name']} deployed")
    
    # 3. Monitor and scale
    print("\n3️⃣ Traffic spike detected! Scaling order_support...")
    replicas = await lifecycle.scale_agent("agent_2_order_support", scale_factor=3)
    print(f"   ✓ Scaled to {len(replicas) + 1} instances")
    
    # 4. Create new specialist
    print("\n4️⃣ Detecting new pattern: shipping delays...")
    factory = AgentFactoryModule()
    shipping_spec = await factory.analyze_requirements(
        "Handle shipping delay inquiries with tracking and ETA updates"
    )
    shipping_agent = await factory.create_agent("shipping_specialist", shipping_spec)
    print(f"   ✓ Created new specialist: {shipping_agent['name']}")
    
    # 5. Update routing
    print("\n5️⃣ Updating routing table...")
    router = DynamicRoutingModule()
    await router.register_agent("shipping_specialist", ["shipping", "tracking", "delays"])
    print("   ✓ Routing updated")
    
    print("\n✅ Meta-agent successfully adapted to changing needs!")


async def main():
    """Run all tests."""
    print("=" * 60)
    print("MASTER ARCHITECT - ADVANCED PATTERNS TEST SUITE")
    print("=" * 60)
    
    await test_advanced_patterns()
    await test_meta_modules()
    await test_advanced_workflow()
    await demonstrate_meta_agent()
    
    print("\n\n" + "=" * 60)
    print("✅ All tests completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
#!/usr/bin/env python3
"""Test the enhanced Master Architect v2.0 components."""

import asyncio
import sys
sys.path.insert(0, '.')

from agents.master_architect.orchestrators.interactive_planner import InteractivePlanner
from agents.master_architect.builders.instruction_builder import InstructionBuilder
from agents.master_architect.models import AgentDesignSpec


async def test_interactive_planning():
    """Test the interactive planning orchestrator."""
    print("🚀 Testing Enhanced Master Architect v2.0")
    print("=" * 60)
    
    # Create planner
    planner = InteractivePlanner()
    
    # Test 1: Simple agent request
    print("\n📋 Test 1: Simple Agent Request")
    response = await planner.start_session(
        goal="I need a basic customer service agent",
        session_id="test_simple"
    )
    print(f"Complexity detected: {response.get('complexity')}")
    print(f"Features detected: {response.get('features')}")
    
    # Test 2: Complex agent request (like AI Jugaad Nomad)
    print("\n📋 Test 2: Complex Agent Request")
    response = await planner.start_session(
        goal="I need a Solopreneur AI chat agent with Jugaad philosophy, multiple operational modes, conversation starters, and cultural integration",
        session_id="test_complex"
    )
    print(f"Complexity detected: {response.get('complexity')}")
    print(f"Features detected: {response.get('features')}")
    print(f"Parallel tasks: {response.get('message', '').count('sub-agents working simultaneously')}")
    
    # Test 3: Proactive suggestions
    print("\n📋 Test 3: Getting Proactive Suggestions")
    suggestions_response = await planner.handle_user_input(
        input="The agent should help solopreneurs with content creation and monetization",
        session_id="test_complex"
    )
    if suggestions_response.get("suggestions"):
        print("Proactive suggestions:")
        for i, suggestion in enumerate(suggestions_response["suggestions"], 1):
            print(f"  {i}. {suggestion}")
    
    # Test 4: Status check
    print("\n📋 Test 4: Progress Status")
    status = await planner.handle_user_input("status", "test_complex")
    print(status.get("message", "").split("\n")[0])  # First line of status
    
    print("\n✅ Interactive planning tests completed!")


async def test_instruction_builder():
    """Test the instruction builder."""
    print("\n" + "=" * 60)
    print("📝 Testing Instruction Builder")
    print("=" * 60)
    
    builder = InstructionBuilder()
    
    # Create a sample spec
    spec = AgentDesignSpec(
        name="ai_jugaad_nomad",
        display_name="AI Jugaad Nomad",
        description="AI Solopreneur Content & Product Growth Operator",
        domain="AI tools and solopreneur growth",
        purpose="help solopreneurs with content creation, product development, and monetization",
        target_users=["AI Solopreneurs", "Indie freelancers", "Content creators"],
        core_tasks=[
            "Generate viral hook ideas",
            "Create short-form video scripts",
            "Write Twitter threads",
            "Design digital products",
            "Build monetization strategies"
        ],
        emotional_tone="professional"  # tactical will be in personality traits
    )
    
    # Build instruction with context
    context = {
        "philosophy": "Jugaad",
        "philosophy_description": "resourcefulness, minimalism, and doing more with less",
        "cultural_elements": ["Eastern resourcefulness", "Western productization"],
        "personality_traits": {
            "tactical": "step-by-step, framework-driven approach",
            "resourceful": "lean, efficient, low-cost solutions",
            "calm": "no hype or guru talk"
        },
        "special_modes": {
            "Viral Growth Mode": {"description": "Generate maximum-viral hooks and formats"},
            "Lean Launch Mode": {"description": "Create fast-launch digital product outlines"},
            "Systemize Mode": {"description": "Break down complex AI topics into step-by-step systems"}
        },
        "conversation_starters": {
            "SYSTEM TUNING": [
                "Audit my current business system and suggest 3 areas where my AI Jugaad Nomad machine could be optimized",
                "Review my current content pillar distribution"
            ],
            "PRODUCT ENGINEERING": [
                "Based on my current audience size, propose 3 scalable digital products",
                "Design a $197 mini-course framework"
            ]
        }
    }
    
    # Generate instruction
    instruction = builder.build_narrative_instruction(spec, context, style="detailed")
    
    # Show first 500 characters
    print("\nGenerated Instruction Preview:")
    print("-" * 40)
    print(instruction[:500] + "...")
    print("-" * 40)
    
    # Check for key elements
    print("\n✅ Instruction contains:")
    elements = [
        ("Identity statement", "AI Jugaad Nomad" in instruction),
        ("Philosophy integration", "Jugaad" in instruction),
        ("Special modes", "Special Modes" in instruction),
        ("Conversation starters", "conversation starters" in instruction),
        ("Target audience", "AI Solopreneurs" in instruction)
    ]
    
    for element, present in elements:
        status = "✓" if present else "✗"
        print(f"  {status} {element}")
    
    print("\n✅ Instruction builder tests completed!")


async def test_mode_controller():
    """Test the mode controller."""
    print("\n" + "=" * 60)
    print("🎛️ Testing Mode Controller")
    print("=" * 60)
    
    from agents.master_architect.modules.specialized.mode_controller_module import ModeControllerModule
    
    controller = ModeControllerModule()
    
    # Define custom modes
    modes = {
        "viral_growth": {
            "description": "Maximum viral content generation",
            "keywords": ["viral", "hook", "trending"],
            "output_style": {"format": "punchy", "length": "short"},
            "behaviors": {"creativity": "high", "risk_taking": "moderate"}
        },
        "deep_analysis": {
            "description": "In-depth analysis mode",
            "keywords": ["analyze", "deep dive", "examine"],
            "output_style": {"format": "structured", "detail": "comprehensive"},
            "behaviors": {"reasoning": "explicit", "evidence": "required"}
        }
    }
    
    for mode_name, config in modes.items():
        controller.define_mode(mode_name, config)
        print(f"✓ Defined mode: {mode_name}")
    
    # Test mode detection
    test_inputs = [
        "Generate viral hooks for my content",
        "Deep dive analysis of my audience metrics",
        "Just a normal question"
    ]
    
    print("\nMode Detection Tests:")
    for test_input in test_inputs:
        detected = controller.detect_mode(test_input)
        print(f"  Input: '{test_input[:40]}...' → Mode: {detected}")
    
    # Test mode switching
    result = controller.switch_mode("viral_growth", "test")
    print(f"\n✓ Mode switch successful: {result['success']}")
    print(f"  Current mode: {controller.current_mode}")
    
    print("\n✅ Mode controller tests completed!")


async def main():
    """Run all tests."""
    await test_interactive_planning()
    await test_instruction_builder()
    await test_mode_controller()
    
    print("\n" + "=" * 60)
    print("🎉 All Enhanced Master Architect v2.0 Tests Completed!")
    print("=" * 60)
    print("\nThe enhanced system now supports:")
    print("• Complex agent requirements detection")
    print("• Parallel sub-agent processing")
    print("• Rich narrative instructions")
    print("• Multi-mode operations")
    print("• Proactive suggestions")
    print("• Chat-based preview testing")


if __name__ == "__main__":
    asyncio.run(main())
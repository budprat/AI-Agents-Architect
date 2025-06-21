#!/usr/bin/env python3
"""
Quick test script for Master Architect V2.0 Production Demo
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

print("🧪 Testing Master Architect V2.0 Production Demo Components...")
print("=" * 60)

# Test imports
try:
    print("\n1. Testing V2.0 Component Imports...")
    
    from conversation_tone_manager import ConversationToneManager, ConversationTone
    print("   ✅ ConversationToneManager imported")
    
    from agent_recommendation_sync_wrapper import AgentRecommendationSync as AgentRecommendationSimulation
    print("   ✅ AgentRecommendationSimulation imported")
    
    from sacred_continuity_enforcement import SacredContinuityEnforcement
    print("   ✅ SacredContinuityEnforcement imported")
    
    from safety_assessment_sync_wrapper import SafetyAssessmentSync as EnhancedSafetyEthicalScaffolding
    from enhanced_safety_ethical_scaffolding import SafetyLevel
    print("   ✅ EnhancedSafetyEthicalScaffolding imported")
    
    from visual_conversation_progress_tracker import VisualConversationProgressTracker
    print("   ✅ VisualConversationProgressTracker imported")
    
    from output_format_sync_wrapper import OutputFormatSync as EnhancedOutputFormatEngine
    from enhanced_output_format_engine import OutputFormat
    print("   ✅ EnhancedOutputFormatEngine imported")
    
except ImportError as e:
    print(f"   ❌ Import Error: {e}")
    sys.exit(1)

# Test component initialization
try:
    print("\n2. Testing Component Initialization...")
    
    tone_manager = ConversationToneManager()
    print("   ✅ ConversationToneManager initialized")
    
    rec_engine = AgentRecommendationSimulation()
    print("   ✅ AgentRecommendationSimulation initialized")
    
    continuity = SacredContinuityEnforcement()
    print("   ✅ SacredContinuityEnforcement initialized")
    
    safety = EnhancedSafetyEthicalScaffolding()
    print("   ✅ EnhancedSafetyEthicalScaffolding initialized")
    
    tracker = VisualConversationProgressTracker()
    print("   ✅ VisualConversationProgressTracker initialized")
    
    formatter = EnhancedOutputFormatEngine()
    print("   ✅ EnhancedOutputFormatEngine initialized")
    
except Exception as e:
    print(f"   ❌ Initialization Error: {e}")
    sys.exit(1)

# Test basic functionality
try:
    print("\n3. Testing Basic Functionality...")
    
    # Test tone adaptation
    adapted = tone_manager._fallback_tone_adaptation("Hello there!", ConversationTone.FRIENDLY)
    print(f"   ✅ Tone adaptation: '{adapted[:50]}...'")
    
    # Test agent recommendation
    recs = rec_engine.recommend_agents("I need help with customer service")
    print(f"   ✅ Agent recommendations: Found {len(recs)} agents")
    
    # Test safety assessment
    assessment = safety.assess_request({
        'content': 'Create a customer service agent',
        'domain': 'general',
        'user_context': {}
    })
    print(f"   ✅ Safety assessment: Score = {assessment['ethical_score']:.2f}")
    
    # Test output formatting
    formatted = formatter.format_output(
        content={'title': 'Test', 'description': 'Demo'},
        output_format=OutputFormat.CONVERSATIONAL,
        context={}
    )
    print(f"   ✅ Output formatting: {formatted['format'].value} format")
    
except Exception as e:
    print(f"   ❌ Functionality Error: {e}")
    sys.exit(1)

print("\n✅ All tests passed! Production demo is ready to run.")
print("\nTo launch the demo:")
print("  cd demos")
print("  streamlit run master_architect_v2_production_demo.py")
print("\nOr use the launcher script:")
print("  ./run_v2_production_demo.sh")
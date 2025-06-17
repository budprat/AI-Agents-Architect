#!/usr/bin/env python3
"""Test minimal models import without going through agents package"""

import sys
import os

# Don't import agents package
sys.modules['agents'] = None

print("Testing direct models import...")

try:
    # Import models directly
    from agents.master_architect import models
    print("✓ Models imported successfully!")
    
    # Test creating a model
    from agents.master_architect.models import AgentDesignSpec
    spec = AgentDesignSpec(
        name="test",
        display_name="Test Agent",
        description="Test",
        domain="test",
        purpose="test"
    )
    print(f"✓ Created AgentDesignSpec: {spec.name}")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
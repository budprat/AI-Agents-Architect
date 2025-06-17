#!/usr/bin/env python3
"""Verify minimal imports work"""

print("Testing minimal imports...")

try:
    print("1. Importing logging...")
    import logging
    print("   ✓ Success")
    
    print("2. Importing asyncio...")
    import asyncio
    print("   ✓ Success")
    
    print("3. Importing typing...")
    from typing import Dict, Any, Optional
    print("   ✓ Success")
    
    print("4. Importing uuid...")
    import uuid
    print("   ✓ Success")
    
    print("5. Testing async function...")
    async def test_async():
        return "async works"
    
    result = asyncio.run(test_async())
    print(f"   ✓ Success: {result}")
    
    print("\nAll basic imports work correctly!")
    
except Exception as e:
    print(f"   ✗ Error: {e}")
    import traceback
    traceback.print_exc()
#!/usr/bin/env python3
"""Test Langfuse import"""

print("Testing Langfuse import...")

try:
    from langfuse import Langfuse
    print("Langfuse import successful!")
    
    # Test initialization
    print("Testing Langfuse initialization...")
    client = Langfuse(
        public_key="pk-lf-d0ef9fb1-346e-44f3-af48-c99a1cbab9d2",
        secret_key="sk-lf-908f48da-2a72-4602-bf6a-1d00b0704752"
    )
    print("Langfuse client created successfully!")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

print("Done.")
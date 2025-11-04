#!/usr/bin/env python3
"""Test Langfuse import"""

import os

print("Testing Langfuse import...")

try:
    from langfuse import Langfuse
    print("Langfuse import successful!")

    # Test initialization
    print("Testing Langfuse initialization...")

    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")

    if not public_key or not secret_key:
        print("❌ Error: LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY environment variables must be set")
        print("Please set them in your .env file or export them:")
        print("  export LANGFUSE_PUBLIC_KEY='your_public_key_here'")
        print("  export LANGFUSE_SECRET_KEY='your_secret_key_here'")
        exit(1)

    client = Langfuse(
        public_key=public_key,
        secret_key=secret_key
    )
    print("Langfuse client created successfully!")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

print("Done.")
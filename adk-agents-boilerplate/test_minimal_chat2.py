#!/usr/bin/env python3
"""Minimal test for conversational architect"""

import asyncio
import logging
from typing import Dict, Any

# Set up minimal logging
logging.basicConfig(level=logging.INFO)

print("Starting minimal chat test...")

# Test basic architecture without imports
class MinimalArchitect:
    """Minimal version to test basic functionality"""
    
    def __init__(self):
        self.name = "MinimalArchitect"
        print("MinimalArchitect initialized")
    
    async def process_message(self, message: str) -> Dict[str, Any]:
        """Process a message and return response"""
        return {
            "type": "response",
            "message": f"Received: {message}",
            "status": "ok"
        }

async def main():
    """Run minimal test"""
    architect = MinimalArchitect()
    
    # Test message processing
    response = await architect.process_message("Create a calculator agent")
    print(f"Response: {response}")
    
    print("Test completed successfully!")

if __name__ == "__main__":
    asyncio.run(main())
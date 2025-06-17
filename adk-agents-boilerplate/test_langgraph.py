#!/usr/bin/env python3
"""Test LangGraph import"""

print("Testing LangGraph imports...")

try:
    print("1. Importing StateGraph...")
    from langgraph.graph import StateGraph
    print("   ✓ Success")
    
    print("2. Importing MessagesState...")
    from langgraph.graph import MessagesState
    print("   ✓ Success")
    
    print("3. Importing END...")
    from langgraph.graph import END
    print("   ✓ Success")
    
    print("4. Importing Command...")
    from langgraph.types import Command
    print("   ✓ Success")
    
except Exception as e:
    print(f"   ✗ Error: {e}")
    import traceback
    traceback.print_exc()

print("Done.")
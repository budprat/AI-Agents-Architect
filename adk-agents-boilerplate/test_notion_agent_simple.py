#!/usr/bin/env python3
"""
Simple test for Notion agent structure and configuration
Tests the agent without requiring full ADK setup
"""

import os
import sys
import json
from pathlib import Path

def test_agent_files():
    """Test that all agent files exist and have correct structure"""
    print("=== Testing Notion Agent Files ===")
    
    agent_dir = Path("agents/notion")
    if not agent_dir.exists():
        print("✗ Notion agent directory not found")
        return False
    
    required_files = ["agent.py", "prompt.py", "__init__.py"]
    for file in required_files:
        file_path = agent_dir / file
        if file_path.exists():
            print(f"✓ {file} exists")
        else:
            print(f"✗ {file} missing")
            return False
    
    return True

def test_prompt():
    """Test the prompt file"""
    print("\n=== Testing Prompt ===")
    
    try:
        # Read prompt file
        with open("agents/notion/prompt.py", "r") as f:
            content = f.read()
        
        # Execute to get the variable
        local_vars = {}
        exec(content, {}, local_vars)
        
        notion_prompt = local_vars.get("NOTION_PROMPT", "")
        if notion_prompt:
            print(f"✓ NOTION_PROMPT loaded ({len(notion_prompt)} chars)")
            
            # Check for key elements
            key_elements = [
                "Notion workspaces",
                "capabilities include",
                "Take initiative",
                "proactive",
                "page ID"
            ]
            
            for element in key_elements:
                if element.lower() in notion_prompt.lower():
                    print(f"✓ Contains '{element}'")
                else:
                    print(f"⚠ Missing '{element}'")
            
            return True
        else:
            print("✗ NOTION_PROMPT not found")
            return False
            
    except Exception as e:
        print(f"✗ Error testing prompt: {e}")
        return False

def test_agent_config():
    """Test the agent configuration"""
    print("\n=== Testing Agent Configuration ===")
    
    try:
        # Read agent file
        with open("agents/notion/agent.py", "r") as f:
            content = f.read()
        
        # Check for required components
        required_components = [
            "NOTION_API_KEY",
            "NOTION_MCP_HEADERS",
            "MCPToolset",
            "StdioServerParameters",
            "npx",
            "@notionhq/notion-mcp-server",
            "create_notion_agent",
            "root_agent"
        ]
        
        all_found = True
        for component in required_components:
            if component in content:
                print(f"✓ {component} configured")
            else:
                print(f"✗ {component} missing")
                all_found = False
        
        # Test environment variable handling
        print(f"\n--- Environment Variables ---")
        notion_key = os.getenv("NOTION_API_KEY")
        if notion_key:
            print(f"✓ NOTION_API_KEY is set")
        else:
            print(f"⚠ NOTION_API_KEY not set (will use fallback)")
        
        return all_found
        
    except Exception as e:
        print(f"✗ Error testing agent config: {e}")
        return False

def test_mcp_requirements():
    """Test MCP server requirements"""
    print("\n=== Testing MCP Requirements ===")
    
    try:
        # Check Node.js
        import subprocess
        
        node_result = subprocess.run(["node", "--version"], 
                                   capture_output=True, text=True)
        if node_result.returncode == 0:
            print(f"✓ Node.js: {node_result.stdout.strip()}")
        else:
            print("✗ Node.js not available")
            return False
        
        # Check npm
        npm_result = subprocess.run(["npm", "--version"], 
                                  capture_output=True, text=True)
        if npm_result.returncode == 0:
            print(f"✓ npm: {npm_result.stdout.strip()}")
        else:
            print("✗ npm not available")
            return False
        
        # Check npx
        npx_result = subprocess.run(["npx", "--version"], 
                                  capture_output=True, text=True)
        if npx_result.returncode == 0:
            print(f"✓ npx: {npx_result.stdout.strip()}")
        else:
            print("✗ npx not available")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Error testing MCP requirements: {e}")
        return False

def test_old_agent_backup():
    """Test that old agent was properly backed up"""
    print("\n=== Testing Old Agent Backup ===")
    
    old_dir = Path("agents/old_notion")
    if not old_dir.exists():
        print("✗ Old notion agent backup not found")
        return False
    
    required_files = ["notion_agent.py", "agent_old.py", "__init__.py", "README.md"]
    for file in required_files:
        file_path = old_dir / file
        if file_path.exists():
            print(f"✓ Backup {file} exists")
        else:
            print(f"✗ Backup {file} missing")
            return False
    
    return True

def main():
    """Run all tests"""
    print("Testing Notion Agent Implementation")
    print("=" * 50)
    
    tests = [
        test_agent_files,
        test_prompt,
        test_agent_config,
        test_mcp_requirements,
        test_old_agent_backup
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"✗ Test failed with exception: {e}")
            results.append(False)
    
    print("\n" + "=" * 50)
    print("SUMMARY")
    print("=" * 50)
    
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"✓ All {total} tests passed!")
        print("✓ Notion agent is properly configured")
        return True
    else:
        print(f"⚠ {passed}/{total} tests passed")
        print("⚠ Some issues found - see details above")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
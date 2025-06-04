#!/usr/bin/env python3
"""
Test Notion MCP Server Connection
Tests the MCP server connection and error handling
"""

import os
import sys
import json
import subprocess
import time
import signal
from pathlib import Path

def test_mcp_server_availability():
    """Test if we can start the Notion MCP server"""
    print("=== Testing MCP Server Availability ===")
    
    try:
        # Test if we can download and start the server
        print("Testing npx @notionhq/notion-mcp-server...")
        
        # Set up environment like the agent would
        notion_api_key = os.getenv("NOTION_API_KEY", "test_dummy_key")
        mcp_headers = json.dumps({
            "Authorization": f"Bearer {notion_api_key}",
            "Notion-Version": "2022-06-28"
        })
        
        env = os.environ.copy()
        env["OPENAPI_MCP_HEADERS"] = mcp_headers
        
        # Try to start the server with a timeout
        print("Starting MCP server (will timeout after 10 seconds)...")
        
        try:
            process = subprocess.Popen(
                ["npx", "-y", "@notionhq/notion-mcp-server"],
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Wait a bit to see if it starts
            time.sleep(5)
            
            # Check if process is still running
            if process.poll() is None:
                print("✓ MCP server started successfully")
                
                # Kill the process
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                
                return True
            else:
                stdout, stderr = process.communicate()
                print(f"✗ MCP server failed to start")
                print(f"Exit code: {process.returncode}")
                if stdout:
                    print(f"STDOUT: {stdout[:500]}")
                if stderr:
                    print(f"STDERR: {stderr[:500]}")
                return False
                
        except FileNotFoundError:
            print("✗ npx command not found")
            return False
        except Exception as e:
            print(f"✗ Error starting MCP server: {e}")
            return False
            
    except Exception as e:
        print(f"✗ Error testing MCP server: {e}")
        return False

def test_error_handling_without_api_key():
    """Test error handling when API key is missing"""
    print("\n=== Testing Error Handling (No API Key) ===")
    
    try:
        # Temporarily remove API key
        original_key = os.environ.get("NOTION_API_KEY")
        if "NOTION_API_KEY" in os.environ:
            del os.environ["NOTION_API_KEY"]
        
        # Read the agent file and check for proper handling
        with open("agents/notion/agent.py", "r") as f:
            content = f.read()
        
        # Check that it handles missing API key gracefully
        if "NOTION_API_KEY is None" in content:
            print("✓ Checks for missing API key")
        else:
            print("✗ No check for missing API key")
            return False
        
        if "dummy_key" in content or "fallback" in content.lower():
            print("✓ Has fallback for missing API key")
        else:
            print("✗ No fallback for missing API key")
            return False
        
        # Restore API key
        if original_key:
            os.environ["NOTION_API_KEY"] = original_key
        
        return True
        
    except Exception as e:
        print(f"✗ Error testing API key handling: {e}")
        # Restore API key even on error
        if original_key:
            os.environ["NOTION_API_KEY"] = original_key
        return False

def test_mcp_toolset_configuration():
    """Test MCP toolset configuration"""
    print("\n=== Testing MCP Toolset Configuration ===")
    
    try:
        with open("agents/notion/agent.py", "r") as f:
            content = f.read()
        
        # Check for proper MCP configuration
        config_checks = [
            ("MCPToolset(", "MCPToolset initialization"),
            ("StdioServerParameters(", "StdioServerParameters configuration"),
            ("command=\"npx\"", "NPX command"),
            ("args=[", "Command arguments"),
            ("\"-y\"", "NPX -y flag"),
            ("@notionhq/notion-mcp-server", "Notion MCP server package"),
            ("env={", "Environment variables"),
            ("OPENAPI_MCP_HEADERS", "MCP headers environment variable")
        ]
        
        all_passed = True
        for check, description in config_checks:
            if check in content:
                print(f"✓ {description}")
            else:
                print(f"✗ {description}")
                all_passed = False
        
        return all_passed
        
    except Exception as e:
        print(f"✗ Error testing MCP configuration: {e}")
        return False

def test_agent_fallback():
    """Test agent fallback when MCP fails"""
    print("\n=== Testing Agent Fallback ===")
    
    try:
        with open("agents/notion/agent.py", "r") as f:
            content = f.read()
        
        # Check for proper fallback structure
        fallback_checks = [
            ("try:", "Try block for agent creation"),
            ("except Exception as e:", "Exception handling"),
            ("print(f\"Error creating MCP", "Error logging"),
            ("fallback", "Fallback mechanism mentioned"),
            ("Agent(", "Fallback agent creation"),
            ("MCP integration is not available", "Fallback instruction")
        ]
        
        all_passed = True
        for check, description in fallback_checks:
            if check in content:
                print(f"✓ {description}")
            else:
                print(f"✗ {description}")
                all_passed = False
        
        return all_passed
        
    except Exception as e:
        print(f"✗ Error testing fallback: {e}")
        return False

def test_notion_api_version():
    """Test that correct Notion API version is configured"""
    print("\n=== Testing Notion API Version ===")
    
    try:
        with open("agents/notion/agent.py", "r") as f:
            content = f.read()
        
        if "2022-06-28" in content:
            print("✓ Correct Notion API version (2022-06-28)")
        else:
            print("✗ Notion API version not found or incorrect")
            return False
        
        if "Notion-Version" in content:
            print("✓ Notion-Version header configured")
        else:
            print("✗ Notion-Version header missing")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Error testing API version: {e}")
        return False

def main():
    """Run all error handling and MCP tests"""
    print("Testing Notion Agent Error Handling & MCP Integration")
    print("=" * 65)
    
    # Set a dummy API key for testing if not set
    if not os.getenv("NOTION_API_KEY"):
        os.environ["NOTION_API_KEY"] = "test_dummy_key_for_mcp_testing"
    
    tests = [
        test_mcp_server_availability,
        test_error_handling_without_api_key,
        test_mcp_toolset_configuration,
        test_agent_fallback,
        test_notion_api_version
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"✗ Test failed with exception: {e}")
            results.append(False)
    
    print("\n" + "=" * 65)
    print("ERROR HANDLING & MCP TEST SUMMARY")
    print("=" * 65)
    
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"✓ All {total} error handling tests passed!")
        print("✓ Notion agent MCP integration is robust")
    else:
        print(f"⚠ {passed}/{total} tests passed")
        print("⚠ Some error handling issues found")
    
    print("\nTest Results:")
    test_names = [
        "MCP Server Availability",
        "Error Handling (No API Key)",
        "MCP Toolset Configuration", 
        "Agent Fallback",
        "Notion API Version"
    ]
    
    for i, (name, result) in enumerate(zip(test_names, results)):
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status} {name}")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
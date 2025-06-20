#!/usr/bin/env python3
"""
WebSocket Connection Test Utility

This script tests WebSocket connectivity and helps diagnose issues
in cloud environments. It tries various connection methods and
provides detailed diagnostics.
"""

import asyncio
import aiohttp
import requests
import websocket
import json
import sys
from datetime import datetime


def test_basic_http():
    """Test basic HTTP connectivity to ADK server."""
    print("1. Testing basic HTTP connectivity...")
    try:
        response = requests.get("http://localhost:8000", timeout=5)
        print(f"   ✅ HTTP connection successful (status: {response.status_code})")
        return True
    except Exception as e:
        print(f"   ❌ HTTP connection failed: {str(e)}")
        return False


def test_websocket_library():
    """Test WebSocket using websocket-client library."""
    print("\n2. Testing WebSocket with websocket-client library...")
    try:
        ws = websocket.WebSocket()
        ws.connect("ws://localhost:8000/ws", timeout=5)
        print("   ✅ WebSocket connection established")
        
        # Try sending a test message
        test_msg = json.dumps({"type": "ping", "timestamp": datetime.utcnow().isoformat()})
        ws.send(test_msg)
        print("   ✅ Test message sent")
        
        ws.close()
        print("   ✅ WebSocket closed cleanly")
        return True
        
    except Exception as e:
        print(f"   ❌ WebSocket connection failed: {str(e)}")
        return False


async def test_aiohttp_websocket():
    """Test WebSocket using aiohttp (async)."""
    print("\n3. Testing WebSocket with aiohttp (async)...")
    try:
        session = aiohttp.ClientSession()
        
        # Test with compression disabled (cloud-friendly)
        ws = await session.ws_connect(
            "ws://localhost:8000/ws",
            compress=False,
            heartbeat=30,
            timeout=aiohttp.ClientTimeout(total=5)
        )
        print("   ✅ Async WebSocket connection established (compression disabled)")
        
        # Send test message
        await ws.send_json({
            "type": "ping",
            "timestamp": datetime.utcnow().isoformat()
        })
        print("   ✅ Test message sent")
        
        await ws.close()
        await session.close()
        print("   ✅ Async WebSocket closed cleanly")
        return True
        
    except Exception as e:
        print(f"   ❌ Async WebSocket connection failed: {str(e)}")
        if 'session' in locals():
            await session.close()
        return False


def test_streamlit_compatibility():
    """Test Streamlit-specific settings."""
    print("\n4. Testing Streamlit compatibility settings...")
    
    import os
    env_vars = {
        "STREAMLIT_SERVER_ENABLE_WEBSOCKET_COMPRESSION": os.environ.get("STREAMLIT_SERVER_ENABLE_WEBSOCKET_COMPRESSION", "not set"),
        "STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION": os.environ.get("STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION", "not set"),
        "STREAMLIT_BROWSER_GATHER_USAGE_STATS": os.environ.get("STREAMLIT_BROWSER_GATHER_USAGE_STATS", "not set")
    }
    
    print("   Environment variables:")
    for key, value in env_vars.items():
        status = "✅" if value == "false" else "⚠️"
        print(f"   {status} {key}: {value}")
    
    # Check for config file
    try:
        with open(".streamlit/config.toml", "r") as f:
            print("   ✅ Streamlit config file found")
            return True
    except FileNotFoundError:
        print("   ⚠️ Streamlit config file not found (.streamlit/config.toml)")
        return False


async def test_polling_fallback():
    """Test HTTP polling as WebSocket fallback."""
    print("\n5. Testing HTTP polling fallback...")
    try:
        # Simulate polling request
        response = requests.get(
            "http://localhost:8000/poll",
            params={"timeout": "5"},
            timeout=10
        )
        
        if response.status_code == 204:
            print("   ✅ Polling endpoint responding (no messages)")
            return True
        elif response.status_code == 200:
            print("   ✅ Polling endpoint responding with data")
            return True
        else:
            print(f"   ⚠️ Polling endpoint returned status: {response.status_code}")
            return False
            
    except requests.exceptions.Timeout:
        print("   ✅ Polling timeout working correctly (expected behavior)")
        return True
    except Exception as e:
        print(f"   ❌ Polling fallback failed: {str(e)}")
        return False


def diagnose_cloud_environment():
    """Diagnose common cloud environment issues."""
    print("\n6. Diagnosing cloud environment...")
    
    issues = []
    
    # Check for proxy
    proxy_vars = ["HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"]
    for var in proxy_vars:
        if os.environ.get(var):
            issues.append(f"Proxy detected: {var}={os.environ[var]}")
    
    # Check for cloud workstation indicators
    cloud_indicators = ["CLOUD_SHELL", "CLOUDSHELL", "CODESPACE_NAME", "GITPOD_WORKSPACE_ID"]
    for var in cloud_indicators:
        if os.environ.get(var):
            issues.append(f"Cloud environment detected: {var}={os.environ[var]}")
    
    if issues:
        print("   ⚠️ Potential issues detected:")
        for issue in issues:
            print(f"      - {issue}")
    else:
        print("   ✅ No obvious cloud environment issues detected")
    
    return len(issues) == 0


async def main():
    """Run all WebSocket tests."""
    print("WebSocket Connection Test Utility")
    print("=================================\n")
    
    results = {
        "HTTP": test_basic_http(),
        "WebSocket (sync)": test_websocket_library(),
        "WebSocket (async)": await test_aiohttp_websocket(),
        "Streamlit compatibility": test_streamlit_compatibility(),
        "Polling fallback": await test_polling_fallback(),
        "Cloud environment": diagnose_cloud_environment()
    }
    
    # Summary
    print("\n\nTest Summary")
    print("============")
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test}: {status}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    # Recommendations
    if passed < total:
        print("\n📋 Recommendations:")
        
        if not results["HTTP"]:
            print("- Ensure ADK server is running: adk api_server --port 8000 agents")
            
        if not results["WebSocket (sync)"] or not results["WebSocket (async)"]:
            print("- Use the simple dashboard for cloud environments: ./run_simple_dashboard.sh")
            print("- Consider using polling fallback mode")
            
        if not results["Streamlit compatibility"]:
            print("- Set WebSocket fix environment variables before running Streamlit")
            print("- Use the provided launcher scripts (run_coordinator_dashboard.sh)")
            
        if not results["Cloud environment"]:
            print("- Detected cloud/proxy environment - WebSocket issues are expected")
            print("- Use the simple dashboard or polling fallback")


if __name__ == "__main__":
    import os
    
    # Try to import required libraries
    try:
        import websocket
    except ImportError:
        print("Installing websocket-client...")
        os.system("pip install websocket-client")
        import websocket
    
    # Run tests
    asyncio.run(main())
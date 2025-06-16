#!/usr/bin/env python3
"""
Verify the optimized Master Architect is running
"""

import requests
import time

def check_app():
    """Check if the app is running"""
    try:
        # Try common Streamlit ports
        for port in [8501, 8502, 8503, 8504, 8505]:
            try:
                response = requests.get(f"http://localhost:{port}/_stcore/health", timeout=2)
                if response.status_code == 200:
                    print(f"✅ Master Architect Optimized is running on port {port}")
                    print(f"🌐 Access it at: http://localhost:{port}")
                    print(f"\n📝 Test Instructions:")
                    print(f"1. Open the URL in your browser")
                    print(f"2. Try these test prompts:")
                    print(f"   - 'help' - Get overview of capabilities")
                    print(f"   - 'Help me design a customer service agent'")
                    print(f"   - 'Create a data analysis assistant'")
                    print(f"\n💡 Features:")
                    print(f"   - Running in Demo Mode (no API key required)")
                    print(f"   - Memory optimized with lazy loading")
                    print(f"   - Mock responses for testing")
                    print(f"   - Shows memory usage metrics")
                    return True
            except:
                continue
        
        print("❌ No Streamlit app detected on common ports")
        return False
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

if __name__ == "__main__":
    print("🏗️  Master Architect Optimized Verification")
    print("=" * 50)
    check_app()
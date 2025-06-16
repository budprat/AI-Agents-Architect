#!/usr/bin/env python3
"""
Verify the minimal Master Architect chat is working
"""

import requests
import time
import sys

def check_streamlit_app(port=8501, max_retries=5):
    """Check if Streamlit app is running"""
    url = f"http://localhost:{port}/_stcore/health"
    
    for i in range(max_retries):
        try:
            response = requests.get(url, timeout=2)
            if response.status_code == 200:
                print(f"✅ Streamlit app is running on port {port}")
                print(f"🌐 Open http://localhost:{port} in your browser")
                return True
        except:
            if i < max_retries - 1:
                print(f"⏳ Waiting for app to start... ({i+1}/{max_retries})")
                time.sleep(2)
    
    print(f"❌ Could not connect to Streamlit app on port {port}")
    return False

def main():
    print("🏗️  Master Architect Minimal Chat Verification")
    print("=" * 50)
    
    # Check both possible ports
    for port in [8501, 8502]:
        if check_streamlit_app(port):
            print(f"\n📝 Next Steps:")
            print(f"1. Open http://localhost:{port} in your browser")
            print(f"2. Try these prompts:")
            print(f"   - 'Help me design a customer service agent'")
            print(f"   - 'Create a data analysis assistant'")
            print(f"   - 'Build a code review agent'")
            print(f"\n✨ The minimal version provides:")
            print(f"   - Basic agent design guidance")
            print(f"   - Example architectures")
            print(f"   - Tool recommendations")
            print(f"   - Lightweight memory footprint (<100MB)")
            break
    else:
        print("\n❌ No Streamlit app detected")
        print("Start it with: streamlit run test_master_architect_minimal.py")

if __name__ == "__main__":
    main()
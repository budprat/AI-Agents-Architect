#!/usr/bin/env python3
"""
Check the status of the Streamlit app
"""

import requests
import psutil
import os

def check_streamlit():
    """Check Streamlit app status"""
    print("🌐 Streamlit App Status Check")
    print("=" * 50)
    
    # Check process
    streamlit_running = False
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if 'streamlit' in str(proc.info['cmdline']).lower():
                streamlit_running = True
                print(f"✅ Streamlit process found (PID: {proc.info['pid']})")
                break
        except:
            pass
    
    if not streamlit_running:
        print("❌ No Streamlit process found")
        return
    
    # Check HTTP endpoints
    for port in [8501, 8502, 8503, 8504, 8505]:
        try:
            response = requests.get(f"http://localhost:{port}/_stcore/health", timeout=2)
            if response.status_code == 200:
                print(f"✅ Streamlit app running on port {port}")
                print(f"🌐 Access URL: http://localhost:{port}")
                
                # Test if it's our app
                try:
                    page_response = requests.get(f"http://localhost:{port}", timeout=2)
                    if "Master Architect" in page_response.text:
                        print("✅ Confirmed: Master Architect Optimized is running!")
                        print("\n📝 Features available:")
                        print("   - Demo Mode (no API key required)")
                        print("   - Memory optimized (<200MB)")
                        print("   - 8-step workflow examples")
                        print("   - Lazy loading for ML modules")
                except:
                    pass
                
                return True
        except:
            continue
    
    print("⚠️  Streamlit process exists but not accessible via HTTP")
    return False

if __name__ == "__main__":
    check_streamlit()
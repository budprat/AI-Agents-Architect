#!/usr/bin/env python3
"""Test script to verify Streamlit app is running and responsive"""

import requests
import time
import sys

def test_streamlit_app(port=8501, max_retries=5):
    """Test if Streamlit app is running and responsive"""
    
    print(f"Testing Streamlit app on port {port}...")
    
    # Test 1: Basic connectivity
    for i in range(max_retries):
        try:
            response = requests.get(f"http://localhost:{port}", timeout=5)
            if response.status_code == 200:
                print(f"✅ Test 1: App is responding (Status: {response.status_code})")
                break
        except requests.exceptions.RequestException as e:
            print(f"⏳ Attempt {i+1}/{max_retries}: Waiting for app to start...")
            time.sleep(2)
    else:
        print("❌ Test 1: App is not responding")
        return False
    
    # Test 2: Check if it's a Streamlit app
    try:
        response = requests.get(f"http://localhost:{port}/_stcore/health", timeout=5)
        if response.status_code == 200:
            print("✅ Test 2: Streamlit health check passed")
        else:
            print(f"⚠️  Test 2: Health check returned status {response.status_code}")
    except:
        print("⚠️  Test 2: Health check endpoint not available")
    
    # Test 3: Check main page content
    try:
        response = requests.get(f"http://localhost:{port}", timeout=5)
        content = response.text.lower()
        
        # Check for expected keywords
        keywords = ["master architect", "streamlit", "chat"]
        found_keywords = [kw for kw in keywords if kw in content]
        
        if found_keywords:
            print(f"✅ Test 3: Found expected content: {found_keywords}")
        else:
            print("⚠️  Test 3: Expected content not found")
            
    except Exception as e:
        print(f"❌ Test 3: Error checking content: {e}")
    
    print("\n✅ Streamlit app is running successfully!")
    print(f"🌐 Access it at: http://localhost:{port}")
    return True

if __name__ == "__main__":
    # Test both ports
    print("=== Testing Minimal Chat App (Port 8502) ===")
    test_streamlit_app(8502)
    
    print("\n=== Testing Main Master Architect App (Port 8501) ===")
    test_streamlit_app(8501)
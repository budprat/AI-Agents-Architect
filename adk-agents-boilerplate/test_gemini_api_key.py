#!/usr/bin/env python3
"""
Test the Gemini API key
"""

import google.generativeai as genai
import asyncio

async def test_gemini_key():
    """Test if the Gemini API key works"""
    import os
    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        print("❌ Error: GOOGLE_API_KEY environment variable is not set")
        print("Please set it in your .env file or export it:")
        print("  export GOOGLE_API_KEY='your_api_key_here'")
        return False

    print("🔑 Testing Gemini API Key")
    print("=" * 50)
    print(f"Key: {api_key[:10]}...{api_key[-4:]}")
    
    # Configure the API
    genai.configure(api_key=api_key)
    
    try:
        # Test with a simple generation
        print("\n📝 Sending test request...")
        
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content("Say 'API key is working!' if you can read this.")
        
        print(f"\n✅ Response: {response.text}")
        print("\n🎉 Gemini API key is valid and working!")
        
        # Test streaming
        print("\n🔄 Testing streaming...")
        response = model.generate_content("Count from 1 to 5", stream=True)
        
        print("Stream response: ", end="")
        for chunk in response:
            if chunk.text:
                print(chunk.text, end="")
        
        print("\n\n✅ Streaming works!")
        
        # Test with agent context
        print("\n🤖 Testing Master Architect context...")
        agent_prompt = """You are the Master Architect v2.0. 
        User asks: What are the key steps to design an AI agent?
        Provide a brief overview."""
        
        response = model.generate_content(agent_prompt)
        print(f"Agent response preview: {response.text[:200]}...")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        
        if "API_KEY_INVALID" in str(e) or "403" in str(e):
            print("\n⚠️  This API key is invalid or expired")
            print("Please check:")
            print("1. The key is from Google AI Studio")
            print("2. The key hasn't been revoked")
            print("3. The Gemini API is enabled for your project")
        
        return False

if __name__ == "__main__":
    success = asyncio.run(test_gemini_key())
    
    if success:
        print("\n📌 Next steps:")
        print("1. The Master Architect with Gemini is ready to run")
        print("2. You can now use Gemini 1.5 Flash powered responses")
        print("3. Try asking complex agent design questions!")
    else:
        print("\n📌 Alternative:")
        print("Use the demo version that works without an API key")
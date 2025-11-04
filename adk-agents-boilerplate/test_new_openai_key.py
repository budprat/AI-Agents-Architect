#!/usr/bin/env python3
"""
Test the new OpenAI API key
"""

import asyncio
import os
from openai import AsyncOpenAI

async def test_api_key():
    """Test if the OpenAI API key works"""
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        print("❌ Error: OPENAI_API_KEY environment variable is not set")
        print("Please set it in your .env file or export it:")
        print("  export OPENAI_API_KEY='your_api_key_here'")
        return False

    print("🔑 Testing OpenAI API Key")
    print("=" * 50)
    print(f"Key: {api_key[:10]}...{api_key[-4:]}")

    client = AsyncOpenAI(api_key=api_key)
    
    try:
        # Test with a simple completion
        print("\n📝 Sending test request...")
        
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Say 'API key is working!' if you can read this."}
            ],
            max_tokens=50
        )
        
        result = response.choices[0].message.content
        print(f"\n✅ Response: {result}")
        print("\n🎉 API key is valid and working!")
        
        # Test streaming
        print("\n🔄 Testing streaming...")
        stream = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "user", "content": "Count from 1 to 5"}
            ],
            stream=True,
            max_tokens=50
        )
        
        print("Stream response: ", end="")
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                print(chunk.choices[0].delta.content, end="")
        print("\n\n✅ Streaming works!")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        
        if "401" in str(e) or "Incorrect API key" in str(e):
            print("\n⚠️  This API key is invalid or expired")
            print("Please check:")
            print("1. The key is complete and correctly copied")
            print("2. The key hasn't been revoked")
            print("3. You have an active OpenAI subscription")
        
        return False

if __name__ == "__main__":
    success = asyncio.run(test_api_key())
    
    if success:
        print("\n📌 Next steps:")
        print("1. The Master Architect with OpenAI is running on http://localhost:8502")
        print("2. You can now use GPT-4 powered responses")
        print("3. Try asking complex agent design questions!")
    else:
        print("\n📌 Alternative:")
        print("Use the demo version at http://localhost:8501")
        print("It provides full functionality without needing an API key")
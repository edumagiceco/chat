#!/usr/bin/env python3
"""
Test script to verify Ollama connectivity and model availability
Run this before starting the backend to ensure Ollama is properly configured
"""
import httpx
import asyncio
import sys


async def test_ollama():
    """Test Ollama connection and model availability"""
    base_url = "http://localhost:11434"
    model = "gpt-oss:20b"

    print("🔍 Testing Ollama connection...")
    print(f"Base URL: {base_url}")
    print(f"Model: {model}\n")

    try:
        # Test 1: Check if Ollama is running
        print("1️⃣ Checking if Ollama is running...")
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{base_url}/api/tags")

            if response.status_code != 200:
                print(f"❌ Ollama returned status {response.status_code}")
                print("   Make sure Ollama is running: ollama serve")
                return False

            print("✅ Ollama is running!\n")

            # Test 2: Check if model is available
            print("2️⃣ Checking if gpt-oss:20b model is available...")
            models = response.json().get("models", [])
            model_names = [m.get("name") for m in models]

            if model not in model_names:
                print(f"❌ Model '{model}' not found")
                print(f"   Available models: {', '.join(model_names) if model_names else 'None'}")
                print(f"   Pull the model: ollama pull {model}")
                return False

            print(f"✅ Model '{model}' is available!\n")

            # Test 3: Send a test prompt
            print("3️⃣ Testing model with a simple prompt...")
            test_prompt = "Say 'Hello, I am working!' in one sentence."

            response = await client.post(
                f"{base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": test_prompt,
                    "stream": False
                },
                timeout=60.0
            )

            if response.status_code != 200:
                print(f"❌ Model test failed with status {response.status_code}")
                return False

            result = response.json()
            ai_response = result.get("response", "").strip()

            print(f"✅ Model response: {ai_response}\n")

            # Test 4: Check response time
            print("4️⃣ Performance check...")
            total_time = result.get("total_duration", 0) / 1e9  # Convert to seconds
            print(f"   Response time: {total_time:.2f} seconds")

            if total_time > 30:
                print("   ⚠️  Response time is slow (>30s). Consider using a smaller model.")
            else:
                print("   ✅ Response time is acceptable")

            print("\n" + "="*50)
            print("🎉 All tests passed! Ollama is ready to use.")
            print("="*50)
            return True

    except httpx.ConnectError:
        print("❌ Cannot connect to Ollama")
        print("   Make sure Ollama is running: ollama serve")
        return False
    except httpx.TimeoutException:
        print("❌ Request timed out")
        print("   The model might be too slow or Ollama is overloaded")
        return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False


if __name__ == "__main__":
    print("\n" + "="*50)
    print("Ollama Configuration Test")
    print("="*50 + "\n")

    result = asyncio.run(test_ollama())

    if not result:
        print("\n❌ Test failed. Please fix the issues above before starting the backend.")
        sys.exit(1)
    else:
        print("\n✅ You can now start the backend server!")
        sys.exit(0)

#!/usr/bin/env python3
"""Test script to verify Ollama connection and list available models."""

import requests
import json
import sys

def test_ollama_connection(base_url="http://localhost:11434"):
    """Test Ollama connection and list available models."""
    print(f"🔍 Testing Ollama connection at {base_url}...\n")
    
    # Test 1: Check if Ollama server is responding
    try:
        response = requests.get(f"{base_url}/api/tags", timeout=5)
        if response.status_code == 200:
            print("✅ Ollama server is running and accessible!\n")
            
            # Parse and display models
            data = response.json()
            models = data.get('models', [])
            
            if models:
                print(f"📦 Found {len(models)} installed model(s):\n")
                for model in models:
                    name = model.get('name', 'Unknown')
                    size = model.get('size', 0)
                    modified = model.get('modified_at', 'Unknown')
                    print(f"  • {name}")
                    if size:
                        size_gb = size / (1024**3)
                        print(f"    Size: {size_gb:.2f} GB")
                    print(f"    Modified: {modified}\n")
                
                # Check if llama3 is available
                has_llama3 = any('llama3' in model.get('name', '') for model in models)
                if has_llama3:
                    print("✅ llama3 model is available! Ready to use.\n")
                else:
                    print("⚠️  Warning: llama3 model not found.")
                    print("   Run: ollama pull llama3\n")
                
                return True
            else:
                print("⚠️  Warning: No models found.")
                print("   Run: ollama pull llama3\n")
                return False
        else:
            print(f"❌ Ollama server responded with status code {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to Ollama at {base_url}")
        print("   Make sure Ollama is running.\n")
        return False
    except requests.exceptions.Timeout:
        print(f"❌ Connection timeout while trying to reach {base_url}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_model_response(base_url="http://localhost:11434", model="llama3"):
    """Test if a specific model can generate a response."""
    print(f"🧪 Testing {model} model response...\n")
    
    try:
        response = requests.post(
            f"{base_url}/api/generate",
            json={
                "model": model,
                "prompt": "Hello, this is a test. Please respond with 'OK' if you can read this.",
                "stream": False
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Model '{model}' is working!")
            print(f"   Response: {data.get('response', '')[:100]}...\n")
            return True
        else:
            print(f"❌ Model '{model}' test failed with status {response.status_code}")
            print(f"   Response: {response.text}\n")
            return False
    except Exception as e:
        print(f"❌ Error testing model: {e}\n")
        return False

if __name__ == "__main__":
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:11434"
    
    # Test connection
    is_connected = test_ollama_connection(base_url)
    
    if is_connected:
        # Test model if connection successful
        test_model_response(base_url, "llama3")
    
    sys.exit(0 if is_connected else 1)





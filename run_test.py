#!/usr/bin/env python3
"""
Quick test runner for the Qwen Image endpoint
"""

import os
import sys
import subprocess

# Set the endpoint ID from our deployment
ENDPOINT_ID = "tmtn0fe97vkuht"

def main():
    print("🚀 Quick Test Runner for Qwen Image Endpoint")
    print("=" * 50)
    print(f"📍 Endpoint ID: {ENDPOINT_ID}")
    print()
    
    # Check if API key is provided
    api_key = os.getenv("RUNPOD_API_KEY")
    
    if not api_key:
        print("🔑 Please provide your RunPod API key:")
        print("You can either:")
        print("1. Set environment variable: export RUNPOD_API_KEY=your_key")
        print("2. Get your key from: https://console.runpod.io/api-keys")
        print()
        
        api_key = input("Enter your RunPod API Key: ").strip()
        
        if not api_key:
            print("❌ API key is required to test the endpoint")
            return
    
    print("🧪 Running endpoint tests...")
    print("💡 Note: First request may take 2-3 minutes for model download")
    print()
    
    # Set environment variables and run the test
    env = os.environ.copy()
    env["RUNPOD_ENDPOINT_ID"] = ENDPOINT_ID
    env["RUNPOD_API_KEY"] = api_key
    
    try:
        # Run the actual test script
        subprocess.run([sys.executable, "test_endpoint.py"], 
                      env=env, 
                      cwd=os.path.dirname(os.path.abspath(__file__)))
    except KeyboardInterrupt:
        print("\n⏹️ Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Error running test: {e}")

if __name__ == "__main__":
    main()
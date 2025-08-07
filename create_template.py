#!/usr/bin/env python3
"""
Create RunPod template for Qwen Image serverless worker
"""

import runpod
import os
import sys

def create_template():
    """Create a RunPod template"""
    
    # Get API key from environment
    api_key = os.getenv('RUNPOD_API_KEY')
    if not api_key:
        print("❌ Please set RUNPOD_API_KEY environment variable")
        return None
    
    # Configure RunPod client
    runpod.api_key = api_key
    
    # Docker image - replace with your actual image
    docker_image = os.getenv('DOCKER_IMAGE', 'your-username/runpod-qwen-image:latest')
    
    template_config = {
        "name": "Qwen Image ComfyUI Worker",
        "imageName": docker_image,
        "containerDiskInGb": 50,  # Large disk for models and outputs
        "volumeInGb": 20,
        "volumeMountPath": "/workspace",
        "env": {
            "HANDLER_FILE": "handler.py",
            "HANDLER_FUNCTION": "handler",
            "COMFYUI_URL": "http://127.0.0.1:8188",
            "OUTPUT_DIR": "/comfyui/output",
            "MAX_TIMEOUT": "300"
        },
        "ports": "8000/http",
        "isServerless": True,
        "readme": """# Qwen Image ComfyUI Serverless Worker

A high-performance serverless worker for generating images using the Qwen Image model in ComfyUI.

## Features
- Qwen Image model with FP8 quantization
- Auto-scaling serverless deployment
- Support for custom ComfyUI workflows
- High-quality image generation up to 2048x2048

## Usage
```python
import requests

payload = {
    "input": {
        "prompt": "A beautiful landscape painting",
        "width": 1024,
        "height": 1024,
        "steps": 20
    }
}

response = requests.post(
    "https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/run",
    headers={"Authorization": "Bearer YOUR_API_KEY"},
    json=payload
)
```

## Parameters
- `prompt`: Text description of desired image
- `negative_prompt`: What to avoid in the image
- `width/height`: Image dimensions (64-2048)
- `steps`: Inference steps (1-50)
- `cfg`: Guidance scale
- `seed`: Random seed
- `workflow`: Custom ComfyUI workflow

## Model Details
- Diffusion Model: qwen_image_fp8_e4m3fn.safetensors
- Text Encoder: qwen_2.5_vl_7b_fp8_scaled.safetensors
- VAE: qwen_image_vae.safetensors

## Performance
- Cold Start: ~30-60 seconds
- Inference: ~20-40 seconds
- Recommended: 16GB+ VRAM
""",
        "dockerEntrypoint": ["python", "-u", "handler.py"],
        "dockerStartCmd": None
    }
    
    try:
        print("🔨 Creating RunPod template...")
        print(f"📦 Docker Image: {docker_image}")
        
        # Create the template
        template = runpod.create_template(**template_config)
        
        template_id = template.get('id')
        if template_id:
            print(f"✅ Template created successfully!")
            print(f"📋 Template ID: {template_id}")
            print(f"🔗 Template URL: https://console.runpod.io/deploy?template={template_id}")
            return template_id
        else:
            print(f"❌ Failed to create template: {template}")
            return None
            
    except Exception as e:
        print(f"❌ Error creating template: {str(e)}")
        return None

def main():
    """Main function"""
    print("🎨 RunPod Qwen Image Template Creator")
    print("=" * 50)
    
    # Check required environment variables
    if not os.getenv('RUNPOD_API_KEY'):
        print("❌ Missing RUNPOD_API_KEY environment variable")
        print("   Get your API key from: https://console.runpod.io/api-keys")
        sys.exit(1)
    
    docker_image = os.getenv('DOCKER_IMAGE')
    if not docker_image:
        print("⚠️  DOCKER_IMAGE not set, using placeholder")
        print("   Set your Docker image: export DOCKER_IMAGE=your-username/runpod-qwen-image:latest")
    
    # Create template
    template_id = create_template()
    
    if template_id:
        print("\n🎉 Template created successfully!")
        print("\nNext steps:")
        print("1. Build and push your Docker image:")
        print(f"   docker build -t {docker_image or 'your-username/runpod-qwen-image:latest'} .")
        print(f"   docker push {docker_image or 'your-username/runpod-qwen-image:latest'}")
        print("2. Create a serverless endpoint using this template")
        print("3. Test with the example workflow")
    else:
        print("\n❌ Template creation failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
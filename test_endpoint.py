#!/usr/bin/env python3
"""
Test the Qwen Image RunPod serverless endpoint
"""

import requests
import json
import time
import base64
import os
from PIL import Image
from io import BytesIO

def test_simple_generation(endpoint_id, api_key):
    """Test simple text-to-image generation"""
    print("🎨 Testing simple text-to-image generation...")
    
    payload = {
        "input": {
            "prompt": "A vibrant neon-lit Hong Kong street scene at night with colorful Chinese signs, cinematic lighting, rain-washed streets with reflections",
            "negative_prompt": "blurry, low quality, distorted",
            "width": 1024,
            "height": 1024,
            "steps": 20,
            "cfg": 2.5,
            "seed": 42
        }
    }
    
    try:
        response = requests.post(
            f"https://api.runpod.ai/v2/{endpoint_id}/run",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=30
        )
        
        response.raise_for_status()
        result = response.json()
        
        job_id = result.get("id")
        if job_id:
            print(f"✅ Job submitted successfully! ID: {job_id}")
            return job_id
        else:
            print(f"❌ Failed to submit job: {result}")
            return None
            
    except Exception as e:
        print(f"❌ Error submitting job: {str(e)}")
        return None

def test_custom_workflow(endpoint_id, api_key):
    """Test with custom ComfyUI workflow"""
    print("🛠️ Testing custom workflow...")
    
    # Custom workflow with different parameters
    workflow = {
        "6": {
            "inputs": {
                "text": "A majestic dragon flying over ancient Chinese mountains, traditional ink painting style",
                "clip": ["38", 0]
            },
            "class_type": "CLIPTextEncode"
        },
        "7": {
            "inputs": {
                "text": "blurry, low quality, western style",
                "clip": ["38", 0]
            },
            "class_type": "CLIPTextEncode"
        },
        "3": {
            "inputs": {
                "seed": 123456,
                "steps": 25,
                "cfg": 3.0,
                "sampler_name": "euler",
                "scheduler": "simple",
                "denoise": 1,
                "model": ["66", 0],
                "positive": ["6", 0],
                "negative": ["7", 0],
                "latent_image": ["58", 0]
            },
            "class_type": "KSampler"
        },
        "37": {
            "inputs": {
                "unet_name": "qwen_image_fp8_e4m3fn.safetensors",
                "weight_dtype": "default"
            },
            "class_type": "UNETLoader"
        },
        "38": {
            "inputs": {
                "clip_name": "qwen_2.5_vl_7b_fp8_scaled.safetensors",
                "type": "qwen_image",
                "dtype": "default"
            },
            "class_type": "CLIPLoader"
        },
        "39": {
            "inputs": {
                "vae_name": "qwen_image_vae.safetensors"
            },
            "class_type": "VAELoader"
        },
        "58": {
            "inputs": {
                "width": 1328,
                "height": 1328,
                "batch_size": 1
            },
            "class_type": "EmptySD3LatentImage"
        },
        "66": {
            "inputs": {
                "shift": 3.1,
                "model": ["37", 0]
            },
            "class_type": "ModelSamplingAuraFlow"
        },
        "8": {
            "inputs": {
                "samples": ["3", 0],
                "vae": ["39", 0]
            },
            "class_type": "VAEDecode"
        },
        "60": {
            "inputs": {
                "filename_prefix": "custom_workflow",
                "images": ["8", 0]
            },
            "class_type": "SaveImage"
        }
    }
    
    payload = {
        "input": {
            "workflow": workflow
        }
    }
    
    try:
        response = requests.post(
            f"https://api.runpod.ai/v2/{endpoint_id}/run",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=30
        )
        
        response.raise_for_status()
        result = response.json()
        
        job_id = result.get("id")
        if job_id:
            print(f"✅ Custom workflow submitted successfully! ID: {job_id}")
            return job_id
        else:
            print(f"❌ Failed to submit custom workflow: {result}")
            return None
            
    except Exception as e:
        print(f"❌ Error submitting custom workflow: {str(e)}")
        return None

def check_job_status(endpoint_id, api_key, job_id):
    """Check job status and get result"""
    print(f"⏳ Checking status for job {job_id}...")
    
    max_retries = 60  # 5 minutes max
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            response = requests.get(
                f"https://api.runpod.ai/v2/{endpoint_id}/status/{job_id}",
                headers={"Authorization": f"Bearer {api_key}"},
                timeout=10
            )
            
            response.raise_for_status()
            result = response.json()
            
            status = result.get("status")
            print(f"📊 Status: {status}")
            
            if status == "COMPLETED":
                output = result.get("output")
                if output and output.get("status") == "success":
                    print("✅ Job completed successfully!")
                    return output
                else:
                    print(f"❌ Job completed with error: {output}")
                    return None
                    
            elif status in ["FAILED", "CANCELLED", "TIMED_OUT"]:
                print(f"❌ Job {status.lower()}: {result.get('error', 'Unknown error')}")
                return None
                
            elif status in ["IN_QUEUE", "IN_PROGRESS"]:
                print(f"⏳ Job {status.lower()}... ({retry_count + 1}/{max_retries})")
                time.sleep(5)
                retry_count += 1
            else:
                print(f"❓ Unknown status: {status}")
                time.sleep(5)
                retry_count += 1
                
        except Exception as e:
            print(f"⚠️ Error checking status: {str(e)}")
            time.sleep(5)
            retry_count += 1
    
    print("⏰ Timeout waiting for job completion")
    return None

def save_images(output, prefix="test"):
    """Save generated images to disk"""
    if not output or not output.get("images"):
        print("❌ No images to save")
        return
    
    os.makedirs("output", exist_ok=True)
    
    images = output["images"]
    print(f"💾 Saving {len(images)} image(s)...")
    
    for i, img_data in enumerate(images):
        try:
            # Decode base64 image
            img_base64 = img_data["image"]
            img_bytes = base64.b64decode(img_base64)
            
            # Open and save image
            img = Image.open(BytesIO(img_bytes))
            filename = f"output/{prefix}_{i+1:03d}.jpg"
            img.save(filename, "JPEG", quality=95)
            
            print(f"✅ Saved: {filename} ({img.size[0]}x{img.size[1]})")
            
        except Exception as e:
            print(f"❌ Failed to save image {i+1}: {str(e)}")

def main():
    """Main test function"""
    print("🧪 Qwen Image RunPod Endpoint Tester")
    print("=" * 50)
    
    # Get configuration from environment
    endpoint_id = os.getenv("RUNPOD_ENDPOINT_ID")
    api_key = os.getenv("RUNPOD_API_KEY")
    
    if not endpoint_id:
        endpoint_id = input("Enter RunPod Endpoint ID: ")
    
    if not api_key:
        api_key = input("Enter RunPod API Key: ")
    
    if not endpoint_id or not api_key:
        print("❌ Missing endpoint ID or API key")
        return
    
    print(f"🎯 Testing endpoint: {endpoint_id}")
    
    # Test 1: Simple generation
    job_id_1 = test_simple_generation(endpoint_id, api_key)
    if job_id_1:
        result_1 = check_job_status(endpoint_id, api_key, job_id_1)
        if result_1:
            save_images(result_1, "simple")
            print(f"📊 Metadata: {json.dumps(result_1.get('metadata', {}), indent=2)}")
    
    print("\n" + "="*50 + "\n")
    
    # Test 2: Custom workflow
    job_id_2 = test_custom_workflow(endpoint_id, api_key)
    if job_id_2:
        result_2 = check_job_status(endpoint_id, api_key, job_id_2)
        if result_2:
            save_images(result_2, "custom")
            print(f"📊 Metadata: {json.dumps(result_2.get('metadata', {}), indent=2)}")
    
    print("\n🎉 Testing complete!")
    print("Check the 'output' directory for generated images.")

if __name__ == "__main__":
    main()
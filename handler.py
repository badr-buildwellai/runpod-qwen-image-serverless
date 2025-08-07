#!/usr/bin/env python3
"""
RunPod Serverless Handler for Qwen Image ComfyUI Workflows
"""

import runpod
import requests
import json
import time
import base64
import os
from io import BytesIO
from PIL import Image

# ComfyUI API endpoints
COMFYUI_URL = "http://127.0.0.1:8188"
OUTPUT_DIR = "/comfyui/output"

def wait_for_comfyui():
    """Wait for ComfyUI to be ready"""
    max_retries = 30
    for i in range(max_retries):
        try:
            response = requests.get(f"{COMFYUI_URL}/system_stats", timeout=10)
            if response.status_code == 200:
                print("✅ ComfyUI is ready!")
                return True
        except requests.exceptions.RequestException:
            print(f"⏳ Waiting for ComfyUI... ({i+1}/{max_retries})")
            time.sleep(2)
    return False

def queue_prompt(workflow):
    """Queue a workflow in ComfyUI"""
    try:
        # Generate client ID
        client_id = str(time.time())
        
        # Queue the prompt
        data = {"prompt": workflow, "client_id": client_id}
        response = requests.post(f"{COMFYUI_URL}/prompt", json=data)
        response.raise_for_status()
        
        return response.json(), client_id
    except Exception as e:
        raise Exception(f"Failed to queue prompt: {str(e)}")

def get_queue_status():
    """Get current queue status"""
    try:
        response = requests.get(f"{COMFYUI_URL}/queue")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        raise Exception(f"Failed to get queue status: {str(e)}")

def wait_for_completion(prompt_id, client_id, timeout=300):
    """Wait for workflow completion"""
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        try:
            # Check if prompt is still in queue
            queue_status = get_queue_status()
            
            # Check running queue
            running = queue_status.get("queue_running", [])
            pending = queue_status.get("queue_pending", [])
            
            # Check if our job is still running or pending
            job_running = any(item[1] == prompt_id for item in running)
            job_pending = any(item[1] == prompt_id for item in pending)
            
            if not job_running and not job_pending:
                print("✅ Workflow completed!")
                return True
                
            print(f"⏳ Workflow in progress... ({int(time.time() - start_time)}s)")
            time.sleep(2)
            
        except Exception as e:
            print(f"⚠️ Error checking status: {str(e)}")
            time.sleep(2)
    
    raise Exception(f"Workflow timeout after {timeout}s")

def get_generated_images():
    """Get generated images from output directory"""
    images = []
    
    if not os.path.exists(OUTPUT_DIR):
        return images
    
    # Get all image files from output directory
    image_files = []
    for root, dirs, files in os.walk(OUTPUT_DIR):
        for file in files:
            if file.lower().endswith(('.png', '.jpg', '.jpeg')):
                image_files.append(os.path.join(root, file))
    
    # Sort by modification time (newest first)
    image_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
    
    # Convert to base64
    for image_path in image_files[:5]:  # Limit to 5 most recent images
        try:
            with Image.open(image_path) as img:
                # Convert to RGB if necessary
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Save to bytes
                img_buffer = BytesIO()
                img.save(img_buffer, format='JPEG', quality=95)
                img_bytes = img_buffer.getvalue()
                
                # Encode to base64
                img_base64 = base64.b64encode(img_bytes).decode('utf-8')
                
                images.append({
                    "image": img_base64,
                    "filename": os.path.basename(image_path),
                    "size": len(img_bytes)
                })
        except Exception as e:
            print(f"⚠️ Error processing image {image_path}: {str(e)}")
    
    return images

def create_default_qwen_workflow(prompt_text="A beautiful landscape", negative_prompt="", width=1024, height=1024, steps=20, cfg=2.5, seed=-1):
    """Create a default Qwen Image workflow"""
    
    if seed == -1:
        import random
        seed = random.randint(0, 2**32 - 1)
    
    workflow = {
        "6": {
            "inputs": {
                "text": prompt_text,
                "clip": ["38", 0]
            },
            "class_type": "CLIPTextEncode"
        },
        "7": {
            "inputs": {
                "text": negative_prompt,
                "clip": ["38", 0]
            },
            "class_type": "CLIPTextEncode"
        },
        "3": {
            "inputs": {
                "seed": seed,
                "steps": steps,
                "cfg": cfg,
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
                "width": width,
                "height": height,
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
                "filename_prefix": "qwen_image",
                "images": ["8", 0]
            },
            "class_type": "SaveImage"
        }
    }
    
    return workflow

def handler(job):
    """Main handler function for RunPod serverless"""
    
    try:
        print("🚀 Starting Qwen Image generation...")
        
        # Wait for ComfyUI to be ready
        if not wait_for_comfyui():
            return {"error": "ComfyUI failed to start"}
        
        # Get job input
        job_input = job.get("input", {})
        
        # Extract parameters
        workflow = job_input.get("workflow")
        prompt = job_input.get("prompt", "A beautiful landscape")
        negative_prompt = job_input.get("negative_prompt", "")
        width = job_input.get("width", 1024)
        height = job_input.get("height", 1024)
        steps = job_input.get("steps", 20)
        cfg = job_input.get("cfg", 2.5)
        seed = job_input.get("seed", -1)
        
        # Use provided workflow or create default
        if not workflow:
            workflow = create_default_qwen_workflow(
                prompt_text=prompt,
                negative_prompt=negative_prompt,
                width=width,
                height=height,
                steps=steps,
                cfg=cfg,
                seed=seed
            )
        
        print(f"📝 Prompt: {prompt}")
        print(f"📏 Size: {width}x{height}")
        print(f"⚙️ Steps: {steps}, CFG: {cfg}")
        
        # Queue the workflow
        result, client_id = queue_prompt(workflow)
        prompt_id = result.get("prompt_id")
        
        if not prompt_id:
            return {"error": "Failed to get prompt ID"}
        
        print(f"📋 Queued workflow with ID: {prompt_id}")
        
        # Wait for completion
        wait_for_completion(prompt_id, client_id)
        
        # Get generated images
        images = get_generated_images()
        
        if not images:
            return {"error": "No images were generated"}
        
        print(f"✅ Generated {len(images)} image(s)")
        
        return {
            "status": "success",
            "images": images,
            "metadata": {
                "prompt": prompt,
                "negative_prompt": negative_prompt,
                "width": width,
                "height": height,
                "steps": steps,
                "cfg": cfg,
                "seed": seed,
                "prompt_id": prompt_id
            }
        }
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return {"error": str(e)}

if __name__ == "__main__":
    print("🎨 Starting Qwen Image RunPod Serverless Worker...")
    runpod.serverless.start({"handler": handler})
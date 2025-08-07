#!/usr/bin/env python3
"""
Download Qwen Image models for ComfyUI
"""

import os
import requests
from tqdm import tqdm
from pathlib import Path

# Model URLs from Hugging Face
MODELS = {
    "diffusion_models/qwen_image_fp8_e4m3fn.safetensors": 
        "https://huggingface.co/Comfy-Org/Qwen-Image_ComfyUI/resolve/main/split_files/diffusion_models/qwen_image_fp8_e4m3fn.safetensors",
    "text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors":
        "https://huggingface.co/Comfy-Org/Qwen-Image_ComfyUI/resolve/main/split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors",
    "vae/qwen_image_vae.safetensors":
        "https://huggingface.co/Comfy-Org/Qwen-Image_ComfyUI/resolve/main/split_files/vae/qwen_image_vae.safetensors"
}

def download_file(url, filepath):
    """Download a file with progress bar"""
    print(f"📥 Downloading {os.path.basename(filepath)}...")
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    # Check if file already exists
    if os.path.exists(filepath):
        print(f"✅ {os.path.basename(filepath)} already exists, skipping...")
        return True
    
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        # Get total file size
        total_size = int(response.headers.get('content-length', 0))
        
        with open(filepath, 'wb') as f, tqdm(
            desc=os.path.basename(filepath),
            total=total_size,
            unit='B',
            unit_scale=True,
            unit_divisor=1024,
        ) as pbar:
            for chunk in response.iter_content(chunk_size=8192):
                size = f.write(chunk)
                pbar.update(size)
        
        print(f"✅ Downloaded {os.path.basename(filepath)} ({total_size / (1024**3):.1f} GB)")
        return True
        
    except Exception as e:
        print(f"❌ Failed to download {os.path.basename(filepath)}: {str(e)}")
        # Remove partial file
        if os.path.exists(filepath):
            os.remove(filepath)
        return False

def verify_models():
    """Verify that all models were downloaded successfully"""
    base_path = "/comfyui/models"
    missing_models = []
    
    for model_path in MODELS.keys():
        full_path = os.path.join(base_path, model_path)
        if not os.path.exists(full_path):
            missing_models.append(model_path)
        else:
            size = os.path.getsize(full_path)
            print(f"✅ {model_path} - {size / (1024**2):.1f} MB")
    
    if missing_models:
        print(f"❌ Missing models: {missing_models}")
        return False
    
    print("✅ All Qwen Image models are present!")
    return True

def main():
    """Main function to download all models"""
    print("🎨 Downloading Qwen Image models for ComfyUI...")
    
    base_path = "/comfyui/models"
    success_count = 0
    total_count = len(MODELS)
    
    # Download each model
    for model_path, url in MODELS.items():
        full_path = os.path.join(base_path, model_path)
        if download_file(url, full_path):
            success_count += 1
    
    print(f"\n📊 Download Summary: {success_count}/{total_count} models downloaded")
    
    # Verify all models
    if verify_models():
        print("\n🎉 All Qwen Image models ready for use!")
        return True
    else:
        print("\n❌ Some models are missing or corrupted!")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
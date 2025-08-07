# RunPod Qwen Image Serverless Worker

A RunPod serverless worker for generating images using the Qwen Image model in ComfyUI.

## Features

- 🎨 **Qwen Image Model**: Latest Qwen Image model with FP8 quantization for efficiency
- ⚡ **Serverless**: Auto-scaling RunPod serverless deployment  
- 🖼️ **High Quality**: Supports up to 2048x2048 image generation
- 📝 **Flexible**: Custom workflows or simple text-to-image API
- 🚀 **Fast**: Optimized for quick cold starts and inference

## Model Details

This worker includes the following Qwen Image models:

- **Diffusion Model**: `qwen_image_fp8_e4m3fn.safetensors` (~8.5GB)
- **Text Encoder**: `qwen_2.5_vl_7b_fp8_scaled.safetensors` (~4.1GB)  
- **VAE**: `qwen_image_vae.safetensors` (~334MB)

Total model size: ~12.9GB

## Usage

### Simple Text-to-Image

```python
import requests

payload = {
    "input": {
        "prompt": "A vibrant neon-lit Hong Kong street scene at night",
        "negative_prompt": "blurry, low quality",
        "width": 1024,
        "height": 1024,
        "steps": 20,
        "cfg": 2.5
    }
}

response = requests.post(
    "https://api.runpod.ai/v2/YOUR_ENDPOINT_ID/run",
    headers={"Authorization": "Bearer YOUR_API_KEY"},
    json=payload
)
```

### Custom ComfyUI Workflow

```python
payload = {
    "input": {
        "workflow": {
            "6": {
                "inputs": {
                    "text": "Your custom prompt here",
                    "clip": ["38", 0]
                },
                "class_type": "CLIPTextEncode"
            },
            # ... full workflow definition
        }
    }
}
```

## Input Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | string | "A beautiful landscape" | Text description of desired image |
| `negative_prompt` | string | "" | What to avoid in the image |
| `width` | integer | 1024 | Image width (64-2048) |
| `height` | integer | 1024 | Image height (64-2048) |
| `steps` | integer | 20 | Number of inference steps (1-50) |
| `cfg` | float | 2.5 | Classifier-free guidance scale |
| `seed` | integer | -1 | Random seed (-1 for random) |
| `workflow` | object | null | Custom ComfyUI workflow |

## Output Format

```json
{
    "status": "success",
    "images": [
        {
            "image": "base64_encoded_image_data",
            "filename": "qwen_image_00001.jpg",
            "size": 1234567
        }
    ],
    "metadata": {
        "prompt": "Your prompt",
        "width": 1024,
        "height": 1024,
        "steps": 20,
        "cfg": 2.5,
        "seed": 12345,
        "prompt_id": "workflow_id"
    }
}
```

## Deployment

### 1. Build Docker Image

```bash
docker build -t your-username/runpod-qwen-image .
docker push your-username/runpod-qwen-image
```

### 2. Create RunPod Template

```bash
# Use the provided script
python create_template.py
```

### 3. Deploy Serverless Endpoint

```bash
# Use the provided script  
python deploy_endpoint.py
```

## Local Development

### Build and Test Locally

```bash
# Build the image
docker build -t qwen-image-worker .

# Run locally
docker run -p 8000:8000 qwen-image-worker

# Test with curl
curl -X POST http://localhost:8000 \
  -H "Content-Type: application/json" \
  -d '{"input": {"prompt": "A beautiful sunset over mountains"}}'
```

### Model Downloads

Models are automatically downloaded during Docker build. To download manually:

```bash
python download_models.py
```

## Performance

- **Cold Start**: ~30-60 seconds (model loading)
- **Inference**: ~20-40 seconds (depending on steps/size)
- **Memory Usage**: ~16GB VRAM recommended
- **Recommended GPU**: RTX 4090, A40, A6000, H100

## Supported Resolutions

- **Square**: 512x512, 768x768, 1024x1024, 1536x1536
- **Portrait**: 768x1344, 832x1216, 896x1152  
- **Landscape**: 1344x768, 1216x832, 1152x896

## ComfyUI Workflow Compatibility

This worker is compatible with standard Qwen Image ComfyUI workflows. Required nodes:

- `UNETLoader` - For the diffusion model
- `CLIPLoader` - For the text encoder  
- `VAELoader` - For the VAE
- `ModelSamplingAuraFlow` - For proper sampling
- `EmptySD3LatentImage` - For latent generation
- `KSampler` - For denoising
- `VAEDecode` - For image decoding
- `SaveImage` - For output

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `COMFYUI_URL` | ComfyUI API endpoint | http://127.0.0.1:8188 |
| `OUTPUT_DIR` | Image output directory | /comfyui/output |
| `MAX_TIMEOUT` | Max workflow timeout (seconds) | 300 |

## Troubleshooting

### Common Issues

1. **Out of Memory**: Reduce image size or use fewer steps
2. **Timeout**: Increase `MAX_TIMEOUT` environment variable  
3. **Model Loading**: Ensure sufficient disk space (~20GB)
4. **Slow Performance**: Use GPU with at least 12GB VRAM

### Logs

Worker logs are available in RunPod dashboard:
- Model download progress
- Workflow execution status  
- Error messages and stack traces

## License

MIT License - See LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## Support

- Create an issue on GitHub
- Check RunPod documentation
- Review ComfyUI logs for workflow errors
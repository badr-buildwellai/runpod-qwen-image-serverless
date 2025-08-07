# Multi-stage build for RunPod Qwen Image ComfyUI
FROM timpietruskyblibla/runpod-worker-comfy:3.4.0-flux1-schnell

# Set working directory
WORKDIR /comfyui

# Install additional Python packages first (better caching)
RUN pip install --no-cache-dir runpod>=1.5.0 requests>=2.28.0 tqdm>=4.64.0 Pillow>=9.0.0 huggingface-hub>=0.16.0

# Copy model download script
COPY download_models.py /comfyui/

# Download Qwen Image models (this is the heavy step)
RUN python download_models.py

# Copy handler and other files
COPY handler.py /comfyui/

# Set environment variables
ENV HANDLER_FILE="handler.py"
ENV HANDLER_FUNCTION="handler"
ENV COMFYUI_URL="http://127.0.0.1:8188"
ENV OUTPUT_DIR="/comfyui/output"
ENV MAX_TIMEOUT="300"

# Create output directory
RUN mkdir -p /comfyui/output

# Expose port for RunPod
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8188/system_stats || exit 1

# Start the worker
CMD ["python", "-u", "handler.py"]
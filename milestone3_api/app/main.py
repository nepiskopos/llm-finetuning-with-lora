"""
Simple and Fast LLM Text Generation API

This API provides text generation using a fine-tuned Qwen3-0.6B model.
Designed to be fast, responsive, and easy to understand.

What this API does:
- Loads an AI language model that can generate text
- Provides a simple web interface to request text generation
- Caches responses to make repeated requests faster
- Automatically uses GPU if available for better performance
- Accepts configuration via command-line arguments
"""

# Standard Python libraries for basic functionality
import argparse          # For parsing command-line arguments
import asyncio          # For handling multiple requests at once (async programming)
import logging          # For recording what the API is doing
import os              # For checking if files exist on the computer
import time            # For measuring how long operations take
from contextlib import asynccontextmanager  # For managing API startup/shutdown
from typing import Dict, Optional           # For type hints (helps catch errors)

# Import heavy AI libraries only when needed (saves startup time)
import torch           # PyTorch - the main AI framework
from fastapi import FastAPI, HTTPException  # FastAPI - web framework for creating APIs
from fastapi.middleware.cors import CORSMiddleware  # Allows web browsers to access the API
from pydantic import BaseModel, Field       # For validating data and creating API schemas
from transformers import AutoModelForCausalLM, AutoTokenizer  # HuggingFace - AI model library
from peft import PeftModel                  # For loading fine-tuned models

# ============================================================================
# CONFIGURATION - Easy to understand settings
# ============================================================================

def parse_arguments():
    """
    Parse command-line arguments to configure the API.
    This allows users to customize the API behavior without changing code.
    """
    parser = argparse.ArgumentParser(
        description="Simple and Fast LLM Text Generation API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                                   # Use default settings
  python main.py --host 0.0.0.0 --port 8080        # Custom host and port
  python main.py --model-path /path/to/model       # Custom model path
  python main.py --workers 8 --max-cache 100       # More workers and cache
        """
    )

    # Server configuration
    parser.add_argument("--host", default="0.0.0.0",
                       help="Host to bind the server to (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=8000,
                       help="Port to run the server on (default: 8000)")
    parser.add_argument("--workers", type=int, default=4,
                       help="Number of worker processes (default: 4)")

    # Model configuration
    parser.add_argument("--model-name", default="Qwen/Qwen3-0.6B-Base",
                       help="Base model name to load (default: Qwen/Qwen3-0.6B-Base)")
    parser.add_argument("--model-path",
                       help="Path to original model (optional)")
    parser.add_argument("--lora-path",
                       help="Path to LoRA model (optional)")
    parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto",
                       help="Device to use: auto, cpu, or cuda (default: auto)")

    # Performance configuration
    parser.add_argument("--max-cache", type=int, default=50,
                       help="Maximum number of cached responses (default: 50)")
    parser.add_argument("--default-max-length", type=int, default=100,
                       help="Default maximum response length (default: 100)")
    parser.add_argument("--timeout", type=int, default=30,
                       help="Generation timeout in seconds (default: 30)")

    # Logging configuration
    parser.add_argument("--log-level", choices=["DEBUG", "INFO", "WARNING", "ERROR"],
                       default="INFO", help="Logging level (default: INFO)")

    return parser.parse_args()

# Parse command-line arguments
ARGS = parse_arguments()

# Configuration dictionary based on command-line arguments
CONFIG = {
    "model_name": ARGS.model_name,
    "model_path": ARGS.model_path,
    "lora_path": ARGS.lora_path,
    "device": ARGS.device,
    "max_cache_size": ARGS.max_cache,
    "default_max_length": ARGS.default_max_length,
    "timeout_seconds": ARGS.timeout,
    "host": ARGS.host,
    "port": ARGS.port,
    "workers": ARGS.workers,
}

# ============================================================================
# LOGGING SETUP - Records what the API is doing
# ============================================================================

# Configure logging based on command-line argument
logging.basicConfig(
    level=getattr(logging, ARGS.log_level),
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# GLOBAL STATE - Variables that are shared across the entire API
# ============================================================================

# Simple global variables - these hold the AI model and related data
model = None           # The actual AI model (loaded once when API starts)
tokenizer = None       # Converts text to numbers the AI can understand
device = None          # Whether we're using CPU or GPU
response_cache = {}    # Simple cache to remember recent responses (makes API faster)

# ============================================================================
# DATA MODELS - Define the structure of requests and responses
# ============================================================================

class GenerateRequest(BaseModel):
    """
    Simple request model for text generation.
    This defines what data the API expects when someone wants to generate text.
    """
    prompt: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="What you want the AI to write about"
    )
    max_length: int = Field(
        default=CONFIG["default_max_length"],
        ge=10,
        le=500,
        description="How long the response should be (words)"
    )
    temperature: float = Field(
        default=0.7,
        ge=0.1,
        le=1.5,
        description="Creativity level (0.1=conservative, 1.5=creative)"
    )

class GenerateResponse(BaseModel):
    """
    Simple response model.
    This defines what the API sends back after generating text.
    """
    text: str = Field(description="The generated text")
    time_taken: float = Field(description="How long it took to generate (seconds)")
    cached: bool = Field(description="Whether this was served from cache")

class HealthResponse(BaseModel):
    """
    Simple health check response.
    Used to check if the API is working properly.
    """
    status: str = Field(description="Service status")
    model_ready: bool = Field(description="Whether the model is loaded")
    device: str = Field(description="Device being used (CPU/GPU)")

# ============================================================================
# MODEL LOADING - Load the AI model when the API starts
# ============================================================================

def setup_device():
    """
    Automatically choose the best device (CPU or GPU).
    GPU is much faster for AI tasks, so we use it if available.
    """
    global device

    if CONFIG["device"] == "auto":
        if torch.cuda.is_available():
            device = "cuda"
            logger.info("🚀 Using GPU for faster processing")
        else:
            device = "cpu"
            logger.info("💻 Using CPU (GPU not available)")
    else:
        device = CONFIG["device"]
        if device == "cuda" and not torch.cuda.is_available():
            logger.warning("⚠️ CUDA requested but not available, falling back to CPU")
            device = "cpu"
        logger.info(f"🔧 Using {device.upper()} as requested")

    return device

async def load_model():
    """
    Load the AI model - this happens once when the server starts.
    This is the most time-consuming part of startup.
    """
    global model, tokenizer

    logger.info("📚 Loading AI model...")
    start_time = time.time()

    try:
        # Step 1: Setup device (CPU or GPU)
        setup_device()

        # Step 2: Load the tokenizer (converts text to numbers)
        if CONFIG["model_path"] and os.path.exists(CONFIG["model_path"]):
            try:
                logger.info(f"Loading base tokenizer from: {CONFIG['model_path']}/tokenizer")
                tokenizer = AutoTokenizer.from_pretrained(
                    f"{CONFIG['model_path']}/tokenizer",
                    trust_remote_code=True
                )
                # Set a special token for padding (filling shorter texts)
                if tokenizer.pad_token is None:
                    tokenizer.pad_token = tokenizer.eos_token
            except Exception as e:
                logger.error(f"❌ Failed to load from specified path: {e}")

        # Step 3: Load the base AI model
        if CONFIG["model_path"] and os.path.exists(CONFIG["model_path"]):
            try:
                logger.info(f"Loading base model: {CONFIG['model_path']}/model")
                base_model = AutoModelForCausalLM.from_pretrained(
                    f"{CONFIG['model_path']}/model",
                    torch_dtype=torch.float16 if device == "cuda" else torch.float32,
                    device_map="auto" if device == "cuda" else None,
                    trust_remote_code=True,
                    low_cpu_mem_usage=True
                )
            except Exception as e:
                logger.error(f"❌ Failed to load from specified path: {e}")

        # Step 4: Try to load fine-tuned version if specified or available
        fine_tuned_loaded = False

        # First, try the explicitly specified model path
        if CONFIG["lora_path"] and os.path.exists(CONFIG["lora_path"]):
            try:
                logger.info(f"🎯 Loading fine-tuned model from: {CONFIG['lora_path']}")
                model = PeftModel.from_pretrained(base_model, CONFIG["lora_path"])
                fine_tuned_loaded = True
                logger.info("✅ Fine-tuned model loaded successfully!")
            except Exception as e:
                logger.error(f"❌ Failed to load from specified path: {e}")

        # If no explicit path or it failed, try common paths
        if not fine_tuned_loaded:
            common_paths = [
                "/home/app/adapters",
                "../milestone2_finetuning/adapters",
            ]

            for path in common_paths:
                if os.path.exists(path):
                    try:
                        logger.info(f"🎯 Loading fine-tuned model from: {path}")
                        model = PeftModel.from_pretrained(base_model, path)
                        logger.info("✅ Fine-tuned model loaded successfully!")
                        break
                    except Exception as e:
                        logger.warning(f"Could not load from {path}: {e}")
                        continue

        # Report how long loading took
        load_time = time.time() - start_time
        logger.info(f"✅ Model loaded in {load_time:.1f} seconds")

    except Exception as e:
        logger.error(f"❌ Failed to load model: {e}")
        raise

# ============================================================================
# TEXT GENERATION - The core function that generates text
# ============================================================================

def create_cache_key(prompt: str, max_length: int, temperature: float) -> str:
    """
    Create a simple cache key for the request.
    This helps us remember responses for identical requests.
    """
    return f"{prompt[:50]}_{max_length}_{temperature}"

async def generate_text_simple(prompt: str, max_length: int, temperature: float) -> str:
    """
    Generate text using the model - optimized for speed and simplicity.
    This is the main function that does the actual text generation.
    """

    def _generate():
        """
        The actual generation happens in a separate thread to avoid blocking.
        This prevents the API from freezing while generating text.
        """
        try:
            # Step 1: Prepare the input (convert text to numbers)
            inputs = tokenizer(
                prompt,
                return_tensors="pt",
                padding=True,
                truncation=True,
                max_length=min(256, max_length)
            )

            # Step 2: Move data to the right device (CPU or GPU)
            if device == "cuda":
                inputs = {k: v.cuda() for k, v in inputs.items()}
            else:
                inputs = {k: v.to(device) for k, v in inputs.items()}

            # Step 3: Generate text with optimized settings
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_length=min(inputs['input_ids'].shape[1] + max_length, 512),
                    temperature=temperature,
                    do_sample=True,
                    top_p=0.9,
                    pad_token_id=tokenizer.pad_token_id,
                    eos_token_id=tokenizer.eos_token_id,
                    early_stopping=True,
                    use_cache=True,
                    repetition_penalty=1.1,
                    no_repeat_ngram_size=2
                )

            # Step 4: Convert the generated numbers back to text
            generated = tokenizer.decode(outputs[0], skip_special_tokens=True)

            # Step 5: Remove the original prompt from the output
            if generated.startswith(prompt):
                generated = generated[len(prompt):].strip()

            # Step 6: Ensure we have some output (fallback message)
            if not generated:
                generated = "I understand your request."

            return generated

        except Exception as e:
            logger.error(f"Generation error: {e}")
            return f"Sorry, I encountered an error: {str(e)}"

    # Run generation in background thread (prevents API from freezing)
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _generate)

# ============================================================================
# API ENDPOINTS - The web interface for the API
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup and shutdown handling.
    This runs when the API starts and stops.
    """
    logger.info("🚀 Starting AI Text Generation API...")
    logger.info(f"📋 Configuration: {CONFIG}")
    await load_model()
    logger.info("✅ API is ready!")
    yield
    logger.info("👋 Shutting down API...")

# Create the FastAPI app (the web server)
app = FastAPI(
    title="Simple AI Text Generator",
    description="Generate text using a fine-tuned AI model",
    version="1.0.0",
    lifespan=lifespan
)

# Allow cross-origin requests (lets web browsers access the API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_model=Dict)
async def root():
    """
    Simple welcome message.
    This is what users see when they visit the API homepage.
    """
    return {
        "message": "AI Text Generation API",
        "status": "running",
        "configuration": {
            "model": CONFIG["model_name"],
            "device": device,
            "cache_size": len(response_cache),
            "max_cache": CONFIG["max_cache_size"]
        },
        "endpoints": {
            "generate": "/generate - Create text",
            "health": "/health - Check if API is working",
            "model-info": "/model-info - Get model information"
        }
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Check if the API is working properly.
    Useful for monitoring and debugging.
    """
    return HealthResponse(
        status="healthy",
        model_ready=model is not None and tokenizer is not None,
        device=device or "unknown"
    )

@app.post("/generate", response_model=GenerateResponse)
async def generate_text(request: GenerateRequest):
    """
    Generate text based on the user's prompt.
    This is the main endpoint that users will call.
    """

    # Step 1: Check if model is ready
    if model is None or tokenizer is None:
        raise HTTPException(status_code=503, detail="Model not ready yet")

    # Step 2: Check cache first (for speed)
    cache_key = create_cache_key(request.prompt, request.max_length, request.temperature)
    if cache_key in response_cache:
        logger.info("⚡ Serving from cache")
        return GenerateResponse(
            text=response_cache[cache_key],
            time_taken=0.01,
            cached=True
        )

    # Step 3: Generate new text
    start_time = time.time()
    logger.info(f"🎯 Generating text for: {request.prompt[:50]}...")

    try:
        # Call the text generation function
        generated_text = await generate_text_simple(
            request.prompt,
            request.max_length,
            request.temperature
        )

        # Calculate how long it took
        time_taken = time.time() - start_time

        # Step 4: Cache the result for future requests
        if len(response_cache) >= CONFIG["max_cache_size"]:
            # Remove oldest entry if cache is full
            oldest_key = next(iter(response_cache))
            del response_cache[oldest_key]

        response_cache[cache_key] = generated_text

        logger.info(f"✅ Generated in {time_taken:.1f}s")

        # Step 5: Return the response
        return GenerateResponse(
            text=generated_text,
            time_taken=time_taken,
            cached=False
        )

    except Exception as e:
        logger.error(f"❌ Generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")

@app.get("/model-info")
async def model_info():
    """
    Get information about the loaded model.
    Useful for debugging and monitoring.
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    # Check if we're using a fine-tuned model
    is_fine_tuned = hasattr(model, 'peft_config') and model.peft_config is not None

    return {
        "model_type": "Fine-tuned Qwen3-0.6B" if is_fine_tuned else "Base Qwen3-0.6B",
        "base_model": CONFIG["model_name"],
        "device": device,
        "fine_tuned": is_fine_tuned,
        "cache_size": len(response_cache),
        "max_cache_size": CONFIG["max_cache_size"],
        "configuration": CONFIG
    }

# ============================================================================
# MAIN ENTRY POINT - How to run the API
# ============================================================================

if __name__ == "__main__":
    """
    This runs when you execute this file directly.
    It starts the web server with the specified configuration.
    """
    import uvicorn

    logger.info(f"🚀 Starting server on {CONFIG['host']}:{CONFIG['port']}")
    logger.info(f"👥 Using {CONFIG['workers']} worker processes")

    uvicorn.run(
        app,
        host=CONFIG["host"],
        port=CONFIG["port"],
        workers=CONFIG["workers"]
    )

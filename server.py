from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request as StarletteRequest
from pydantic import BaseModel
from typing import List, Optional, Dict, Any, Union
import time
import uvicorn
import json
import urllib.parse

app = FastAPI(title = "Local Qwen API for Cursor (Agentic Mode)")

# NOTE: No API key authentication required - this is a local server
# All endpoints are open and work without any authentication

# Middleware to fix malformed URLs from Roo Code
class FixMalformedURLMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: StarletteRequest, call_next):
        # Check if path contains URL-encoded "API Key" or decoded version
        path = str(request.url.path)
        if "%20API%20Key" in path or " API Key" in path:
            # Rewrite the path to remove the malformed part
            fixed_path = path.replace("%20API%20Key", "").replace(" API Key", "")
            # Update the request scope
            request.scope["path"] = fixed_path
        return await call_next(request)

app.add_middleware(FixMalformedURLMiddleware)

# Enable CORS for Cursor - more permissive settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS", "PUT", "DELETE", "PATCH"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Global Model Variables
model = None
tokenizer = None

class Message(BaseModel):
    role: str
    content: Optional[Union[str, List[Dict[str, Any]]]] = None  # Can be string or list (multimodal)
    tool_calls: Optional[List[Dict[str, Any]]] = None
    tool_call_id: Optional[str] = None
    name: Optional[str] = None
    
    class Config:
        extra = "ignore"  # Ignore extra fields from Roo Code

class ToolFunction(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None
    
    class Config:
        extra = "ignore"

class Tool(BaseModel):
    type: Optional[str] = "function"
    function: Optional[ToolFunction] = None
    
    class Config:
        extra = "ignore"

class ChatRequest(BaseModel):
    messages: List[Message]
    model: Optional[str] = "qwen2.5-7b"
    max_tokens: Optional[int] = None
    temperature: Optional[float] = 0.7
    stream: Optional[bool] = False
    tools: Optional[List[Tool]] = None
    tool_choice: Optional[str] = None
    # Common OpenAI API fields that Roo Code might send
    max_completion_tokens: Optional[int] = None
    top_p: Optional[float] = None
    frequency_penalty: Optional[float] = None
    presence_penalty: Optional[float] = None
    stop: Optional[List[str]] = None
    n: Optional[int] = None
    
    class Config:
        extra = "ignore"  # Ignore extra fields from Roo Code


@app.on_event("startup")
async def load_model():
    """Load the model when server starts"""
    global model, tokenizer
    try:
        print("Loading Qwen Model for agentic mode...")
        from mlx_lm import load
        model, tokenizer = load('mlx-community/Qwen2.5-7B-Instruct-4bit')
        print("Model loaded! Function calling enabled")
    except ImportError:
        print("mlx-lm not installed. Run: pip install mlx-lm")
        raise
    except Exception as e:
        print(f"Error loading model : {e}")

def parse_function_calls(response_text: str, tools: Optional[List[Tool]] = None) -> List[Dict]:
    """Parse function calls from model response"""
    function_calls = []

    # Qwen models can output function calls in JSON format
    # Look for function call patterns in the response

    if tools and "<tool_call>" in response_text or "function_call" in response_text.lower():
        try:
            import re
            json_pattern = r'\{[^{}]*"function"[^{}]*\}'
            matches = re.findall(json_pattern, response_text, re.DOTALL)

            for match in matches:
                try:
                    func_call = json.loads(match)
                    if "function" in func_call:
                        function_calls.append({
                            "id": f"call_{int(time.time())}_{len(function_calls)}",
                            "type": "function",
                            "function": func_call["function"]
                        })
                except:
                    pass
        except:
            pass

    return function_calls


@app.options("/v1/chat/completions")
async def options_chat_completions():
    """Handle CORS preflight requests"""
    return {"status": "ok"}

@app.options("/v1/models")
async def options_models():
    """Handle CORS preflight requests for models"""
    return {"status": "ok"}

@app.options("/v1/models/{model_id}")
async def options_model(model_id: str):
    """Handle CORS preflight requests for specific model"""
    return {"status": "ok"}

@app.post("/v1/chat/completions/chat/completions")
async def chat_completions_double_path(request: Request):
    """Handle double path from Roo Code when Base URL includes /chat/completions"""
    return await chat_completions(request)

@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    """OpenAI compatible chat completions endpoint - Accepts any API key for compatibility"""
    # Log ALL requests immediately
    client_ip = request.client.host if request.client else "unknown"
    print(f"\n🔵 INCOMING REQUEST from {client_ip} at {time.strftime('%H:%M:%S')}")
    print(f"   Path: {request.url.path}")
    print(f"   Method: {request.method}")
    
    if model is None or tokenizer is None:
        print("❌ ERROR: Model not loaded")
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    # Log request details for debugging
    print(f"\n=== New Request ===")
    print(f"Client: {request.client.host if request.client else 'unknown'}")
    print(f"Path: {request.url.path}")
    auth_header = request.headers.get("Authorization", "")
    if auth_header:
        print(f"Authorization: {auth_header[:20]}...")
    print(f"Content-Type: {request.headers.get('Content-Type', 'not set')}")
    
    try:
        # Get raw body
        body = await request.json()
        
        # Log request body for debugging (truncated for large requests)
        body_str = json.dumps(body, indent=2)
        print(f"Request body (first 500 chars): {body_str[:500]}")
        print(f"Request body size: {len(body_str)} bytes")
        
        # Parse as ChatRequest with validation errors handled
        try:
            if "messages" in body and isinstance(body["messages"], list):
                body["messages"] = [Message(**msg) if isinstance(msg, dict) else msg for msg in body["messages"]]
            chat_request = ChatRequest(**body)
        except Exception as validation_error:
            # Log the validation error and request body for debugging
            print(f"Validation error: {validation_error}")
            print(f"Request body: {json.dumps(body, indent=2)[:2000]}")
            
            # Try to fix common issues
            # If messages is empty or invalid, return helpful error
            if "messages" not in body or not body.get("messages"):
                raise HTTPException(status_code=422, detail="messages field is required and must be a non-empty list")
            
            # Re-raise with better message
            raise HTTPException(status_code=422, detail=f"Request validation failed: {str(validation_error)}")
        
        request = chat_request
    except HTTPException:
        raise
    except Exception as e:
        print(f"Unexpected error parsing request: {e}")
        raise HTTPException(status_code=422, detail=f"Invalid request: {str(e)}")


    try:
        messages_dict = []
        for msg in request.messages:
            # Handle both dict and Message object cases
            if isinstance(msg, dict):
                msg_role = msg.get("role")
                msg_content = msg.get("content")
                msg_tool_calls = msg.get("tool_calls")
                msg_tool_call_id = msg.get("tool_call_id")
                msg_name = msg.get("name")
            else:
                # If msg is a Message object
                msg_role = msg.role
                msg_content = msg.content
                msg_tool_calls = msg.tool_calls
                msg_tool_call_id = msg.tool_call_id
                msg_name = msg.name
            
            # Always ensure content exists (tokenizer requires it)
            if msg_content:
                # Handle multimodal content (list format from Roo Code)
                if isinstance(msg_content, list):
                    # Extract text from content blocks
                    content_parts = []
                    for block in msg_content:
                        if isinstance(block, dict):
                            if block.get("type") == "text":
                                content_parts.append(block.get("text", ""))
                            elif "text" in block:
                                content_parts.append(block["text"])
                            elif "content" in block:
                                content_parts.append(str(block["content"]))
                    final_content = "\n".join(content_parts) if content_parts else ""
                else:
                    # Regular string content
                    final_content = str(msg_content) if msg_content else ""
            else:
                # If no content, use empty string (tokenizer requires content field)
                final_content = ""
            
            # Create message dict with required fields
            msg_dict = {
                "role": msg_role,
                "content": final_content
            }
            
            # Store additional fields separately (not for tokenizer)
            if msg_tool_calls:
                msg_dict["tool_calls"] = msg_tool_calls
            if msg_tool_call_id:
                msg_dict["tool_call_id"] = msg_tool_call_id
            if msg_name:
                msg_dict["name"] = msg_name
                
            messages_dict.append(msg_dict)

        # Add tools to the prompt if provided
        system_prompt = ""
        if request.tools:
            tools_json = json.dumps([tool.model_dump() if hasattr(tool, 'model_dump') else tool.dict() for tool in request.tools], indent = 2)
            system_prompt = f"""You are a helpful AI assistant with access to the following tools:
{tools_json}

When you need to use a tool, respond with a JSON object in this format:
{{"function": {{"name": "tool_name", "arguments": "{{...}}"}}}}

You can also respond normally with text if no tool is needed."""

            messages_dict.insert(0, {"role" : "system", "content": system_prompt})

        # Create clean messages list for tokenizer (only role and content)
        # The tokenizer's chat template expects simple dicts with role and content
        clean_messages = []
        for msg in messages_dict:
            clean_msg = {
                "role": msg.get("role"),
                "content": msg.get("content", "")  # Ensure content always exists
            }
            # Only add if role is valid
            if clean_msg["role"]:
                clean_messages.append(clean_msg)
        
        # Convert to prompt
        prompt = tokenizer.apply_chat_template(
            clean_messages,
            tokenize = False,
            add_generation_prompt = True
        )

        # Generate Response
        import asyncio
        loop = asyncio.get_event_loop()

        from mlx_lm import generate
        from mlx_lm.sample_utils import make_sampler
        
        # Create sampler with temperature
        sampler = make_sampler(temp=request.temperature)
        
        # Use max_tokens or max_completion_tokens, default to 2048
        # Handle case where Roo Code sends 0 (use default instead)
        max_tokens_value = request.max_tokens or request.max_completion_tokens
        if max_tokens_value is None or max_tokens_value <= 0:
            max_tokens_value = 2048
        
        response_text = await loop.run_in_executor(
            None,
            lambda: generate(
                model,
                tokenizer,
                prompt = prompt,
                max_tokens = max_tokens_value,
                sampler = sampler
            )
        )

        # Ensure response_text is not empty or None
        if response_text is None:
            response_text = ""
        if not response_text or not response_text.strip():
            response_text = "I'm ready to help."
        
        # Log for debugging
        print(f"Generated response_text length: {len(response_text) if response_text else 0}")
        print(f"Response_text preview: {str(response_text)[:200] if response_text else 'EMPTY'}")

        # Parse function calls if tools are provided
        function_calls = []
        if request.tools:
            function_calls = parse_function_calls(response_text, request.tools)

        # Build Response
        # Always include content, even if there are tool_calls (Cursor expects this)
        # Ensure content is a string, not None
        content_str = str(response_text) if response_text else "I'm ready to help."
        
        # Ensure content is never empty or None
        if not content_str or not content_str.strip():
            content_str = "I'm ready to help."
        
        message = {
            "role": "assistant",
            "content": content_str
        }
        
        # Add tool_calls if present
        if function_calls:
            message["tool_calls"] = function_calls
        
        # Ensure message always has content (required by Cursor)
        if "content" not in message or not message["content"]:
            message["content"] = "I'm ready to help."
        
        choice = {
            "index": 0,
            "message": message,
            "finish_reason": "tool_calls" if function_calls else "stop"
        }

        # Ensure model name is always a string
        model_name = str(request.model) if request.model else "qwen2.5-7b"
        
        # Build response matching OpenAI format exactly
        response = {
            "id": f"chatcmpl-{int(time.time() * 1000)}",  # Use milliseconds for more unique IDs
            "object": "chat.completion",
            "created": int(time.time()),
            "model": model_name,
            "choices": [choice],
            "usage": {
                "prompt_tokens": len(prompt.split()),
                "completion_tokens": len(response_text.split()),
                "total_tokens": len(prompt.split()) + len(response_text.split())
            },
            "system_fingerprint": None  # OpenAI includes this field
        }
        
        # Ensure all required fields are present and valid
        assert "choices" in response
        assert len(response["choices"]) > 0
        assert "message" in response["choices"][0]
        assert "content" in response["choices"][0]["message"]

        # Log response for debugging
        print(f"Returning response with {len(response['choices'])} choice(s)")
        print(f"Choice message content: {choice['message'].get('content', 'MISSING')[:100]}")
        print(f"Choice has tool_calls: {'tool_calls' in choice['message']}")
        
        # Validate response can be serialized
        try:
            response_json_str = json.dumps(response, ensure_ascii=False)
            print(f"=== Sending Response ===")
            print(f"Response ID: {response.get('id')}")
            print(f"Choices count: {len(response.get('choices', []))}")
            print(f"JSON length: {len(response_json_str)} chars")
            print(f"Has content: {'content' in response['choices'][0]['message']}")
            print(f"Content: {response['choices'][0]['message']['content'][:100]}")
            print(f"=======================\n")
        except Exception as json_error:
            print(f"CRITICAL: JSON validation failed: {json_error}")
            import traceback
            traceback.print_exc()
            raise HTTPException(status_code=500, detail=f"Response validation failed: {str(json_error)}")
        
        # Return dict directly - FastAPI will automatically serialize to JSON
        # This is the most reliable method and matches OpenAI's behavior
        return response


    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"\n=== EXCEPTION IN CHAT COMPLETIONS ===")
        print(f"Error: {str(e)}")
        print(f"Traceback:\n{error_trace}")
        print(f"=====================================\n")
        # Return proper error response
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "agentic_mode": True
    }

@app.get("/v1/models")
async def list_models():
    """List available models (OpenAI compatible)"""
    return {
        "object": "list",
        "data": [
            {
                "id": "qwen2.5-7b",
                "object": "model",
                "created": int(time.time()),
                "owned_by": "local",
                "permission": [],
                "root": "qwen2.5-7b",
                "parent": None
            }
        ]
    }

@app.get("/v1/models/{model_id}")
async def get_model(model_id: str, request: Request):
    """Get model information (OpenAI compatible)"""
    # Accept any API key for compatibility with Cursor
    auth_header = request.headers.get("Authorization", "")
    if auth_header:
        print(f"Get model endpoint - Authorization: {auth_header[:20]}...")
    if model_id == "qwen2.5-7b":
        return {
            "id": "qwen2.5-7b",
            "object": "model",
            "created": int(time.time()),
            "owned_by": "local",
            "permission": [],
            "root": "qwen2.5-7b",
            "parent": None
        }
    else:
        raise HTTPException(status_code=404, detail=f"Model {model_id} not found")


@app.get("/")
async def root():
    """Root endpoint with info"""
    return {
        "message": "Local LLM API for cursor - Agentic Mode",
        "status": "running",
        "features": ["chat", "function_calling", "tool_use"],
        "endpoints": {
            "chat": "/v1/chat/completions",
            "models": "/v1/models",
            "health": "/health"
        }
    }


if __name__ == "__main__":
    print("🚀 Starting Local LLM Server (Agentic Mode)...")
    print("📋 Configure Cursor:")
    print("   Base URL: http://localhost:8000/v1")
    print("   Model: qwen2.5-7b")
    print("   API Key: (leave empty)")
    print("   ✅ Function calling enabled")
    uvicorn.run(app, host="0.0.0.0", port=8000)
"""FastAPI backend for Sauron as a Service - TinyLlama chat model with llama.cpp."""
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from llama_cpp import Llama

from src.models import ChatRequest, ChatResponse, HealthResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_PATH = Path(__file__).parent.parent / "tinyllama-sauron.gguf"

_llm = None


def load_model():
    global _llm
    logger.info(f"Loading GGUF model from {MODEL_PATH}...")
    _llm = Llama(
        model_path=str(MODEL_PATH),
        n_ctx=2048,
        n_threads=4,
        verbose=False,
    )
    logger.info("Model loaded successfully!")


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_model()
    yield


app = FastAPI(
    title="Sauron as a Service",
    description="The Eye sees all.",
    lifespan=lifespan,
)


def format_chat_prompt(messages: list[dict]) -> str:
    """Format messages using TinyLlama chat template."""
    prompt = ""
    for msg in messages:
        role = msg["role"]
        content = msg["content"]
        if role == "system":
            prompt += f"<|system|>\n{content}</s>\n"
        elif role == "user":
            prompt += f"<|user|>\n{content}</s>\n"
        elif role == "assistant":
            prompt += f"<|assistant|>\n{content}</s>\n"
    prompt += "<|assistant|>\n"
    return prompt


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    if _llm is None:
        raise RuntimeError("Model not loaded")
    return HealthResponse(status="the_eye_is_watching")


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    messages = [{"role": m.role, "content": m.content} for m in request.messages]
    prompt = format_chat_prompt(messages)

    output = _llm(
        prompt,
        max_tokens=request.max_new_tokens,
        temperature=request.temperature,
        top_p=1.0,
        top_k=50,
        repeat_penalty=1.0,
        stop=["</s>", "<|user|>", "<|system|>"],
        echo=False,
    )

    response_text = output["choices"][0]["text"].strip()
    return ChatResponse(response=response_text)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)

"""Merge LoRA adapter into base model and save for GGUF conversion."""
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

BASE_MODEL = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
ADAPTER_PATH = Path(__file__).parent.parent / "tinyllama-saas"
OUTPUT_PATH = Path(__file__).parent.parent / "tinyllama-merged"

print(f"Loading base model: {BASE_MODEL}")
base_model = AutoModelForCausalLM.from_pretrained(
    BASE_MODEL,
    torch_dtype=torch.float16,
    low_cpu_mem_usage=True,
)

print(f"Loading tokenizer from: {ADAPTER_PATH}")
tokenizer = AutoTokenizer.from_pretrained(ADAPTER_PATH)

print(f"Loading LoRA adapter from: {ADAPTER_PATH}")
model = PeftModel.from_pretrained(base_model, ADAPTER_PATH)

print("Merging LoRA weights into base model...")
merged_model = model.merge_and_unload()

print(f"Saving merged model to: {OUTPUT_PATH}")
OUTPUT_PATH.mkdir(exist_ok=True)
merged_model.save_pretrained(OUTPUT_PATH)
tokenizer.save_pretrained(OUTPUT_PATH)

print("Done! Now convert to GGUF with llama.cpp")


#!/usr/bin/env python3
"""
Test T5 model translation directly
"""

import sys
sys.path.insert(0, '/Users/akashmaurya/Projects/t5-project')

from src.model.loader import load_model
from src.model.inference import generate_response

# Load model first
print("Loading model...")
model, tokenizer, model_type = load_model()
print(f"Model loaded: {model_type}\n")

# Test translation prompt
prompt = "translate English to Hindi: I have a headache"
print(f"Prompt: {prompt}")
print("Generating response...\n")

result = generate_response(
    query=prompt,
    max_input_length=512,
    max_output_length=200,
    temperature=0.3,
    num_beams=1
)

print(f"Full result: {result}\n")
print(f"Response text: {result.get('response', '')}\n")
print(f"Generation time: {result.get('generation_time_ms', 0)}ms")

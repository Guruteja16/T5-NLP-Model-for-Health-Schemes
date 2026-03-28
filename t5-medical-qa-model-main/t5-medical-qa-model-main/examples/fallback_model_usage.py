"""
Example usage of the fallback T5 model.

This script demonstrates how to use the fallback model in production code.
Use this as reference for integrating the model into FastAPI backend.
"""

import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import time

def load_fallback_model():
    """Load the fallback model from disk."""
    model_path = "model/fallback-t5"
    print(f"Loading fallback model from {model_path}...")
    
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_path)
    model.eval()  # Set to inference mode
    
    print("✅ Fallback model loaded successfully")
    return tokenizer, model

def generate_health_advice(query: str, tokenizer, model) -> dict:
    """
    Generate health advice using the fallback model.
    
    Args:
        query: User's health question
        tokenizer: Model tokenizer
        model: T5 model
        
    Returns:
        Dict with response and metadata
    """
    # Prepare input in T5 format
    input_text = f"question: {query}"
    inputs = tokenizer(
        input_text,
        return_tensors="pt",
        max_length=512,
        truncation=True
    )
    
    # Measure inference time
    start_time = time.time()
    
    # Generate response
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_length=200,
            num_beams=1,  # Greedy decoding (fast)
            do_sample=False,
        )
    
    inference_time = time.time() - start_time
    
    # Decode response
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    
    # CRITICAL: Add medical disclaimer
    disclaimer = (
        "\n\n⚠️ **Medical Disclaimer**: This is AI-generated educational content, "
        "not professional medical advice. Always consult a qualified healthcare "
        "provider for medical concerns, diagnosis, or treatment. "
        "In emergencies, call 102 (Ambulance) or 108 (Emergency)."
    )
    
    full_response = response + disclaimer
    
    return {
        "query": query,
        "response": full_response,
        "inference_time": round(inference_time, 3),
        "model_type": "fallback",
        "model_name": "google/flan-t5-small",
    }

def main():
    """Example usage demonstration."""
    print("\n" + "="*60)
    print("Fallback Model Usage Example")
    print("="*60 + "\n")
    
    # Load model once (do this at application startup)
    tokenizer, model = load_fallback_model()
    
    # Example queries
    example_queries = [
        "I have fever and cough. What should I do?",
        "What are the symptoms of dehydration?",
        "How can I improve my sleep quality?",
    ]
    
    print("\n" + "="*60)
    print("Testing with Example Queries")
    print("="*60 + "\n")
    
    for i, query in enumerate(example_queries, 1):
        print(f"Query {i}: {query}")
        print("-" * 60)
        
        result = generate_health_advice(query, tokenizer, model)
        
        print(f"Response: {result['response']}")
        print(f"Inference Time: {result['inference_time']}s")
        print(f"Model Type: {result['model_type']}")
        print("=" * 60 + "\n")
    
    print("\n✅ Example usage complete!")
    print("\nNote: This fallback model provides basic responses.")
    print("For better quality, use the fine-tuned model after training.")

if __name__ == "__main__":
    main()

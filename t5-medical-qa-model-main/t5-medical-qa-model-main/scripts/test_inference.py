#!/usr/bin/env python3
"""
Test model inference on laptop CPU - TASK-039
Tests that the fine-tuned model can generate responses in <3 seconds.

Usage:
    python scripts/test_inference.py --model model/health-t5-final
    python scripts/test_inference.py --model model/flan-t5-small  # Test with base model
"""

import argparse
import time
from pathlib import Path
from typing import List, Tuple

def test_model_inference(
    model_path: str,
    test_queries: List[str] = None,
    max_length: int = 200,
    num_runs: int = 3
) -> List[Tuple[str, str, float]]:
    """
    Test model inference performance on laptop CPU.
    
    Args:
        model_path: Path to model directory
        test_queries: List of health queries to test (defaults to standard queries)
        max_length: Maximum response length
        num_runs: Number of times to run each query (for averaging)
        
    Returns:
        List of tuples: (query, response, inference_time_seconds)
    """
    from transformers import T5ForConditionalGeneration, T5Tokenizer
    import torch
    
    # Default test queries if none provided
    if test_queries is None:
        test_queries = [
            "I have fever and headache",
            "What should I do for cough?",
            "I feel dizzy and nauseous",
            "How to treat cold symptoms?",
            "I have chest pain"  # Emergency case
        ]
    
    print(f"🔧 Loading model from: {model_path}")
    load_start = time.time()
    
    # Load model and tokenizer
    model = T5ForConditionalGeneration.from_pretrained(model_path)
    tokenizer = T5Tokenizer.from_pretrained(model_path)
    model.eval()  # Set to evaluation mode
    
    load_time = time.time() - load_start
    print(f"✅ Model loaded in {load_time:.2f} seconds")
    print()
    
    # Check if GPU is available (likely not on laptop)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"🖥️  Running on: {device}")
    model.to(device)
    print()
    
    results = []
    
    # Test each query
    for query in test_queries:
        print(f"🧪 Testing: '{query}'")
        
        # Format query for T5
        input_text = f"question: {query}"
        
        # Run multiple times to get average
        times = []
        responses = []
        
        for i in range(num_runs):
            start = time.time()
            
            # Tokenize
            inputs = tokenizer(
                input_text,
                return_tensors="pt",
                max_length=512,
                truncation=True
            ).to(device)
            
            # Generate response
            with torch.no_grad():  # Disable gradient computation for inference
                outputs = model.generate(
                    **inputs,
                    max_length=max_length,
                    num_beams=1,  # Greedy decoding (faster)
                    do_sample=False,
                    early_stopping=True
                )
            
            # Decode response
            response = tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            elapsed = time.time() - start
            times.append(elapsed)
            responses.append(response)
            
            if i == 0:  # Print first response
                print(f"  Response: {response[:100]}{'...' if len(response) > 100 else ''}")
        
        avg_time = sum(times) / len(times)
        min_time = min(times)
        max_time = max(times)
        
        print(f"  ⏱️  Inference time: avg={avg_time:.3f}s, min={min_time:.3f}s, max={max_time:.3f}s")
        
        # Check if meets <3s target
        if avg_time < 3.0:
            print(f"  ✅ PASS: Under 3 second target")
        else:
            print(f"  ⚠️  SLOW: Exceeds 3 second target")
        
        print()
        
        results.append((query, responses[0], avg_time))
    
    return results


def print_summary(results: List[Tuple[str, str, float]]):
    """Print summary statistics of inference tests."""
    times = [t for _, _, t in results]
    
    print("=" * 80)
    print("📊 INFERENCE TEST SUMMARY")
    print("=" * 80)
    print()
    print(f"Total queries tested: {len(results)}")
    print(f"Average inference time: {sum(times) / len(times):.3f}s")
    print(f"Fastest inference: {min(times):.3f}s")
    print(f"Slowest inference: {max(times):.3f}s")
    print()
    
    # Check acceptance criteria (TASK-039)
    passed = sum(1 for t in times if t < 3.0)
    pass_rate = (passed / len(times)) * 100
    
    print(f"Queries under 3s target: {passed}/{len(results)} ({pass_rate:.0f}%)")
    print()
    
    if all(t < 3.0 for t in times):
        print("✅ TASK-039 ACCEPTANCE CRITERIA MET")
        print("   All queries generate responses in <3 seconds on laptop CPU")
    elif pass_rate >= 90:
        print("⚠️  TASK-039 MOSTLY MET")
        print(f"   {pass_rate:.0f}% of queries under 3s target (90%+ acceptable)")
    else:
        print("❌ TASK-039 NOT MET")
        print("   Model inference too slow - consider quantization (TASK-040)")
    
    print()


def main():
    parser = argparse.ArgumentParser(
        description="Test model inference on laptop CPU (TASK-039)"
    )
    parser.add_argument(
        "--model",
        type=str,
        default="model/health-t5-final",
        help="Path to model directory (default: model/health-t5-final)"
    )
    parser.add_argument(
        "--queries",
        type=str,
        nargs="+",
        help="Custom test queries (default: predefined health queries)"
    )
    parser.add_argument(
        "--max-length",
        type=int,
        default=200,
        help="Maximum response length (default: 200)"
    )
    parser.add_argument(
        "--runs",
        type=int,
        default=3,
        help="Number of runs per query for averaging (default: 3)"
    )
    
    args = parser.parse_args()
    
    # Check if model exists
    if not Path(args.model).exists():
        print(f"❌ Error: Model not found at {args.model}")
        print("\nOptions:")
        print("  1. Run TASK-038 first: python scripts/download_trained_model.py")
        print("  2. Test with base model: --model model/flan-t5-small")
        print("  3. Use fallback model: --model model/fallback-t5")
        exit(1)
    
    # Run inference tests
    results = test_model_inference(
        model_path=args.model,
        test_queries=args.queries,
        max_length=args.max_length,
        num_runs=args.runs
    )
    
    # Print summary
    print_summary(results)


if __name__ == "__main__":
    main()

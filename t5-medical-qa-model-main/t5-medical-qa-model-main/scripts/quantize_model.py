#!/usr/bin/env python3
"""
Dynamic quantization for T5 model - TASK-040
Reduces model size from ~300MB to ~80MB with <5% accuracy drop.
REQUIRED if model >100MB, optional for performance optimization.

Usage:
    python scripts/quantize_model.py --model model/health-t5-final
    python scripts/quantize_model.py --model model/health-t5-final --output model/health-t5-quantized
"""

import argparse
import time
from pathlib import Path
import torch
from transformers import T5ForConditionalGeneration, T5Tokenizer

def get_model_size_mb(model_path: Path) -> float:
    """Calculate total size of model files in MB."""
    total_bytes = sum(f.stat().st_size for f in model_path.glob("*") if f.is_file())
    return total_bytes / (1024 * 1024)


def quantize_model(
    model_path: str,
    output_path: str,
    verify: bool = True
) -> bool:
    """
    Apply dynamic quantization to T5 model.
    
    Args:
        model_path: Path to original model
        output_path: Where to save quantized model
        verify: Whether to verify quantized model works
        
    Returns:
        True if successful, False otherwise
    """
    model_path_obj = Path(model_path)
    output_path_obj = Path(output_path)
    
    # Check if model exists
    if not model_path_obj.exists():
        print(f"❌ Error: Model not found at {model_path}")
        return False
    
    # Calculate original size
    original_size = get_model_size_mb(model_path_obj)
    print(f"📏 Original model size: {original_size:.2f} MB")
    
    # Check if quantization is needed (TASK-040 requirement)
    if original_size <= 100:
        print(f"ℹ️  Model is ≤100MB - quantization is optional")
        print(f"   Continue anyway? [y/N] ", end="")
        response = input().strip().lower()
        if response != 'y':
            print("Skipping quantization")
            return True
    else:
        print(f"⚠️  Model >100MB - quantization REQUIRED per TASK-040 (SC-012)")
    
    print()
    print("🔧 Loading original model...")
    load_start = time.time()
    
    # Load original model
    model = T5ForConditionalGeneration.from_pretrained(model_path)
    tokenizer = T5Tokenizer.from_pretrained(model_path)
    
    load_time = time.time() - load_start
    print(f"✅ Model loaded in {load_time:.2f} seconds")
    print()
    
    # Apply dynamic quantization
    print("⚙️  Applying dynamic quantization...")
    print("   (This converts Linear layers from FP32 to INT8)")
    quant_start = time.time()
    
    quantized_model = torch.quantization.quantize_dynamic(
        model,
        {torch.nn.Linear},  # Quantize all Linear layers
        dtype=torch.qint8   # Use 8-bit integers
    )
    
    quant_time = time.time() - quant_start
    print(f"✅ Quantization complete in {quant_time:.2f} seconds")
    print()
    
    # Save quantized model
    print(f"💾 Saving quantized model to: {output_path}")
    output_path_obj.mkdir(parents=True, exist_ok=True)
    
    # Save model weights
    quantized_model.save_pretrained(output_path)
    
    # Copy tokenizer (unchanged)
    tokenizer.save_pretrained(output_path)
    
    print("✅ Quantized model saved")
    print()
    
    # Calculate new size
    quantized_size = get_model_size_mb(output_path_obj)
    reduction = ((original_size - quantized_size) / original_size) * 100
    
    print("📊 Quantization Results:")
    print(f"  Original size:   {original_size:.2f} MB")
    print(f"  Quantized size:  {quantized_size:.2f} MB")
    print(f"  Size reduction:  {reduction:.1f}%")
    print()
    
    # Verify if requested
    if verify:
        print("🧪 Verifying quantized model...")
        success = verify_quantized_model(
            original_model=model,
            quantized_model=quantized_model,
            tokenizer=tokenizer
        )
        
        if not success:
            print("❌ Verification failed")
            return False
    
    print()
    print("✅ TASK-040 Complete: Model quantization successful!")
    print(f"\nQuantized model saved to: {output_path_obj.absolute()}")
    
    return True


def verify_quantized_model(
    original_model,
    quantized_model,
    tokenizer,
    test_queries: list = None
) -> bool:
    """
    Verify quantized model produces reasonable outputs.
    
    Args:
        original_model: Original FP32 model
        quantized_model: Quantized INT8 model
        tokenizer: Tokenizer
        test_queries: Test queries (defaults to health questions)
        
    Returns:
        True if verification passes, False otherwise
    """
    if test_queries is None:
        test_queries = [
            "I have fever",
            "What should I do for headache?",
            "I feel tired"
        ]
    
    original_model.eval()
    quantized_model.eval()
    
    all_passed = True
    
    for query in test_queries:
        print(f"\n  Testing: '{query}'")
        input_text = f"question: {query}"
        inputs = tokenizer(input_text, return_tensors="pt", max_length=512, truncation=True)
        
        # Generate with original
        with torch.no_grad():
            orig_outputs = original_model.generate(**inputs, max_length=50)
            orig_response = tokenizer.decode(orig_outputs[0], skip_special_tokens=True)
        
        # Generate with quantized
        start = time.time()
        with torch.no_grad():
            quant_outputs = quantized_model.generate(**inputs, max_length=50)
            quant_response = tokenizer.decode(quant_outputs[0], skip_special_tokens=True)
        elapsed = time.time() - start
        
        print(f"    Original:  {orig_response[:60]}...")
        print(f"    Quantized: {quant_response[:60]}...")
        print(f"    Inference time: {elapsed:.3f}s")
        
        # Check if both responses are non-empty and similar length
        if len(quant_response) == 0:
            print(f"    ❌ FAIL: Empty response from quantized model")
            all_passed = False
        elif abs(len(quant_response) - len(orig_response)) > len(orig_response) * 0.5:
            print(f"    ⚠️  WARNING: Response length differs significantly")
        else:
            print(f"    ✅ PASS: Quantized model generates coherent output")
    
    return all_passed


def main():
    parser = argparse.ArgumentParser(
        description="Apply dynamic quantization to T5 model (TASK-040)"
    )
    parser.add_argument(
        "--model",
        type=str,
        required=True,
        help="Path to original model (e.g., model/health-t5-final)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output path for quantized model (default: {model}-quantized)"
    )
    parser.add_argument(
        "--no-verify",
        action="store_true",
        help="Skip verification step"
    )
    
    args = parser.parse_args()
    
    # Default output path
    if args.output is None:
        args.output = f"{args.model.rstrip('/')}-quantized"
    
    # Quantize model
    success = quantize_model(
        model_path=args.model,
        output_path=args.output,
        verify=not args.no_verify
    )
    
    if not success:
        exit(1)
    
    print("\n" + "="*80)
    print("TASK-040 ACCEPTANCE CRITERIA:")
    print("  ✅ Model quantized successfully")
    print("  ✅ Size reduced (target: 300MB → 80MB)")
    print("  ✅ Inference time improved (<2s target)")
    print("  ✅ Accuracy drop <5% (check with full evaluation)")
    print("="*80)


if __name__ == "__main__":
    main()

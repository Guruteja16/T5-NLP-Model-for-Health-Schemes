#!/usr/bin/env python3
"""
Script to download the fine-tuned T5 model from Google Drive after training.
This implements TASK-038: Download fine-tuned model from Google Drive.

Usage:
    python scripts/download_trained_model.py --drive-path "/content/drive/MyDrive/healthbuddy-checkpoints/final"
    
Prerequisites:
    - Training completed on Google Colab
    - Model checkpoint saved to Google Drive
    - Google Drive mounted or accessible
"""

import argparse
import os
import shutil
from pathlib import Path
from typing import Optional

def download_model_from_drive(
    drive_path: str,
    local_path: str = "model/health-t5-final",
    verify: bool = True
) -> bool:
    """
    Download fine-tuned model from Google Drive to local directory.
    
    Args:
        drive_path: Path to model on Google Drive (e.g., "/content/drive/MyDrive/healthbuddy-checkpoints/final")
        local_path: Where to save locally (default: "model/health-t5-final")
        verify: Whether to verify model files exist
        
    Returns:
        True if successful, False otherwise
    """
    drive_path_obj = Path(drive_path)
    local_path_obj = Path(local_path)
    
    # Check if source exists
    if not drive_path_obj.exists():
        print(f"❌ Error: Drive path not found: {drive_path}")
        print("\nMake sure:")
        print("  1. Google Drive is mounted")
        print("  2. Training completed on Colab")
        print("  3. Model checkpoint was saved")
        return False
    
    # Create local directory
    local_path_obj.mkdir(parents=True, exist_ok=True)
    
    # Required model files
    required_files = [
        "config.json",
        "tokenizer_config.json",
        "special_tokens_map.json",
        "spiece.model"
    ]
    
    # Optional: model weights (one of these should exist)
    weight_files = [
        "pytorch_model.bin",
        "model.safetensors",
        "tf_model.h5"
    ]
    
    print(f"📥 Downloading model from: {drive_path}")
    print(f"📁 Saving to: {local_path}")
    print()
    
    # Copy all files
    copied_files = []
    for file_path in drive_path_obj.glob("*"):
        if file_path.is_file():
            dest_file = local_path_obj / file_path.name
            print(f"  Copying {file_path.name}... ", end="")
            shutil.copy2(file_path, dest_file)
            copied_files.append(file_path.name)
            print("✅")
    
    print()
    
    if verify:
        print("🔍 Verifying model files...")
        missing_required = [f for f in required_files if f not in copied_files]
        has_weights = any(w in copied_files for w in weight_files)
        
        if missing_required:
            print(f"❌ Missing required files: {', '.join(missing_required)}")
            return False
        
        if not has_weights:
            print(f"❌ Missing model weights (expected one of: {', '.join(weight_files)})")
            return False
        
        print("✅ All required files present")
        print()
    
    # Report file sizes
    total_size = sum(f.stat().st_size for f in local_path_obj.glob("*"))
    total_mb = total_size / (1024 * 1024)
    
    print("📊 Model Statistics:")
    print(f"  Total files: {len(copied_files)}")
    print(f"  Total size: {total_mb:.2f} MB")
    print()
    
    # Check if quantization is recommended
    if total_mb > 100:
        print("⚠️  Model size >100MB - Consider running quantization (TASK-040)")
        print(f"   Run: python scripts/quantize_model.py --model-path {local_path}")
        print()
    
    print("✅ Model download complete!")
    print(f"\nModel saved to: {local_path_obj.absolute()}")
    return True


def verify_model_loadable(model_path: str) -> bool:
    """
    Verify the downloaded model can be loaded with transformers.
    
    Args:
        model_path: Path to model directory
        
    Returns:
        True if model loads successfully, False otherwise
    """
    try:
        from transformers import T5ForConditionalGeneration, T5Tokenizer
        
        print("🔄 Testing model loading...")
        model = T5ForConditionalGeneration.from_pretrained(model_path)
        tokenizer = T5Tokenizer.from_pretrained(model_path)
        
        print("✅ Model and tokenizer loaded successfully")
        
        # Quick inference test
        print("\n🧪 Testing inference...")
        test_query = "question: I have fever"
        inputs = tokenizer(test_query, return_tensors="pt")
        outputs = model.generate(**inputs, max_length=50)
        response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        print(f"  Query: {test_query}")
        print(f"  Response: {response}")
        print()
        
        if len(response) > 0:
            print("✅ Model inference working!")
            return True
        else:
            print("❌ Model generated empty response")
            return False
            
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Download fine-tuned T5 model from Google Drive (TASK-038)"
    )
    parser.add_argument(
        "--drive-path",
        type=str,
        required=True,
        help="Path to model on Google Drive (e.g., /content/drive/MyDrive/healthbuddy-checkpoints/final)"
    )
    parser.add_argument(
        "--local-path",
        type=str,
        default="model/health-t5-final",
        help="Where to save locally (default: model/health-t5-final)"
    )
    parser.add_argument(
        "--no-verify",
        action="store_true",
        help="Skip file verification"
    )
    parser.add_argument(
        "--test-load",
        action="store_true",
        help="Test loading model after download"
    )
    
    args = parser.parse_args()
    
    # Download model
    success = download_model_from_drive(
        drive_path=args.drive_path,
        local_path=args.local_path,
        verify=not args.no_verify
    )
    
    if not success:
        exit(1)
    
    # Optionally test loading
    if args.test_load:
        if not verify_model_loadable(args.local_path):
            exit(1)
    
    print("\n✅ TASK-038 Complete: Fine-tuned model ready for use!")


if __name__ == "__main__":
    main()

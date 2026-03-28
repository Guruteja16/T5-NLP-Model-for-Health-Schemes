#!/usr/bin/env python3
"""
Comprehensive Package Installation and Compatibility Verification for Google Colab

This script verifies that all critical packages are installed correctly and compatible
with each other, specifically for Python 3.12 and Google Colab environment.

Usage:
    python verify_colab_installation.py

Exit Codes:
    0 - All checks passed
    1 - One or more checks failed
"""

import sys
import importlib
import platform
from typing import Dict, List, Tuple, Any
from pathlib import Path


def check_python_version() -> Tuple[bool, str, str]:
    """
    Check if Python version is 3.12.x
    
    Returns:
        Tuple of (success, version, message)
    """
    version = platform.python_version()
    major, minor = sys.version_info.major, sys.version_info.minor
    
    if major == 3 and minor == 12:
        return True, version, "✓ Python 3.12 detected"
    else:
        return False, version, f"✗ Python {major}.{minor} detected (requires 3.12)"


def import_and_get_version(package_name: str, import_name: str = None) -> Tuple[bool, str, str]:
    """
    Import a package and get its version.
    
    Args:
        package_name: Display name of the package
        import_name: Actual import name (if different from package_name)
    
    Returns:
        Tuple of (success, version, message)
    """
    if import_name is None:
        import_name = package_name.lower().replace("-", "_")
    
    try:
        module = importlib.import_module(import_name)
        
        # Try different version attributes
        version = None
        for attr in ['__version__', 'VERSION', 'version']:
            if hasattr(module, attr):
                version = getattr(module, attr)
                if isinstance(version, tuple):
                    version = '.'.join(map(str, version))
                break
        
        if version is None:
            version = "unknown"
        
        return True, str(version), f"✓ {package_name}"
    
    except ImportError as e:
        return False, "not installed", f"✗ {package_name}: {str(e)}"
    except Exception as e:
        return False, "error", f"✗ {package_name}: {str(e)}"


def check_numpy_compatibility() -> Tuple[bool, str]:
    """
    Check that NumPy version is < 2.0 for binary compatibility.
    
    Returns:
        Tuple of (success, message)
    """
    try:
        import numpy as np
        version = np.__version__
        major_version = int(version.split('.')[0])
        
        if major_version < 2:
            return True, f"✓ NumPy {version} (< 2.0, binary compatible)"
        else:
            return False, f"✗ NumPy {version} (>= 2.0, binary incompatible!)"
    
    except ImportError:
        return False, "✗ NumPy not installed"
    except Exception as e:
        return False, f"✗ NumPy check failed: {str(e)}"


def check_sklearn_compatibility() -> Tuple[bool, str]:
    """
    Check scikit-learn binary compatibility with NumPy.
    
    Returns:
        Tuple of (success, message)
    """
    try:
        import sklearn
        import numpy as np
        
        # Try to use a basic sklearn function
        from sklearn.model_selection import train_test_split
        X = [[1, 2], [3, 4], [5, 6], [7, 8]]
        y = [0, 1, 0, 1]
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.5, random_state=42)
        
        return True, f"✓ scikit-learn binary compatible with NumPy"
    
    except ImportError:
        return False, "✗ scikit-learn not installed"
    except Exception as e:
        return False, f"✗ scikit-learn binary incompatible: {str(e)}"


def check_opencv_compatibility() -> Tuple[bool, str]:
    """
    Check OpenCV compatibility (if installed).
    
    Returns:
        Tuple of (success, message)
    """
    try:
        import cv2
        import numpy as np
        
        # Try to create a simple image
        img = np.zeros((100, 100, 3), dtype=np.uint8)
        result = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        return True, f"✓ OpenCV binary compatible with NumPy"
    
    except ImportError:
        return True, "⊘ OpenCV not installed (optional)"
    except Exception as e:
        return False, f"✗ OpenCV binary incompatible: {str(e)}"


def check_huggingface_hub_version() -> Tuple[bool, str]:
    """
    Check that huggingface-hub version is < 1.0.
    
    Returns:
        Tuple of (success, message)
    """
    try:
        import huggingface_hub
        version = huggingface_hub.__version__
        major_version = int(version.split('.')[0])
        
        if major_version < 1:
            return True, f"✓ huggingface-hub {version} (< 1.0, compatible)"
        else:
            return False, f"✗ huggingface-hub {version} (>= 1.0, may have breaking changes!)"
    
    except ImportError:
        return False, "✗ huggingface-hub not installed"
    except Exception as e:
        return False, f"✗ huggingface-hub check failed: {str(e)}"


def test_transformers_model_load() -> Tuple[bool, str]:
    """
    Test loading a simple transformers model.
    
    Returns:
        Tuple of (success, message)
    """
    try:
        from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
        
        # Use a very small model for quick testing
        model_name = "google/flan-t5-small"
        
        # Load tokenizer
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        
        # Load model (on CPU to avoid CUDA issues)
        model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        
        # Test a simple inference
        input_text = "translate English to French: Hello"
        input_ids = tokenizer(input_text, return_tensors="pt").input_ids
        outputs = model.generate(input_ids, max_length=10)
        result = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        return True, f"✓ Transformers model load successful (output: '{result}')"
    
    except ImportError as e:
        return False, f"✗ Transformers import failed: {str(e)}"
    except Exception as e:
        return False, f"✗ Model load failed: {str(e)}"


def check_torch_cuda() -> Tuple[bool, str]:
    """
    Check PyTorch CUDA availability.
    
    Returns:
        Tuple of (success, message)
    """
    try:
        import torch
        
        if torch.cuda.is_available():
            cuda_version = torch.version.cuda
            device_count = torch.cuda.device_count()
            device_name = torch.cuda.get_device_name(0) if device_count > 0 else "N/A"
            return True, f"✓ CUDA available: {device_count} device(s), {device_name}, CUDA {cuda_version}"
        else:
            return True, "⊘ CUDA not available (CPU mode)"
    
    except ImportError:
        return False, "✗ PyTorch not installed"
    except Exception as e:
        return False, f"✗ CUDA check failed: {str(e)}"


def main():
    """Main verification function."""
    
    print("=" * 80)
    print("GOOGLE COLAB PACKAGE INSTALLATION & COMPATIBILITY VERIFICATION")
    print("=" * 80)
    print()
    
    # Track overall success
    all_checks_passed = True
    
    # 1. Check Python version
    print("1. PYTHON VERSION CHECK")
    print("-" * 80)
    py_success, py_version, py_message = check_python_version()
    print(f"   {py_message}")
    print(f"   Version: {py_version}")
    print()
    all_checks_passed = all_checks_passed and py_success
    
    # 2. Import critical packages
    print("2. CRITICAL PACKAGE IMPORTS & VERSIONS")
    print("-" * 80)
    
    critical_packages = [
        ("torch", "torch"),
        ("torchvision", "torchvision"),
        ("transformers", "transformers"),
        ("huggingface-hub", "huggingface_hub"),
        ("datasets", "datasets"),
        ("tokenizers", "tokenizers"),
        ("accelerate", "accelerate"),
        ("safetensors", "safetensors"),
        ("numpy", "numpy"),
        ("pandas", "pandas"),
        ("scipy", "scipy"),
        ("scikit-learn", "sklearn"),
        ("evaluate", "evaluate"),
        ("nltk", "nltk"),
        ("rouge-score", "rouge_score"),
        ("sacrebleu", "sacrebleu"),
        ("requests", "requests"),
        ("pyarrow", "pyarrow"),
        ("pyyaml", "yaml"),
        ("tqdm", "tqdm"),
        ("pillow", "PIL"),
        ("IPython", "IPython"),
    ]
    
    package_results = []
    for package_name, import_name in critical_packages:
        success, version, message = import_and_get_version(package_name, import_name)
        package_results.append((package_name, success, version, message))
        all_checks_passed = all_checks_passed and success
    
    # Try to use rich for nice table display
    try:
        from rich.console import Console
        from rich.table import Table
        
        console = Console()
        
        table = Table(title="Package Versions", show_header=True, header_style="bold magenta")
        table.add_column("Package", style="cyan", width=20)
        table.add_column("Status", width=10)
        table.add_column("Version", style="yellow", width=15)
        
        for package_name, success, version, message in package_results:
            status = "✓ OK" if success else "✗ FAIL"
            status_style = "green" if success else "red"
            table.add_row(
                package_name,
                f"[{status_style}]{status}[/{status_style}]",
                version
            )
        
        console.print(table)
        print()
    
    except ImportError:
        # Fallback to simple text output
        print(f"   {'Package':<20} {'Status':<10} {'Version':<15}")
        print(f"   {'-'*20} {'-'*10} {'-'*15}")
        for package_name, success, version, message in package_results:
            status = "✓ OK" if success else "✗ FAIL"
            print(f"   {package_name:<20} {status:<10} {version:<15}")
        print()
    
    # 3. Check NumPy compatibility
    print("3. NUMPY BINARY COMPATIBILITY CHECK")
    print("-" * 80)
    numpy_success, numpy_message = check_numpy_compatibility()
    print(f"   {numpy_message}")
    print()
    all_checks_passed = all_checks_passed and numpy_success
    
    # 4. Check scikit-learn compatibility
    print("4. SCIKIT-LEARN BINARY COMPATIBILITY CHECK")
    print("-" * 80)
    sklearn_success, sklearn_message = check_sklearn_compatibility()
    print(f"   {sklearn_message}")
    print()
    all_checks_passed = all_checks_passed and sklearn_success
    
    # 5. Check OpenCV compatibility (optional)
    print("5. OPENCV BINARY COMPATIBILITY CHECK (OPTIONAL)")
    print("-" * 80)
    opencv_success, opencv_message = check_opencv_compatibility()
    print(f"   {opencv_message}")
    print()
    # Don't fail overall if OpenCV is just not installed
    if not opencv_message.startswith("⊘"):
        all_checks_passed = all_checks_passed and opencv_success
    
    # 6. Check HuggingFace Hub version
    print("6. HUGGINGFACE HUB VERSION CHECK")
    print("-" * 80)
    hf_success, hf_message = check_huggingface_hub_version()
    print(f"   {hf_message}")
    print()
    all_checks_passed = all_checks_passed and hf_success
    
    # 7. Check PyTorch CUDA
    print("7. PYTORCH CUDA CHECK")
    print("-" * 80)
    cuda_success, cuda_message = check_torch_cuda()
    print(f"   {cuda_message}")
    print()
    # Don't fail overall if CUDA is not available (CPU mode is OK)
    
    # 8. Test transformers model load
    print("8. TRANSFORMERS MODEL LOAD TEST")
    print("-" * 80)
    print("   Testing: Loading google/flan-t5-small model...")
    model_success, model_message = test_transformers_model_load()
    print(f"   {model_message}")
    print()
    all_checks_passed = all_checks_passed and model_success
    
    # Final summary
    print("=" * 80)
    if all_checks_passed:
        print("✓ ALL CHECKS PASSED - Environment is ready for use!")
        print("=" * 80)
        return 0
    else:
        print("✗ SOME CHECKS FAILED - Please review errors above")
        print("=" * 80)
        return 1


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\nVerification interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

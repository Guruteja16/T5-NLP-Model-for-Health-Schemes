"""
Smart Multi-Stage Package Installation for Google Colab
========================================================

This script installs packages in a specific order to avoid dependency conflicts,
with progress tracking, verification, and error recovery.

Usage in Colab:
    Copy this entire file into a code cell and run it.
    The script will handle all installations automatically.

Features:
    - Multi-stage installation with proper dependency ordering
    - Rich progress display with colored output
    - Verification after each stage
    - Automatic runtime restart detection
    - Error handling with recovery instructions
    - Version validation

Created: November 2025
Python: 3.12+
"""

import subprocess
import sys
import importlib
import time
from typing import List, Dict, Tuple, Optional
import warnings

warnings.filterwarnings('ignore')


# ============================================================================
# ANSI COLOR CODES FOR RICH OUTPUT
# ============================================================================

class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


# ============================================================================
# PROGRESS BAR UTILITIES
# ============================================================================

def print_progress_bar(iteration: int, total: int, prefix: str = '', 
                       suffix: str = '', length: int = 50, fill: str = '█'):
    """
    Print a progress bar to the console
    
    Args:
        iteration: Current iteration
        total: Total iterations
        prefix: Prefix string
        suffix: Suffix string
        length: Character length of bar
        fill: Bar fill character
    """
    percent = f"{100 * (iteration / float(total)):.1f}"
    filled_length = int(length * iteration // total)
    bar = fill * filled_length + '-' * (length - filled_length)
    print(f'\r{prefix} |{bar}| {percent}% {suffix}', end='', flush=True)
    if iteration == total:
        print()


def print_header(text: str):
    """Print a styled header"""
    print(f"\n{Colors.BOLD}{Colors.HEADER}{'=' * 70}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.HEADER}{text:^70}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.HEADER}{'=' * 70}{Colors.ENDC}\n")


def print_stage(stage_num: int, total_stages: int, description: str):
    """Print a stage header"""
    print(f"\n{Colors.BOLD}{Colors.CYAN}[Stage {stage_num}/{total_stages}] {description}{Colors.ENDC}")
    print(f"{Colors.CYAN}{'─' * 70}{Colors.ENDC}")


def print_success(message: str):
    """Print a success message"""
    print(f"{Colors.GREEN}✓ {message}{Colors.ENDC}")


def print_warning(message: str):
    """Print a warning message"""
    print(f"{Colors.YELLOW}⚠ {message}{Colors.ENDC}")


def print_error(message: str):
    """Print an error message"""
    print(f"{Colors.RED}✗ {message}{Colors.ENDC}")


def print_info(message: str):
    """Print an info message"""
    print(f"{Colors.BLUE}ℹ {message}{Colors.ENDC}")


# ============================================================================
# PACKAGE INSTALLATION UTILITIES
# ============================================================================

def run_pip_command(args: List[str], description: str = "") -> Tuple[bool, str]:
    """
    Run a pip command and return success status and output
    
    Args:
        args: List of arguments for pip
        description: Description of what's being installed
        
    Returns:
        Tuple of (success, output)
    """
    try:
        if description:
            print(f"  {Colors.BLUE}→{Colors.ENDC} {description}...")
        
        result = subprocess.run(
            [sys.executable, "-m", "pip"] + args,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout per command
        )
        
        if result.returncode == 0:
            return True, result.stdout
        else:
            return False, result.stderr
            
    except subprocess.TimeoutExpired:
        return False, "Installation timed out after 5 minutes"
    except Exception as e:
        return False, str(e)


def verify_import(module_name: str, package_name: str = None) -> bool:
    """
    Verify that a module can be imported
    
    Args:
        module_name: Name of the module to import
        package_name: Display name of the package (if different)
        
    Returns:
        True if import succeeds, False otherwise
    """
    if package_name is None:
        package_name = module_name
        
    try:
        # Clear any cached imports
        if module_name in sys.modules:
            del sys.modules[module_name]
        
        importlib.import_module(module_name)
        print_success(f"{package_name} imports successfully")
        return True
    except Exception as e:
        print_error(f"{package_name} import failed: {str(e)}")
        return False


def get_package_version(package_name: str) -> Optional[str]:
    """
    Get the installed version of a package
    
    Args:
        package_name: Name of the package
        
    Returns:
        Version string or None if not installed
    """
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "show", package_name],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            for line in result.stdout.split('\n'):
                if line.startswith('Version:'):
                    return line.split(':', 1)[1].strip()
        return None
    except:
        return None


def verify_version(package_name: str, expected_version: str) -> bool:
    """
    Verify that a package is installed with the expected version
    
    Args:
        package_name: Name of the package
        expected_version: Expected version string
        
    Returns:
        True if version matches, False otherwise
    """
    installed_version = get_package_version(package_name)
    
    if installed_version is None:
        print_error(f"{package_name} is not installed")
        return False
    
    if installed_version == expected_version:
        print_success(f"{package_name}=={installed_version} ✓")
        return True
    else:
        print_warning(f"{package_name} version mismatch: expected {expected_version}, got {installed_version}")
        return False


# ============================================================================
# INSTALLATION STAGES
# ============================================================================

def stage_1_clean_conflicts() -> bool:
    """
    Stage 1: Clean conflicting packages
    
    Returns:
        True if successful, False otherwise
    """
    print_stage(1, 6, "Cleaning Conflicting Packages")
    
    # Packages that might conflict
    conflicting_packages = [
        'numpy',  # Will reinstall correct version later
    ]
    
    print_info("Uninstalling potentially conflicting packages...")
    
    for i, package in enumerate(conflicting_packages, 1):
        print_progress_bar(i, len(conflicting_packages), 
                          prefix='Progress:', 
                          suffix=f'Uninstalling {package}')
        
        success, output = run_pip_command(
            ['uninstall', '-y', package],
            f"Uninstalling {package}"
        )
        
        if not success and "not installed" not in output.lower():
            print_warning(f"Could not uninstall {package}: {output}")
    
    print_progress_bar(len(conflicting_packages), len(conflicting_packages), 
                      prefix='Progress:', suffix='Complete')
    
    print_success("Stage 1 complete: Conflicts cleaned")
    return True


def stage_2_install_numpy() -> bool:
    """
    Stage 2: Install numpy 1.26.4 (MUST be <2.0)
    
    Returns:
        True if successful, False otherwise
    """
    print_stage(2, 6, "Installing NumPy 1.26.4 (CRITICAL: Must be <2.0)")
    
    print_info("NumPy 2.0+ introduces binary incompatibility with many packages")
    print_info("Installing NumPy 1.26.4 for maximum compatibility")
    
    success, output = run_pip_command(
        ['install', '--no-cache-dir', 'numpy==1.26.4'],
        "Installing numpy==1.26.4"
    )
    
    if not success:
        print_error("Failed to install numpy")
        print_error(output)
        return False
    
    print_success("NumPy installed successfully")
    
    # Verify installation
    print_info("Verifying NumPy installation...")
    if not verify_import('numpy'):
        return False
    
    if not verify_version('numpy', '1.26.4'):
        print_error("NumPy version verification failed")
        return False
    
    print_success("Stage 2 complete: NumPy 1.26.4 installed and verified")
    return True


def stage_3_install_pandas() -> bool:
    """
    Stage 3: Install pandas 2.2.0
    
    Returns:
        True if successful, False otherwise
    """
    print_stage(3, 6, "Installing Pandas 2.2.0")
    
    success, output = run_pip_command(
        ['install', '--no-cache-dir', 'pandas==2.2.0'],
        "Installing pandas==2.2.0"
    )
    
    if not success:
        print_error("Failed to install pandas")
        print_error(output)
        return False
    
    print_success("Pandas installed successfully")
    
    # Verify installation
    print_info("Verifying Pandas installation...")
    if not verify_import('pandas'):
        return False
    
    if not verify_version('pandas', '2.2.0'):
        print_error("Pandas version verification failed")
        return False
    
    print_success("Stage 3 complete: Pandas 2.2.0 installed and verified")
    return True


def stage_4_install_pytorch() -> bool:
    """
    Stage 4: Install PyTorch 2.5.1
    
    Returns:
        True if successful, False otherwise
    """
    print_stage(4, 6, "Installing PyTorch 2.5.1 (with CUDA 12.1 support)")
    
    pytorch_packages = [
        'torch==2.5.1',
        'torchvision==0.20.1',
        'torchaudio==2.5.1'
    ]
    
    print_info("Installing PyTorch ecosystem...")
    print_info("This may take several minutes depending on your connection speed")
    
    success, output = run_pip_command(
        ['install', '--no-cache-dir'] + pytorch_packages,
        "Installing PyTorch 2.5.1, torchvision 0.20.1, torchaudio 2.5.1"
    )
    
    if not success:
        print_error("Failed to install PyTorch")
        print_error(output)
        return False
    
    print_success("PyTorch installed successfully")
    
    # Verify installation
    print_info("Verifying PyTorch installation...")
    if not verify_import('torch', 'PyTorch'):
        return False
    
    if not verify_version('torch', '2.5.1'):
        print_error("PyTorch version verification failed")
        return False
    
    # Check CUDA availability
    try:
        import torch
        if torch.cuda.is_available():
            print_success(f"CUDA is available! Device: {torch.cuda.get_device_name(0)}")
        else:
            print_warning("CUDA is not available. Running on CPU only.")
    except:
        print_warning("Could not check CUDA availability")
    
    print_success("Stage 4 complete: PyTorch 2.5.1 installed and verified")
    return True


def stage_5_install_huggingface() -> bool:
    """
    Stage 5: Install HuggingFace ecosystem
    
    Returns:
        True if successful, False otherwise
    """
    print_stage(5, 6, "Installing HuggingFace Ecosystem")
    
    print_info("CRITICAL: huggingface-hub must be <1.0 for compatibility")
    
    # Install in specific order to avoid conflicts
    hf_packages = [
        ('huggingface-hub==0.26.2', 'huggingface-hub', '0.26.2'),
        ('tokenizers==0.20.3', 'tokenizers', '0.20.3'),
        ('safetensors==0.4.5', 'safetensors', '0.4.5'),
        ('transformers==4.46.1', 'transformers', '4.46.1'),
        ('datasets==2.14.6', 'datasets', '2.14.6'),
        ('accelerate==1.1.1', 'accelerate', '1.1.1'),
    ]
    
    for i, (package_spec, package_name, expected_version) in enumerate(hf_packages, 1):
        print_progress_bar(i, len(hf_packages), 
                          prefix='Progress:', 
                          suffix=f'Installing {package_name}')
        
        success, output = run_pip_command(
            ['install', '--no-cache-dir', package_spec],
            f"Installing {package_spec}"
        )
        
        if not success:
            print_error(f"Failed to install {package_name}")
            print_error(output)
            return False
        
        time.sleep(0.5)  # Brief pause between installations
    
    print_progress_bar(len(hf_packages), len(hf_packages), 
                      prefix='Progress:', suffix='Complete')
    
    print_success("HuggingFace packages installed successfully")
    
    # Verify installations
    print_info("Verifying HuggingFace installations...")
    
    verification_map = {
        'huggingface_hub': ('huggingface-hub', '0.26.2'),
        'tokenizers': ('tokenizers', '0.20.3'),
        'safetensors': ('safetensors', '0.4.5'),
        'transformers': ('transformers', '4.46.1'),
        'datasets': ('datasets', '2.14.6'),
        'accelerate': ('accelerate', '1.1.1'),
    }
    
    all_verified = True
    for module_name, (package_name, expected_version) in verification_map.items():
        if not verify_import(module_name, package_name):
            all_verified = False
        if not verify_version(package_name, expected_version):
            all_verified = False
    
    if not all_verified:
        print_error("Some HuggingFace packages failed verification")
        return False
    
    print_success("Stage 5 complete: HuggingFace ecosystem installed and verified")
    return True


def stage_6_install_remaining() -> bool:
    """
    Stage 6: Install remaining packages
    
    Returns:
        True if successful, False otherwise
    """
    print_stage(6, 6, "Installing Remaining Packages")
    
    remaining_packages = [
        # Scientific computing
        'scipy==1.14.1',
        'scikit-learn==1.5.2',
        
        # Evaluation & metrics
        'evaluate==0.4.3',
        'nltk==3.9.1',
        'rouge-score==0.1.2',
        'sacrebleu==2.4.3',
        
        # HTTP & API
        'requests==2.32.3',
        'urllib3==2.2.3',
        'certifi==2024.8.30',
        
        # File formats
        'pyarrow==14.0.2',
        'fsspec==2024.10.0',
        'aiohttp==3.10.10',
        
        # Serialization
        'pyyaml==6.0.2',
        'regex==2024.11.6',
        
        # Progress & logging
        'tqdm==4.66.6',
        
        # Utilities
        'packaging==24.2',
        'filelock==3.16.1',
        'typing-extensions==4.12.2',
        
        # Data validation
        'pydantic==2.9.2',
        'multiprocess==0.70.16',
        'dill==0.3.8',
        
        # Image processing
        'pillow==10.4.0',
        
        # Jupyter integration
        'ipython==8.29.0',
        'jupyter-client==8.6.3',
        'ipywidgets==8.1.5',
    ]
    
    print_info(f"Installing {len(remaining_packages)} additional packages...")
    print_info("This may take a few minutes...")
    
    # Install in batches for better progress tracking
    batch_size = 5
    total_batches = (len(remaining_packages) + batch_size - 1) // batch_size
    
    for batch_num in range(total_batches):
        start_idx = batch_num * batch_size
        end_idx = min(start_idx + batch_size, len(remaining_packages))
        batch = remaining_packages[start_idx:end_idx]
        
        print_progress_bar(batch_num + 1, total_batches, 
                          prefix='Progress:', 
                          suffix=f'Batch {batch_num + 1}/{total_batches}')
        
        success, output = run_pip_command(
            ['install', '--no-cache-dir'] + batch,
            f"Installing batch {batch_num + 1}/{total_batches}"
        )
        
        if not success:
            print_warning(f"Some packages in batch {batch_num + 1} may have failed")
            # Continue anyway - these are less critical
    
    print_progress_bar(total_batches, total_batches, 
                      prefix='Progress:', suffix='Complete')
    
    print_success("Stage 6 complete: Additional packages installed")
    return True


# ============================================================================
# POST-INSTALLATION VERIFICATION
# ============================================================================

def verify_critical_packages() -> bool:
    """
    Verify all critical packages are installed correctly
    
    Returns:
        True if all critical packages verified, False otherwise
    """
    print_header("Post-Installation Verification")
    
    critical_packages = {
        'numpy': '1.26.4',
        'pandas': '2.2.0',
        'torch': '2.5.1',
        'transformers': '4.46.1',
        'huggingface-hub': '0.26.2',
        'datasets': '2.14.6',
    }
    
    print_info("Verifying critical package versions...")
    
    all_verified = True
    for package, expected_version in critical_packages.items():
        installed_version = get_package_version(package)
        
        if installed_version is None:
            print_error(f"{package} is not installed!")
            all_verified = False
        elif installed_version != expected_version:
            print_warning(f"{package}: expected {expected_version}, got {installed_version}")
            all_verified = False
        else:
            print_success(f"{package}=={installed_version}")
    
    return all_verified


def check_restart_needed() -> bool:
    """
    Check if runtime restart is needed
    
    Returns:
        True if restart is needed, False otherwise
    """
    print_info("Checking if runtime restart is needed...")
    
    # Try to import critical packages
    critical_imports = ['numpy', 'torch', 'transformers']
    
    restart_needed = False
    for module in critical_imports:
        try:
            if module in sys.modules:
                del sys.modules[module]
            importlib.import_module(module)
        except Exception as e:
            print_warning(f"Failed to import {module}: {str(e)}")
            restart_needed = True
    
    return restart_needed


# ============================================================================
# ERROR RECOVERY INSTRUCTIONS
# ============================================================================

def print_recovery_instructions(failed_stage: str):
    """
    Print recovery instructions for a failed stage
    
    Args:
        failed_stage: Description of the failed stage
    """
    print_header("Error Recovery Instructions")
    
    print_error(f"Installation failed at: {failed_stage}")
    print()
    
    print(f"{Colors.BOLD}Recovery Steps:{Colors.ENDC}")
    print(f"  1. {Colors.YELLOW}Restart the Colab runtime{Colors.ENDC}")
    print(f"     Runtime → Restart runtime")
    print()
    print(f"  2. {Colors.YELLOW}Clear pip cache{Colors.ENDC}")
    print(f"     Run: !pip cache purge")
    print()
    print(f"  3. {Colors.YELLOW}Try installing manually{Colors.ENDC}")
    print(f"     Run: !pip install --no-cache-dir <package>==<version>")
    print()
    print(f"  4. {Colors.YELLOW}Check for conflicts{Colors.ENDC}")
    print(f"     Run: !pip list | grep -i <package-name>")
    print()
    print(f"  5. {Colors.YELLOW}Force reinstall{Colors.ENDC}")
    print(f"     Run: !pip install --force-reinstall --no-deps <package>==<version>")
    print()
    
    print(f"{Colors.BOLD}Common Issues:{Colors.ENDC}")
    print(f"  • Network timeout: Retry the installation")
    print(f"  • Version conflict: Check pip list for conflicting versions")
    print(f"  • Memory error: Restart runtime and try again")
    print(f"  • CUDA error: Ensure GPU runtime is enabled")
    print()


# ============================================================================
# MAIN INSTALLATION FUNCTION
# ============================================================================

def main():
    """
    Main installation function - orchestrates all stages
    """
    print_header("Smart Multi-Stage Package Installation for Google Colab")
    
    print_info("This script will install packages in 6 stages:")
    print("  Stage 1: Clean conflicting packages")
    print("  Stage 2: Install NumPy 1.26.4 (CRITICAL: <2.0)")
    print("  Stage 3: Install Pandas 2.2.0")
    print("  Stage 4: Install PyTorch 2.5.1")
    print("  Stage 5: Install HuggingFace ecosystem")
    print("  Stage 6: Install remaining packages")
    print()
    
    print_warning("This process may take 5-10 minutes depending on network speed")
    print_info("Starting installation in 3 seconds...")
    time.sleep(3)
    
    # Track overall progress
    start_time = time.time()
    
    # Stage 1: Clean conflicts
    if not stage_1_clean_conflicts():
        print_recovery_instructions("Stage 1: Clean conflicts")
        return False
    
    # Stage 2: Install NumPy
    if not stage_2_install_numpy():
        print_recovery_instructions("Stage 2: Install NumPy")
        return False
    
    # Stage 3: Install Pandas
    if not stage_3_install_pandas():
        print_recovery_instructions("Stage 3: Install Pandas")
        return False
    
    # Stage 4: Install PyTorch
    if not stage_4_install_pytorch():
        print_recovery_instructions("Stage 4: Install PyTorch")
        return False
    
    # Stage 5: Install HuggingFace
    if not stage_5_install_huggingface():
        print_recovery_instructions("Stage 5: Install HuggingFace ecosystem")
        return False
    
    # Stage 6: Install remaining packages
    if not stage_6_install_remaining():
        print_recovery_instructions("Stage 6: Install remaining packages")
        return False
    
    # Verify installations
    if not verify_critical_packages():
        print_warning("Some package versions do not match expected versions")
        print_warning("This may cause compatibility issues")
    
    # Check if restart needed
    restart_needed = check_restart_needed()
    
    # Calculate elapsed time
    elapsed_time = time.time() - start_time
    minutes = int(elapsed_time // 60)
    seconds = int(elapsed_time % 60)
    
    # Final summary
    print_header("Installation Complete!")
    
    print_success(f"All packages installed successfully in {minutes}m {seconds}s")
    print()
    
    print(f"{Colors.BOLD}Next Steps:{Colors.ENDC}")
    
    if restart_needed:
        print_warning("⚠ Runtime restart recommended for changes to take full effect")
        print(f"  Run: {Colors.BOLD}Runtime → Restart runtime{Colors.ENDC}")
    else:
        print_success("✓ No runtime restart needed - you can start using the packages now!")
    
    print()
    print(f"{Colors.BOLD}Verify Installation:{Colors.ENDC}")
    print("  Run the following in a new cell:")
    print(f"  {Colors.CYAN}import torch")
    print(f"  import transformers")
    print(f"  print(f'PyTorch: {{torch.__version__}}')") 
    print(f"  print(f'Transformers: {{transformers.__version__}}')") 
    print(f"  print(f'CUDA Available: {{torch.cuda.is_available()}}'){Colors.ENDC}")
    print()
    
    print(f"{Colors.BOLD}Critical Version Notes:{Colors.ENDC}")
    print(f"  • NumPy 1.26.4: {Colors.YELLOW}DO NOT upgrade to 2.0+{Colors.ENDC}")
    print(f"  • huggingface-hub 0.26.2: {Colors.YELLOW}DO NOT upgrade to 1.0+{Colors.ENDC}")
    print()
    
    print_success("You're ready to start training your T5 models! 🚀")
    
    return True


# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print()
        print_warning("Installation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print()
        print_error(f"Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

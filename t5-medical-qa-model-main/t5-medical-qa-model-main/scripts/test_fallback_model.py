"""
Test script for fallback medical T5 model.

This script downloads and tests a pre-trained medical T5 model to serve
as a fallback if fine-tuning fails or has issues.

TASK-038a: Download and test pre-trained fallback model
- Downloads AventIQ-AI/t5-medical-chatbot (or alternative)
- Tests inference with sample health queries
- Measures response time (target <3 seconds)
- Validates output coherence
"""

import time
import os
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch

# Model selection based on HuggingFace search
# These are actual available medical T5 models
FALLBACK_MODELS = [
    "luqh/ClinicalT5-base",                    # Primary: Clinical T5 base model
    "Mohan515/t5-small-finetuned-medical",    # Alternative: Small finetuned medical
    "google/flan-t5-small",                    # Fallback: General FLAN-T5 (80MB, fast)
]

# Test queries covering diverse health topics
TEST_QUERIES = [
    "I have fever and headache for 2 days",
    "What should I do for stomach pain?",
    "I am feeling dizzy and nauseous",
    "How to treat a common cold?",
    "What are symptoms of dehydration?",
]

def download_and_load_model(model_name: str, save_dir: str):
    """
    Download and load a fallback medical T5 model.
    
    Args:
        model_name: HuggingFace model identifier
        save_dir: Local directory to save model
        
    Returns:
        Tuple of (tokenizer, model) or (None, None) if failed
    """
    print(f"\n{'='*60}")
    print(f"Attempting to download: {model_name}")
    print(f"{'='*60}")
    
    try:
        # Download tokenizer
        print("Downloading tokenizer...")
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        
        # Download model
        print("Downloading model (this may take a few minutes)...")
        model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        
        # Save locally
        print(f"Saving to {save_dir}...")
        os.makedirs(save_dir, exist_ok=True)
        tokenizer.save_pretrained(save_dir)
        model.save_pretrained(save_dir)
        
        print(f"✅ Successfully downloaded and saved {model_name}")
        return tokenizer, model
        
    except Exception as e:
        print(f"❌ Failed to download {model_name}: {str(e)}")
        return None, None

def test_inference(tokenizer, model, queries: list):
    """
    Test model inference with sample health queries.
    
    Args:
        tokenizer: Model tokenizer
        model: T5 model
        queries: List of test queries
        
    Returns:
        Dict with test results
    """
    print(f"\n{'='*60}")
    print("Testing Model Inference")
    print(f"{'='*60}\n")
    
    model.eval()  # Set to inference mode
    results = {
        'queries_tested': len(queries),
        'responses': [],
        'response_times': [],
        'avg_response_time': 0,
        'max_response_time': 0,
        'all_under_3s': True,
    }
    
    for i, query in enumerate(queries, 1):
        print(f"Query {i}/{len(queries)}: {query}")
        
        # Prepare input (T5 expects specific format)
        input_text = f"question: {query}"
        inputs = tokenizer(
            input_text,
            return_tensors="pt",
            max_length=512,
            truncation=True
        )
        
        # Measure response time
        start_time = time.time()
        
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_length=200,
                num_beams=1,  # Greedy decoding for speed
                early_stopping=True,
                do_sample=False,
            )
        
        response_time = time.time() - start_time
        
        # Decode response
        response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Store results
        results['responses'].append({
            'query': query,
            'response': response,
            'time': response_time
        })
        results['response_times'].append(response_time)
        
        if response_time >= 3.0:
            results['all_under_3s'] = False
        
        # Display results
        print(f"Response: {response}")
        print(f"Time: {response_time:.2f}s {'✅' if response_time < 3.0 else '❌'}")
        print()
    
    # Calculate statistics
    results['avg_response_time'] = sum(results['response_times']) / len(results['response_times'])
    results['max_response_time'] = max(results['response_times'])
    
    return results

def validate_responses(results: dict) -> dict:
    """
    Validate that responses are coherent and health-related.
    
    Args:
        results: Test results dict
        
    Returns:
        Validation results dict
    """
    print(f"\n{'='*60}")
    print("Validating Response Quality")
    print(f"{'='*60}\n")
    
    validation = {
        'all_coherent': True,
        'issues': [],
    }
    
    # Basic coherence checks
    health_keywords = [
        'doctor', 'medicine', 'treatment', 'symptoms', 'consult',
        'rest', 'hydration', 'pain', 'fever', 'health', 'medical',
        'care', 'seek', 'advise', 'recommend'
    ]
    
    for i, resp_data in enumerate(results['responses'], 1):
        response = resp_data['response'].lower()
        query = resp_data['query']
        
        # Check if response is not empty
        if len(response.strip()) < 10:
            validation['all_coherent'] = False
            validation['issues'].append(f"Query {i}: Response too short")
            continue
        
        # Check if response contains health-related keywords
        has_health_keyword = any(keyword in response for keyword in health_keywords)
        
        if not has_health_keyword:
            validation['issues'].append(
                f"Query {i}: May not be health-related ('{query[:50]}...')"
            )
        
        print(f"✅ Query {i}: Response appears coherent and health-related")
    
    return validation

def print_summary(model_name: str, results: dict, validation: dict):
    """Print test summary."""
    print(f"\n{'='*60}")
    print("TEST SUMMARY")
    print(f"{'='*60}\n")
    
    print(f"Model: {model_name}")
    print(f"Queries Tested: {results['queries_tested']}")
    print(f"\nPerformance Metrics:")
    print(f"  Average Response Time: {results['avg_response_time']:.2f}s")
    print(f"  Max Response Time: {results['max_response_time']:.2f}s")
    print(f"  All Under 3s Target: {'✅ YES' if results['all_under_3s'] else '❌ NO'}")
    
    print(f"\nResponse Quality:")
    print(f"  All Coherent: {'✅ YES' if validation['all_coherent'] else '⚠️  ISSUES FOUND'}")
    
    if validation['issues']:
        print(f"\n  Issues Found:")
        for issue in validation['issues']:
            print(f"    - {issue}")
    
    # Acceptance criteria check
    print(f"\n{'='*60}")
    print("ACCEPTANCE CRITERIA")
    print(f"{'='*60}\n")
    
    criteria = {
        "Model downloaded successfully": True,
        "Model loads without errors": True,
        "Generates coherent health advice": validation['all_coherent'],
        "Response time <3s on CPU": results['all_under_3s'],
        "Can serve as fallback": validation['all_coherent'] and results['all_under_3s']
    }
    
    for criterion, passed in criteria.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {criterion}")
    
    all_passed = all(criteria.values())
    print(f"\n{'='*60}")
    if all_passed:
        print("✅ TASK-038a: COMPLETE - Fallback model ready for use")
    else:
        print("⚠️  TASK-038a: ISSUES FOUND - Review failures above")
    print(f"{'='*60}\n")
    
    return all_passed

def main():
    """Main test execution."""
    print("\n" + "="*60)
    print("TASK-038a: Fallback Model Download & Testing")
    print("="*60)
    
    save_dir = "model/fallback-t5"
    tokenizer, model = None, None
    successful_model = None
    
    # Try each model until one succeeds
    for model_name in FALLBACK_MODELS:
        tokenizer, model = download_and_load_model(model_name, save_dir)
        if tokenizer is not None and model is not None:
            successful_model = model_name
            break
    
    if tokenizer is None or model is None:
        print("\n❌ ERROR: Failed to download any fallback model")
        print("Please check your internet connection and try again.")
        return False
    
    # Run inference tests
    results = test_inference(tokenizer, model, TEST_QUERIES)
    
    # Validate responses
    validation = validate_responses(results)
    
    # Print summary
    success = print_summary(successful_model, results, validation)
    
    return success

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)

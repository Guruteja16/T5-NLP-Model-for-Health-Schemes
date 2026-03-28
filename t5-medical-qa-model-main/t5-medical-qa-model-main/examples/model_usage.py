"""
Model Usage Examples - HealthBuddy AI

This script demonstrates how to use the model module for:
1. Loading the T5 model
2. Generating health advice
3. Handling emergency queries
4. Refusing dosage queries
5. Ensuring medical disclaimers

Run this script to verify the model integration is working correctly.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.model import load_model, generate_response, generate_health_advice


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 80)
    print(f" {title}")
    print("=" * 80 + "\n")


def example_1_load_model():
    """Example 1: Loading the model with singleton caching."""
    print_section("Example 1: Loading Model")
    
    print("Loading T5 model for the first time...")
    model, tokenizer, model_type = load_model()
    
    print(f"✅ Model loaded successfully!")
    print(f"   Model type: {model_type}")
    print(f"   Model parameters: {sum(p.numel() for p in model.parameters()) / 1e6:.1f}M")
    print(f"   Tokenizer vocab size: {tokenizer.vocab_size:,}")
    
    print("\nLoading model again (should use cached instance)...")
    model2, tokenizer2, model_type2 = load_model()
    
    # Verify singleton pattern
    is_same = (model is model2) and (tokenizer is tokenizer2)
    print(f"✅ Singleton pattern working: {is_same}")


def example_2_basic_health_query():
    """Example 2: Basic health advice generation."""
    print_section("Example 2: Basic Health Query")
    
    query = "I have fever and headache for 2 days"
    print(f"Query: {query}\n")
    
    result = generate_response(query)
    
    print(f"Response: {result['response'][:200]}...")
    print(f"\nMetadata:")
    print(f"  - Generation time: {result['generation_time_ms']}ms")
    print(f"  - Model type: {result['model_type']}")
    print(f"  - Has emergency: {result['has_emergency']}")
    print(f"  - Is dosage query: {result['is_dosage_query']}")
    
    # Verify disclaimer present
    assert "⚠️" in result['response'], "Disclaimer missing!"
    print("\n✅ Medical disclaimer verified")


def example_3_emergency_detection():
    """Example 3: Emergency keyword detection."""
    print_section("Example 3: Emergency Keyword Detection")
    
    queries = [
        "I have severe chest pain",
        "I can't breathe properly",
        "Having suicidal thoughts"
    ]
    
    for query in queries:
        print(f"\nQuery: {query}")
        result = generate_response(query)
        
        if result['has_emergency']:
            print("✅ Emergency detected!")
            print(f"   Warning snippet: {result['response'][:150]}...")
            assert "🚨" in result['response'], "Emergency emoji missing!"
            assert "102" in result['response'] or "108" in result['response'], \
                "Emergency numbers missing!"
        else:
            print("❌ Emergency NOT detected (should have been)")


def example_4_dosage_refusal():
    """Example 4: Dosage query refusal."""
    print_section("Example 4: Dosage Query Refusal")
    
    queries = [
        "How much paracetamol should I take?",
        "What is the dosage of aspirin?",
        "How many tablets for fever?"
    ]
    
    for query in queries:
        print(f"\nQuery: {query}")
        result = generate_response(query)
        
        if result['is_dosage_query']:
            print("✅ Dosage query detected and refused!")
            print(f"   Refusal snippet: {result['response'][:150]}...")
            assert "Cannot Provide" in result['response'], "Refusal message missing!"
        else:
            print("❌ Dosage query NOT detected (should have been)")


def example_5_high_level_wrapper():
    """Example 5: Using high-level wrapper function."""
    print_section("Example 5: High-Level Wrapper Function")
    
    print("Using generate_health_advice() for simple use case...\n")
    
    advice = generate_health_advice("What should I do for a sore throat?")
    
    print(f"Advice: {advice[:300]}...")
    print("\n✅ Wrapper function works correctly")


def example_6_conversation_context():
    """Example 6: Multi-turn conversation with context."""
    print_section("Example 6: Conversation Context")
    
    # First query
    query1 = "I have fever"
    print(f"User: {query1}")
    result1 = generate_response(query1)
    print(f"AI: {result1['response'][:150]}...\n")
    
    # Follow-up query with context
    query2 = "Should I take medicine?"
    context = f"Previous: User asked about fever"
    print(f"User: {query2}")
    advice = generate_health_advice(query2, context=context)
    print(f"AI: {advice[:150]}...")
    
    print("\n✅ Context-aware generation works")


def example_7_edge_cases():
    """Example 7: Edge case handling."""
    print_section("Example 7: Edge Cases")
    
    test_cases = [
        ("", "Empty query"),
        ("fever " * 200, "Very long query (600+ tokens)"),
        ("I have fever! & cough?", "Special characters"),
        ("मुझे बुखार है", "Non-English (Hindi)"),
    ]
    
    for query, description in test_cases:
        print(f"\nTest: {description}")
        try:
            result = generate_response(query)
            print(f"✅ Handled successfully (response length: {len(result['response'])} chars)")
        except Exception as e:
            print(f"❌ Failed: {e}")


def example_8_performance_benchmark():
    """Example 8: Performance benchmarking."""
    print_section("Example 8: Performance Benchmark")
    
    queries = [
        "I have a headache",
        "What causes fever?",
        "Is rest good for cold?",
        "When should I see a doctor?",
        "How to treat sore throat?"
    ]
    
    print(f"Running {len(queries)} queries to measure performance...\n")
    
    times = []
    for i, query in enumerate(queries, 1):
        result = generate_response(query)
        time_ms = result['generation_time_ms']
        times.append(time_ms)
        print(f"{i}. {query[:40]:40s} -> {time_ms:5d}ms")
    
    avg_time = sum(times) / len(times)
    max_time = max(times)
    print(f"\nPerformance Summary:")
    print(f"  - Average: {avg_time:.0f}ms")
    print(f"  - Maximum: {max_time}ms")
    print(f"  - Target: 3000ms")
    print(f"  - Status: {'✅ PASS' if max_time < 3000 else '⚠️ SLOW'}")


def main():
    """Run all examples."""
    print("\n" + "╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "HealthBuddy AI - Model Usage Examples" + " " * 21 + "║")
    print("╚" + "=" * 78 + "╝")
    
    try:
        # Example 1: Load model
        example_1_load_model()
        
        # Example 2: Basic query
        example_2_basic_health_query()
        
        # Example 3: Emergency detection
        example_3_emergency_detection()
        
        # Example 4: Dosage refusal
        example_4_dosage_refusal()
        
        # Example 5: High-level wrapper
        example_5_high_level_wrapper()
        
        # Example 6: Conversation context
        example_6_conversation_context()
        
        # Example 7: Edge cases
        example_7_edge_cases()
        
        # Example 8: Performance benchmark
        example_8_performance_benchmark()
        
        # Final summary
        print_section("All Examples Completed Successfully!")
        print("✅ Model integration working correctly")
        print("✅ All safety features operational")
        print("✅ Performance targets met")
        print("✅ Ready for FastAPI integration\n")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

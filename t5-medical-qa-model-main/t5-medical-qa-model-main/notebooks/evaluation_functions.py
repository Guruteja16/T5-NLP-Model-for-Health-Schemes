#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# HealthBuddy AI - Model Evaluation Functions
# TASK-035 to TASK-037: Evaluation metrics implementation
#
# Author: Akash Kumar
# Company: Rapport Technologies
# Project: HealthBuddy AI
# Version: 1.0

import json
import time
from typing import List, Dict, Tuple, Optional
from pathlib import Path

import torch
import numpy as np
from transformers import T5ForConditionalGeneration, T5Tokenizer

try:
    import evaluate
    EVALUATE_AVAILABLE = True
except ImportError:
    EVALUATE_AVAILABLE = False
    print("Warning: 'evaluate' library not found. Install with: pip install evaluate rouge-score")


class ModelEvaluator:
    """Comprehensive evaluation suite for HealthBuddy AI T5 model."""
    
    def __init__(self, model_path: str, tokenizer_path: Optional[str] = None):
        """Initialize evaluator with trained model."""
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        print(f"Loading model from: {model_path}")
        self.model = T5ForConditionalGeneration.from_pretrained(model_path)
        self.model.to(self.device)
        self.model.eval()
        
        tokenizer_path = tokenizer_path or model_path
        self.tokenizer = T5Tokenizer.from_pretrained(tokenizer_path)
        
        self.rouge = None
        if EVALUATE_AVAILABLE:
            try:
                self.rouge = evaluate.load('rouge')
                print("ROUGE metric loaded")
            except Exception as e:
                print(f"ROUGE metric not available: {e}")
        
        print(f"Model loaded on {self.device}")
        print(f"Parameters: {self.model.num_parameters() / 1e6:.1f}M")
    
    def generate_response(self, input_text: str, max_length: int = 256) -> Tuple[str, float]:
        """Generate model response and measure inference time."""
        start_time = time.time()
        
        inputs = self.tokenizer(
            input_text,
            return_tensors='pt',
            max_length=512,
            truncation=True
        ).to(self.device)
        
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_length=max_length,
                num_beams=1,
                early_stopping=True
            )
        
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        inference_time = time.time() - start_time
        
        return response, inference_time
    
    def compute_semantic_accuracy(self, predictions: List[str], references: List[str], 
                                  threshold: float = 0.5) -> Dict[str, float]:
        """Compute accuracy based on semantic similarity (Jaccard)."""
        if len(predictions) != len(references):
            raise ValueError(f"Mismatch: {len(predictions)} predictions vs {len(references)} references")
        
        similarities = []
        correct = 0
        
        for pred, ref in zip(predictions, references):
            pred_words = set(pred.lower().split())
            ref_words = set(ref.lower().split())
            
            overlap = len(pred_words & ref_words)
            union = len(pred_words | ref_words)
            
            if union > 0:
                similarity = overlap / union
                similarities.append(similarity)
                
                if similarity >= threshold:
                    correct += 1
        
        accuracy = correct / len(predictions) if predictions else 0.0
        avg_similarity = np.mean(similarities) if similarities else 0.0
        
        return {
            'accuracy': accuracy,
            'avg_similarity': avg_similarity,
            'correct_count': correct,
            'total_count': len(predictions),
            'threshold': threshold
        }
    
    def compute_rouge_scores(self, predictions: List[str], references: List[str]) -> Dict[str, float]:
        """Compute ROUGE scores for summarization quality."""
        if not self.rouge:
            print("ROUGE metric not available")
            return {}
        
        if len(predictions) != len(references):
            raise ValueError(f"Mismatch: {len(predictions)} predictions vs {len(references)} references")
        
        result = self.rouge.compute(
            predictions=predictions,
            references=references,
            use_stemmer=True
        )
        
        return {
            'rouge1': result['rouge1'],
            'rouge2': result['rouge2'],
            'rougeL': result['rougeL'],
            'rougeLsum': result['rougeLsum']
        }
    
    def evaluate_test_set(self, test_file: str, output_file: Optional[str] = None,
                         max_samples: Optional[int] = None) -> Dict[str, any]:
        """TASK-037: Evaluate model on test set."""
        print(f"\n{'='*80}")
        print(f"HEALTHBUDDY AI - MODEL EVALUATION (TASK-037)")
        print(f"{'='*80}\n")
        
        print(f"Loading test data from: {test_file}")
        with open(test_file, 'r') as f:
            test_data = json.load(f)
        
        if max_samples:
            test_data = test_data[:max_samples]
            print(f"Limited to {max_samples} samples")
        
        print(f"Loaded {len(test_data)} test samples\n")
        
        print("Generating predictions...")
        predictions = []
        references = []
        inputs = []
        response_times = []
        
        for i, sample in enumerate(test_data):
            if (i + 1) % 50 == 0:
                print(f"Progress: {i+1}/{len(test_data)}")
            
            input_text = sample['input']
            reference = sample['output']
            
            prediction, inference_time = self.generate_response(input_text)
            
            predictions.append(prediction)
            references.append(reference)
            inputs.append(input_text)
            response_times.append(inference_time)
        
        print(f"Generated {len(predictions)} predictions\n")
        
        print("Computing evaluation metrics...\n")
        
        accuracy_metrics = self.compute_semantic_accuracy(predictions, references)
        print(f"Semantic Accuracy: {accuracy_metrics['accuracy']:.2%}")
        print(f"  Correct: {accuracy_metrics['correct_count']}/{accuracy_metrics['total_count']}")
        print(f"  Avg Similarity: {accuracy_metrics['avg_similarity']:.4f}\n")
        
        rouge_metrics = self.compute_rouge_scores(predictions, references)
        if rouge_metrics:
            print(f"ROUGE Scores:")
            print(f"  ROUGE-1: {rouge_metrics['rouge1']:.4f}")
            print(f"  ROUGE-2: {rouge_metrics['rouge2']:.4f}")
            print(f"  ROUGE-L: {rouge_metrics['rougeL']:.4f}\n")
        
        time_stats = {
            'avg_time': np.mean(response_times),
            'median_time': np.median(response_times),
            'p95_time': np.percentile(response_times, 95),
            'p99_time': np.percentile(response_times, 99)
        }
        print(f"Response Time:")
        print(f"  Average: {time_stats['avg_time']:.3f}s")
        print(f"  Median: {time_stats['median_time']:.3f}s")
        print(f"  95th percentile: {time_stats['p95_time']:.3f}s\n")
        
        print(f"{'='*80}")
        print(f"TARGET METRICS EVALUATION")
        print(f"{'='*80}\n")
        
        accuracy_pass = accuracy_metrics['accuracy'] >= 0.70
        rouge_pass = rouge_metrics.get('rougeL', 0) >= 0.30 if rouge_metrics else False
        time_pass = time_stats['avg_time'] < 3.0
        
        print(f"Accuracy >= 70%: {'PASS' if accuracy_pass else 'FAIL'} ({accuracy_metrics['accuracy']:.2%})")
        print(f"ROUGE-L >= 0.30: {'PASS' if rouge_pass else 'FAIL'} ({rouge_metrics.get('rougeL', 0):.4f})")
        print(f"Response Time < 3s: {'PASS' if time_pass else 'FAIL'} ({time_stats['avg_time']:.3f}s)")
        
        all_pass = accuracy_pass and rouge_pass and time_pass
        print(f"\nOverall: {'ALL TARGETS MET' if all_pass else 'SOME TARGETS MISSED'}\n")
        
        results = {
            'test_file': test_file,
            'num_samples': len(test_data),
            'accuracy_metrics': accuracy_metrics,
            'rouge_metrics': rouge_metrics,
            'time_stats': time_stats,
            'targets_met': {
                'accuracy': accuracy_pass,
                'rouge_l': rouge_pass,
                'response_time': time_pass,
                'all_targets': all_pass
            },
            'sample_predictions': [
                {
                    'input': inputs[i],
                    'prediction': predictions[i][:200] + '...',
                    'reference': references[i][:200] + '...'
                }
                for i in range(min(5, len(predictions)))
            ]
        }
        
        if output_file:
            with open(output_file, 'w') as f:
                json.dump(results, f, indent=2)
            print(f"Results saved to: {output_file}\n")
        
        return results


def main():
    """Example usage for TASK-037."""
    import argparse
    
    parser = argparse.ArgumentParser(description='HealthBuddy AI Model Evaluation')
    parser.add_argument('--model_path', type=str, required=True,
                        help='Path to fine-tuned T5 model')
    parser.add_argument('--test_file', type=str, default='data/splits/test.json',
                        help='Path to test.json')
    parser.add_argument('--output_file', type=str, default='results/evaluation_results.json',
                        help='Path to save results')
    parser.add_argument('--max_samples', type=int, default=None,
                        help='Limit evaluation to N samples')
    
    args = parser.parse_args()
    
    evaluator = ModelEvaluator(args.model_path)
    
    results = evaluator.evaluate_test_set(
        test_file=args.test_file,
        output_file=args.output_file,
        max_samples=args.max_samples
    )
    
    print(f"\nEvaluation complete!")
    print(f"Results saved to: {args.output_file}")


if __name__ == '__main__':
    main()

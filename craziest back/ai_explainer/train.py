"""
Training script for fine-tuning an LLM on error explanation tasks.
This is a simplified version - in production, you'd use transformers library.
"""

import json
import os
from typing import List, Dict


def prepare_training_data(data_path: str) -> List[Dict]:
    """
    Prepare training data for fine-tuning.
    Converts error examples into prompt-completion pairs.
    """
    with open(data_path, 'r') as f:
        examples = json.load(f)
    
    training_pairs = []
    
    for example in examples:
        # Create prompt
        prompt = f"Code:\n{example['code']}\n\nError at line {example['line']}: {example['error_message']}\n\nExplain the error:"
        
        # Create completion
        completion = f"Error Type: {example['error_type']}\n"
        completion += f"Line: {example['line']}\n"
        completion += f"Explanation: {example['error_message']}\n"
        completion += f"Fix: {example['fix']}"
        
        training_pairs.append({
            "prompt": prompt,
            "completion": completion,
            "error_type": example['error_type'],
            "line": example['line']
        })
    
    return training_pairs


def save_training_pairs(pairs: List[Dict], output_path: str):
    """Save training pairs to JSONL format (for fine-tuning)."""
    with open(output_path, 'w') as f:
        for pair in pairs:
            f.write(json.dumps(pair) + '\n')


def main():
    """Main training function."""
    print("Preparing training data...")
    
    # Ensure training data exists
    data_path = "training_data/examples.json"
    if not os.path.exists(data_path):
        print(f"Training data not found at {data_path}")
        print("Generating training data...")
        from data_generator import TrainingDataGenerator
        generator = TrainingDataGenerator()
        generator.save_training_data(data_path)
    
    # Prepare training pairs
    training_pairs = prepare_training_data(data_path)
    print(f"Prepared {len(training_pairs)} training pairs")
    
    # Save in JSONL format
    output_path = "training_data/training_pairs.jsonl"
    save_training_pairs(training_pairs, output_path)
    print(f"Saved training pairs to {output_path}")
    
    # Note: Actual fine-tuning would require:
    # 1. Install transformers library: pip install transformers torch
    # 2. Load a base model (e.g., GPT-2, DistilGPT-2)
    # 3. Fine-tune on the training pairs
    # 4. Save the fine-tuned model
    
    print("\nTo fine-tune a model, you would:")
    print("1. Install: pip install transformers torch")
    print("2. Use a base model like 'gpt2' or 'distilgpt2'")
    print("3. Fine-tune using the training_pairs.jsonl file")
    print("4. Save the model for use in model.py")


if __name__ == "__main__":
    main()


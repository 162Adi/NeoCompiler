"""
Fine-tuning script for the error explanation model.
Uses GPT-2 and HuggingFace Transformers.
"""

import json
import os
import logging
from typing import List, Dict

try:
    from transformers import (
        AutoModelForCausalLM, 
        AutoTokenizer, 
        Trainer, 
        TrainingArguments,
        TextDataset,
        DataCollatorForLanguageModeling
    )
    import torch
except ImportError:
    print("Error: transformers or torch not installed. Run: pip install transformers torch")
    exit(1)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_training_pairs(pairs_path: str) -> List[Dict]:
    """Load training pairs from JSONL."""
    pairs = []
    with open(pairs_path, 'r') as f:
        for line in f:
            pairs.append(json.loads(line))
    return pairs

def prepare_dataset_file(pairs: List[Dict], output_path: str):
    """Convert pairs to text format for GPT-2 training."""
    with open(output_path, 'w', encoding='utf-8') as f:
        for pair in pairs:
            # Format: Prompt... Completion... <|endoftext|>
            text = f"{pair['prompt']}\n{pair['completion']}<|endoftext|>\n"
            f.write(text)

def train(
    data_path: str = "training_data/training_pairs.jsonl",
    model_name: str = "gpt2",
    output_dir: str = "trained_model",
    epochs: int = 3
):
    """Fine-tune the model."""
    if not os.path.exists(data_path):
        logger.error(f"Training data not found at {data_path}")
        return
    
    logger.info(f"Loading base model: {model_name}")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(model_name)
    
    # Add padding token if needed
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
        
    # Prepare text dataset
    text_data_path = "training_data/train.txt"
    pairs = load_training_pairs(data_path)
    prepare_dataset_file(pairs, text_data_path)
    
    logger.info("Creating dataset...")
    # Using TextDataset is deprecated but simplest for this use case. 
    # For production, utilize 'datasets' library and 'map'.
    dataset = TextDataset(
        tokenizer=tokenizer,
        file_path=text_data_path,
        block_size=128
    )
    
    data_collator = DataCollatorForLanguageModeling(
        tokenizer=tokenizer, mlm=False
    )
    
    training_args = TrainingArguments(
        output_dir=output_dir,
        overwrite_output_dir=True,
        num_train_epochs=epochs,
        per_device_train_batch_size=4,
        save_steps=500,
        save_total_limit=2,
        logging_steps=10,
        learning_rate=5e-5
    )
    
    trainer = Trainer(
        model=model,
        args=training_args,
        data_collator=data_collator,
        train_dataset=dataset,
    )
    
    logger.info("Starting training...")
    trainer.train()
    
    logger.info(f"Saving model to {output_dir}")
    trainer.save_model(output_dir)
    tokenizer.save_pretrained(output_dir)
    
if __name__ == "__main__":
    train()

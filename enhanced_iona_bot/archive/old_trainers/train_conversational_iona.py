"""
Train Iona on conversational sexy dataset for natural, engaging responses.
"""

import json
import torch
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)
from datasets import Dataset

def load_conversational_data():
    """Load the conversational sexy dataset."""
    with open("conversational_sexy_data.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    
    print(f"📝 Loaded {len(data)} conversational examples")
    return data

def prepare_dataset(data, tokenizer):
    """Prepare dataset for training."""
    
    # Format as simple text
    texts = [item["text"] for item in data]
    
    # Tokenize
    def tokenize_function(examples):
        return tokenizer(
            examples["text"],
            truncation=True,
            max_length=256,  # Longer for natural conversations
            padding="max_length"
        )
    
    # Create dataset
    dataset = Dataset.from_dict({"text": texts})
    tokenized = dataset.map(tokenize_function, batched=True, remove_columns=["text"])
    
    print(f"✅ Prepared {len(tokenized)} examples for training")
    return tokenized

def train_conversational_iona():
    """Train Iona on conversational data."""
    
    print("🌟 Training Conversational Iona")
    print("=" * 60)
    
    # Load data
    data = load_conversational_data()
    
    # Load base model - using GPT-2 medium for better quality
    print("\n📦 Loading model and tokenizer...")
    model_name = "gpt2"  # Can upgrade to "gpt2-medium" for better results
    
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    tokenizer.pad_token = tokenizer.eos_token
    
    model = AutoModelForCausalLM.from_pretrained(model_name)
    
    print(f"✅ Loaded {model_name}")
    
    # Prepare dataset
    tokenized_dataset = prepare_dataset(data, tokenizer)
    
    # Training arguments - optimized for CPU training
    training_args = TrainingArguments(
        output_dir="./iona_conversational_v2",
        overwrite_output_dir=True,
        num_train_epochs=3,  # More epochs for better learning
        per_device_train_batch_size=1,  # Smaller batch for CPU
        gradient_accumulation_steps=2,  # Accumulate gradients
        save_steps=30,
        save_total_limit=2,
        logging_steps=5,
        learning_rate=3e-5,  # Very conservative to avoid overfitting
        warmup_steps=10,
        weight_decay=0.01,
        fp16=False,  # Disable fp16 for CPU
        dataloader_num_workers=0,  # Disable multiprocessing for Windows
        report_to="none"
    )
    
    # Data collator
    data_collator = DataCollatorForLanguageModeling(
        tokenizer=tokenizer,
        mlm=False
    )
    
    # Create trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset,
        data_collator=data_collator
    )
    
    # Train
    print("\n🚀 Starting training...")
    print(f"   • Model: {model_name}")
    print(f"   • Examples: {len(data)}")
    print(f"   • Epochs: 3")
    print(f"   • Learning rate: 3e-5")
    print(f"   • Focus: Natural, sexy, conversational responses")
    
    trainer.train()
    
    # Save final model
    print("\n💾 Saving model...")
    trainer.save_model("./iona_conversational_v2")
    tokenizer.save_pretrained("./iona_conversational_v2")
    
    print("\n✅ Training complete!")
    print(f"📁 Model saved to: ./iona_conversational_v2")
    print("\n🎯 Next Steps:")
    print("   1. Test the model with test_conversational_iona.py")
    print("   2. Update superior_learning_iona.py to use new model")
    print("   3. Reduce template usage in hybrid approach")

if __name__ == "__main__":
    train_conversational_iona()

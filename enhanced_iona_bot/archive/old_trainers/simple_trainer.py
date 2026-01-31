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
import os
from datetime import datetime

class SimpleIonaTrainer:
    def __init__(self, base_model="gpt2", output_dir="iona_comprehensive_final"):
        """Simple trainer for creating comprehensive sexy Iona."""
        self.base_model = base_model
        self.output_dir = output_dir
        self.tokenizer = None
        self.model = None
        
    def load_model(self):
        """Load the base model and tokenizer."""
        try:
            print(f"Loading fresh {self.base_model} model...")
            if self.base_model == "gpt2":
                from transformers import GPT2Tokenizer, GPT2LMHeadModel
                self.tokenizer = GPT2Tokenizer.from_pretrained(self.base_model)
                self.model = GPT2LMHeadModel.from_pretrained(self.base_model)
            else:
                self.tokenizer = AutoTokenizer.from_pretrained(self.base_model)
                self.model = AutoModelForCausalLM.from_pretrained(self.base_model)
            
            # Set pad token
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
                
            print("✅ Model loaded successfully!")
            return True
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return False
    
    def prepare_dataset(self, data_file="comprehensive_sexy_data.json"):
        """Prepare the training dataset."""
        try:
            print(f"Loading training data from {data_file}...")
            with open(data_file, 'r', encoding='utf-8') as f:
                raw_data = json.load(f)
            
            print(f"Loaded {len(raw_data)} conversations")
            
            # Format data for training
            formatted_texts = []
            for item in raw_data:
                dialog = item.get('dialog', [])
                if len(dialog) >= 2:
                    user_input = dialog[0].strip()
                    iona_response = dialog[1].strip()
                    
                    # Format as conversation
                    text = f"Human: {user_input}\nIona: {iona_response}"
                    formatted_texts.append({"text": text})
            
            print(f"Formatted {len(formatted_texts)} training examples")
            
            # Create dataset
            dataset = Dataset.from_list(formatted_texts)
            
            # Tokenize
            def tokenize_function(examples):
                return self.tokenizer(
                    examples["text"], 
                    truncation=True, 
                    padding=True, 
                    max_length=512
                )
            
            tokenized_dataset = dataset.map(tokenize_function, batched=True)
            print("✅ Dataset prepared successfully!")
            
            return tokenized_dataset
            
        except Exception as e:
            print(f"❌ Error preparing dataset: {e}")
            return None
    
    def train_model(self, train_dataset, num_epochs=6, learning_rate=3e-5):
        """Train the model with the enhanced dataset."""
        try:
            print("Setting up training configuration...")
            
            # Training arguments
            training_args = TrainingArguments(
                output_dir=self.output_dir,
                overwrite_output_dir=True,
                num_train_epochs=num_epochs,
                per_device_train_batch_size=2,  # Small batch size for stability
                per_device_eval_batch_size=2,
                warmup_steps=50,
                logging_steps=20,
                save_steps=100,
                save_total_limit=2,
                prediction_loss_only=True,
                learning_rate=learning_rate,
                weight_decay=0.01,
                logging_dir=f"{self.output_dir}/logs",
                report_to=[],  # Disable reporting
                dataloader_pin_memory=False,
                fp16=False,  # Disable mixed precision for stability
            )
            
            # Data collator
            data_collator = DataCollatorForLanguageModeling(
                tokenizer=self.tokenizer,
                mlm=False,
            )
            
            # Initialize trainer
            trainer = Trainer(
                model=self.model,
                args=training_args,
                train_dataset=train_dataset,
                data_collator=data_collator,
            )
            
            print("🚀 Starting training...")
            print(f"Training for {num_epochs} epochs with {len(train_dataset)} examples")
            
            # Train the model
            trainer.train()
            
            # Save the model
            print("💾 Saving improved model...")
            trainer.save_model()
            self.tokenizer.save_pretrained(self.output_dir)
            
            # Save training info
            training_info = {
                "base_model": self.base_model,
                "training_date": datetime.now().isoformat(),
                "num_epochs": num_epochs,
                "learning_rate": learning_rate,
                "total_examples": len(train_dataset),
                "focus": "comprehensive_sexy_conversational",
                "description": "Comprehensive Iona - sexy, intelligent, conversational across many topics"
            }
            
            with open(f"{self.output_dir}/training_info.json", "w") as f:
                json.dump(training_info, f, indent=2)
            
            print("✅ Training completed successfully!")
            print(f"📁 Model saved to: {self.output_dir}")
            
            return True
            
        except Exception as e:
            print(f"❌ Training failed: {e}")
            return False
    
    def run_training(self):
        """Run the complete training process."""
        print("=" * 60)
        print("🎯 Simple Iona Conversational Trainer")
        print("=" * 60)
        
        # Load model
        if not self.load_model():
            return False
        
        # Prepare dataset
        train_dataset = self.prepare_dataset()
        if train_dataset is None:
            return False
        
        # Train model
        success = self.train_model(train_dataset)
        
        if success:
            print("\n" + "=" * 60)
            print("🎉 SUCCESS! Comprehensive Iona is ready!")
            print("=" * 60)
            print(f"📁 Model location: {self.output_dir}")
            print("🔧 Next steps:")
            print("1. Test with: python test_comprehensive_iona.py")
            print("2. This should be your best Iona model yet!")
            print("3. Sexy, intelligent, and conversational")
            print("=" * 60)
        
        return success

def main():
    """Main training function."""
    # Check if comprehensive data exists
    if not os.path.exists("comprehensive_sexy_data.json"):
        print("❌ Comprehensive training data not found!")
        print("Please run 'python create_comprehensive_data.py' first")
        return
    
    # Create trainer
    trainer = SimpleIonaTrainer()
    
    print("This will create a comprehensive sexy Iona model.")
    print("The process will:")
    print("- Start with fresh GPT-2 base model") 
    print("- Train with 45+ comprehensive sexy conversational examples")
    print("- Create 'iona_comprehensive_final' model")
    print()
    
    confirm = input("Start training? (y/n): ").lower()
    if confirm == 'y':
        trainer.run_training()
    else:
        print("Training cancelled.")

if __name__ == "__main__":
    main()
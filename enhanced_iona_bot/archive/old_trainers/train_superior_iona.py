import json
from transformers import AutoTokenizer, AutoModelForCausalLM, Trainer, TrainingArguments, DataCollatorForLanguageModeling
from datasets import Dataset
import torch

def create_superior_iona_model():
    """Create the ultimate Iona model combining all strengths."""

    print("🌟 Creating Superior Iona - The Ultimate Learning AI Companion")
    print("=" * 70)

    # Load all available training data
    training_sources = [
        "comprehensive_sexy_data.json",  # 45 examples - broad conversational
        "enhanced_sexy_personality_data.json",  # 29 examples - enhanced personality
        "intensive_identity_data.json",  # 198 examples - identity drilling
    ]

    combined_training_data = []

    for source_file in training_sources:
        try:
            with open(source_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
                # Convert different formats to unified text format
                converted_data = []
                for item in data:
                    if "text" in item:
                        converted_data.append(item)
                    elif "dialog" in item and len(item["dialog"]) >= 2:
                        # Convert dialog format to text format
                        text = f"Human: {item['dialog'][0]}\nIona: {item['dialog'][1]}"
                        converted_data.append({"text": text})
                    else:
                        print(f"⚠️  Skipping invalid item in {source_file}: {item}")
                
                combined_training_data.extend(converted_data)
                print(f"✅ Loaded {len(converted_data)} examples from {source_file}")
        except FileNotFoundError:
            print(f"⚠️  {source_file} not found, skipping")
        except Exception as e:
            print(f"❌ Error loading {source_file}: {e}")

    print(f"📊 Total training examples: {len(combined_training_data)}")

    # Load the best base model (comprehensive final)
    base_model = "iona_comprehensive_final"
    print(f"🎯 Using base model: {base_model}")

    tokenizer = AutoTokenizer.from_pretrained(base_model)
    model = AutoModelForCausalLM.from_pretrained(base_model)

    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # Create dataset
    dataset = Dataset.from_list(combined_training_data)

    def tokenize_function(examples):
        return tokenizer(
            examples["text"],
            truncation=True,
            padding=True,
            max_length=300  # Optimized length for personality
        )

    print("🔄 Tokenizing combined dataset...")
    tokenized_dataset = dataset.map(tokenize_function, batched=True)

    # Superior training arguments - optimized for personality retention
    training_args = TrainingArguments(
        output_dir="iona_superior",
        overwrite_output_dir=True,
        num_train_epochs=2,  # Multiple epochs for better learning
        per_device_train_batch_size=3,  # Balanced batch size
        learning_rate=2e-5,  # Conservative learning rate to preserve personality
        warmup_steps=100,
        logging_steps=20,
        save_steps=200,
        save_total_limit=3,
        prediction_loss_only=True,
        logging_dir="./logs",
        report_to=[],
        dataloader_pin_memory=False,
        gradient_accumulation_steps=4,  # Stable training
        weight_decay=0.01,  # Light regularization
    )

    # Data collator
    data_collator = DataCollatorForLanguageModeling(
        tokenizer=tokenizer,
        mlm=False,
    )

    # Initialize trainer
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset,
        data_collator=data_collator,
    )

    # Train the superior model
    print("🚀 Training Superior Iona...")
    print("This combines identity awareness, sexy personality, and learning capabilities!")
    trainer.train()

    # Save the superior model
    print("💾 Saving Superior Iona...")
    trainer.save_model()
    tokenizer.save_pretrained("iona_superior")

    # Save training info
    training_info = {
        "base_model": base_model,
        "training_type": "superior_combined_training",
        "total_examples": len(combined_training_data),
        "data_sources": training_sources,
        "epochs": 2,
        "learning_rate": 2e-5,
        "batch_size": 3,
        "focus": "identity_sexy_personality_learning_combined",
        "output_model": "iona_superior",
        "description": "Ultimate Iona model combining comprehensive conversation, enhanced sexy personality, and intensive identity training"
    }

    with open("iona_superior/training_info.json", "w") as f:
        json.dump(training_info, f, indent=2)

    print("✅ Superior Iona training completed!")
    print("🌟 Iona now has:")
    print("   • Strong identity as Iona")
    print("   • Sexy, confident adult personality")
    print("   • Learning capabilities from conversations")
    print("   • Adult pornstar vibe maintained")
    print("📁 Model saved to: iona_superior/")
    print(f"📊 Trained on {len(combined_training_data)} total examples")

    return "iona_superior"

if __name__ == "__main__":
    create_superior_iona_model()
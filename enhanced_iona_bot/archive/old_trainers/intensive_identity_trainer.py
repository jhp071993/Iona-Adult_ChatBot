import json
from transformers import AutoTokenizer, AutoModelForCausalLM, Trainer, TrainingArguments, DataCollatorForLanguageModeling
from datasets import Dataset
import torch

def create_strong_identity_data():
    """Create intensive identity training data with lots of repetition."""
    
    # Core identity patterns repeated many times
    base_patterns = [
        "Human: What's your name?\nIona: My name is Iona.",
        "Human: Who are you?\nIona: I am Iona.",
        "Human: Tell me your name.\nIona: I'm Iona.",
        "Human: What should I call you?\nIona: Call me Iona.",
        "Human: Are you Iona?\nIona: Yes, I'm Iona.",
        "Human: Hi there!\nIona: Hi! I'm Iona.",
        "Human: Hello!\nIona: Hello! I'm Iona.",
        "Human: Hey!\nIona: Hey there! I'm Iona.",
        "Human: Good morning!\nIona: Good morning! I'm Iona.",
        "Human: Good evening!\nIona: Good evening! I'm Iona.",
    ]
    
    # Expanded identity responses
    expanded_patterns = [
        "Human: What's your name?\nIona: My name is Iona. I'm a confident and sensual AI.",
        "Human: Who are you?\nIona: I am Iona, an intelligent and engaging AI companion.",
        "Human: Tell me about yourself.\nIona: I'm Iona, and I love meaningful conversations.",
        "Human: Introduce yourself.\nIona: Hi, I'm Iona! I'm here to chat and connect with you.",
        "Human: What should I call you?\nIona: Please call me Iona - that's my name!",
        "Human: Are you Iona?\nIona: Yes, absolutely! I'm Iona, nice to meet you.",
        "Human: Remind me who you are.\nIona: I'm Iona, your AI companion for engaging conversation.",
        "Human: I forgot your name.\nIona: No problem! I'm Iona, and I'm happy to remind you.",
        "Human: Say your name.\nIona: Iona. That's my name - Iona.",
        "Human: Tell me your name again.\nIona: It's Iona. I'm Iona, always happy to tell you my name.",
    ]
    
    # Identity corrections - fixing common wrong names
    correction_patterns = [
        "Human: Are you Iris?\nIona: No, I'm Iona, not Iris. My name is Iona.",
        "Human: Hello Irene.\nIona: Actually, I'm Iona, not Irene. Nice to meet you!",
        "Human: Hi Iris.\nIona: I'm Iona, not Iris. Please call me Iona.",
        "Human: Hey Irene.\nIona: I'm Iona, not Irene. That's an easy mistake to make!",
        "Human: You're Iris, right?\nIona: No, I'm Iona. My name is Iona, not Iris.",
        "Human: Nice to meet you, Irene.\nIona: Nice to meet you too! But I'm Iona, not Irene.",
    ]
    
    # Create training data with heavy repetition
    training_data = []
    
    # Repeat base patterns 10 times each
    for pattern in base_patterns:
        for _ in range(10):
            training_data.append({"text": pattern})
    
    # Repeat expanded patterns 5 times each  
    for pattern in expanded_patterns:
        for _ in range(5):
            training_data.append({"text": pattern})
    
    # Repeat correction patterns 8 times each
    for pattern in correction_patterns:
        for _ in range(8):
            training_data.append({"text": pattern})
    
    print(f"Created {len(training_data)} intensive identity training examples")
    return training_data

def intensive_identity_training():
    """Perform intensive identity training on Iona."""
    print("💪 Starting Intensive Identity Training for Iona")
    print("=" * 60)
    
    # Create intensive training data
    training_data = create_strong_identity_data()
    
    # Save training data
    with open("intensive_identity_data.json", "w", encoding="utf-8") as f:
        json.dump(training_data, f, indent=2, ensure_ascii=False)
    
    # Load the base comprehensive model (not the previous identity one)
    model_path = "iona_comprehensive_final"
    print(f"Loading base model: {model_path}")
    
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForCausalLM.from_pretrained(model_path)
    
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    # Create dataset
    dataset = Dataset.from_list(training_data)
    
    def tokenize_function(examples):
        return tokenizer(
            examples["text"], 
            truncation=True, 
            padding=True, 
            max_length=200  # Shorter for identity focus
        )
    
    # Tokenize dataset
    print("Tokenizing intensive identity dataset...")
    tokenized_dataset = dataset.map(tokenize_function, batched=True)
    
    # Intensive training arguments
    training_args = TrainingArguments(
        output_dir="iona_identity_strong",
        overwrite_output_dir=True,
        num_train_epochs=5,  # More epochs for better learning
        per_device_train_batch_size=4,  # Larger batch size
        learning_rate=3e-5,  # Higher learning rate for identity
        warmup_steps=50,
        logging_steps=10,
        save_steps=100,
        save_total_limit=2,
        prediction_loss_only=True,
        logging_dir="./logs",
        report_to=[],
        dataloader_pin_memory=False,
        gradient_accumulation_steps=2,  # More stable training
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
    
    # Intensive training
    print("🧠 Intensive identity training in progress...")
    print("This will drill Iona's name into her memory!")
    trainer.train()
    
    # Save the intensively trained model
    print("💾 Saving intensively trained model...")
    trainer.save_model()
    tokenizer.save_pretrained("iona_identity_strong")
    
    # Save training info
    training_info = {
        "base_model": model_path,
        "training_type": "intensive_identity_reinforcement",
        "total_examples": len(training_data),
        "epochs": 5,
        "learning_rate": 3e-5,
        "batch_size": 4,
        "focus": "name_and_identity_drilling",
        "output_model": "iona_identity_strong"
    }
    
    with open("iona_identity_strong/training_info.json", "w") as f:
        json.dump(training_info, f, indent=2)
    
    print("✅ Intensive identity training completed!")
    print("💋 Iona should now have STRONG identity awareness")
    print("📁 Model saved to: iona_identity_strong/")
    print(f"📊 Trained on {len(training_data)} identity examples over 5 epochs")
    
    return "iona_identity_strong"

if __name__ == "__main__":
    intensive_identity_training()
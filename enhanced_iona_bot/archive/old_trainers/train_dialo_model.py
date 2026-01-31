from datasets import load_dataset
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    Trainer,
    TrainingArguments,
    DataCollatorForLanguageModeling
)

# Load tokenizer and model
model_path = "./fine_tuned_iona_model"
tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoModelForCausalLM.from_pretrained(model_path)

tokenizer.pad_token = tokenizer.eos_token  # make sure pad_token is defined

# Load dataset and strip labels
dataset = load_dataset("Intuit-GenSRF/sexting-nsfw-adultconten", split="train")
dataset = dataset.remove_columns(["labels"])  # remove non-tokenizable field

# Preprocess and tokenize
def preprocess(example):
    encoded = tokenizer(
        example["text"],
        padding="max_length",
        truncation=True,
        max_length=128
    )
    encoded["labels"] = encoded["input_ids"].copy()  # causal LM expects labels
    return encoded

tokenized_dataset = dataset.map(preprocess, remove_columns=["text"])

# Setup training
data_collator = DataCollatorForLanguageModeling(
    tokenizer=tokenizer,
    mlm=False
)

training_args = TrainingArguments(
    output_dir="./fine_tuned_iona_v2",
    overwrite_output_dir=True,
    num_train_epochs=3,
    per_device_train_batch_size=8,
    save_steps=50,
    save_total_limit=2,
    logging_dir="./logs",
    logging_steps=10
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_dataset,
    data_collator=data_collator,
    tokenizer=tokenizer
)

trainer.train()

# Save results
model.save_pretrained("fine_tuned_iona_v2")
tokenizer.save_pretrained("fine_tuned_iona_v2")

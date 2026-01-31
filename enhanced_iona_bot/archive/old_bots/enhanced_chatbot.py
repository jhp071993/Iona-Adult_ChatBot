import json
import os
import logging
from datetime import datetime
from transformers import pipeline, AutoModelForCausalLM, AutoTokenizer
from enhanced_iona_bot.huggingface_trainer import HuggingFaceTrainer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnhancedIonaBot:
    def __init__(self, model_name="microsoft/DialoGPT-small", config_file="bot_config.json"):
        """Initialize the enhanced chatbot with Hugging Face support."""
        self.config_file = config_file
        self.config = self.load_config()

        self.model_name = model_name
        print(f"Loading model: {model_name}...")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(model_name)
        self.generator = pipeline(
            "text-generation",
            model=self.model,
            tokenizer=self.tokenizer,
            pad_token_id=self.tokenizer.eos_token_id,
            max_new_tokens=150,      # You can adjust this later
            temperature=0.8,         # Higher = more creative, lower = more deterministic
            top_p=0.95,
            top_k=50, # Nucleus sampling for diversity
            do_sample=True           # Needed for randomness
        )
        print("Model loaded!")

        self.hf_trainer = HuggingFaceTrainer(generator_pipeline=self.generator)
        self.conversation_log = []

    def load_config(self):
        """Load configuration from JSON file."""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Error loading config: {e}. Using defaults.")

        # Default configuration
        default_config = {
            "model_name": "microsoft/DialoGPT-small",
            "training_data_file": "custom_training_data.json"
        }

        self.save_config(default_config)
        return default_config

    def save_config(self, config):
        """Save configuration to JSON file."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=4)
        except Exception as e:
            logger.error(f"Error saving config: {e}")

    def train_bot_comprehensive(self):
        """Comprehensive training with Hugging Face datasets."""
        print("\n=== Training Menu ===")
        print("1. Train with Hugging Face dataset")
        print("2. Explore dataset structure first")

        choice = input("Enter your choice (1-2): ").strip()

        if choice == "1":
            self._train_with_huggingface_dataset()
        elif choice == "2":
            dataset_name = input("Enter the Hugging Face dataset name to explore: ").strip()
            if dataset_name:
                self.hf_trainer.explore_dataset_structure(dataset_name)
        else:
            print("Invalid choice. Skipping training.")

    def _train_with_huggingface_dataset(self):
        """Train with Hugging Face dataset."""
        dataset_name = "Maxx0/sexting-nsfw-adultconten"
        max_samples = 500
        success = self.hf_trainer.train_with_huggingface_data(dataset_name, max_samples)

        if not dataset_name:
            print("No dataset name provided. Skipping training.")
            return

        print(f"\nTraining with dataset: {dataset_name}")
        success = self.hf_trainer.train_with_huggingface_data(dataset_name, max_samples)

        if success:
            print("Hugging Face dataset training loaded successfully!")
        else:
            print("Hugging Face dataset loading failed!")

    def get_response(self, user_input):
        """Generate response using conversation context."""
        try:
            # Add the current input to conversation log
            self.conversation_log.append({"role": "user", "text": user_input})

            # Build conversation history
            past_dialogue = ""
            for turn in self.conversation_log[-4:]:  # only keep last 4 exchanges
                role = "You" if turn["role"] == "user" else "Iona"
                past_dialogue += f"{role}: {turn['text']}\n"
            prompt = past_dialogue + "Iona:"

            # Generate response
            result = self.generator(prompt, max_new_tokens=100)[0]['generated_text']
            response = result[len(prompt):].strip()

            # Save bot response
            self.conversation_log.append({"role": "bot", "text": response})
            return response
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "Sorry, I encountered an error. Please try again."


    def interactive_chat(self):
        """Start an interactive chat session."""
        print("=" * 60)
        print("Welcome to Enhanced Iona Bot with Hugging Face Integration!")
        print("Commands:")
        print("  'quit', 'exit', 'bye' - End conversation")
        print("  'retrain' - Start training process")
        print("=" * 60)

        while True:
            try:
                user_input = input("\nYou: ").strip()

                if not user_input:
                    continue

                if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                    print("Iona: Goodbye! Thanks for chatting with me!")
                    break
                elif user_input.lower() == 'retrain':
                    self.train_bot_comprehensive()
                    continue

                response = self.get_response(user_input)
                print(f"Iona: {response}")

            except KeyboardInterrupt:
                print("\nIona: Goodbye!")
                break

def main():
    """Main entry point."""
    bot = EnhancedIonaBot()

    print("Enhanced Iona Bot with Hugging Face Dataset Integration")
    print("1. Start chatting immediately")
    print("2. Train bot first, then chat")

    choice = input("Enter your choice (1-2): ").strip()

    if choice == "2":
        bot.train_bot_comprehensive()

    bot.interactive_chat()

if __name__ == "__main__":
    main()
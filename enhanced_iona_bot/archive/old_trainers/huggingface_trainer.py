from datasets import load_dataset
import json
import logging

logger = logging.getLogger(__name__)

class HuggingFaceTrainer:
    def __init__(self, generator_pipeline=None):
        """
        Initialize with a Hugging Face generation pipeline.
        This can be a transformers.pipeline("text-generation", ...)
        """
        self.generator = generator_pipeline
        self.conversations = []

    def explore_dataset_structure(self, dataset_name):
        """Explore the structure of a dataset to understand its format."""
        try:
            print(f"Exploring dataset: {dataset_name}")
            ds = load_dataset(dataset_name)
            
            print(f"Available splits: {list(ds.keys())}")
            first_split = list(ds.keys())[0]
            print(f"Using split: {first_split}")
            print(f"Dataset size: {len(ds[first_split])}")
            
            for i in range(min(3, len(ds[first_split]))):
                example = ds[first_split][i]
                print(f"\nExample {i+1}:")
                print(f"Fields: {list(example.keys())}")
                for key, value in example.items():
                    print(f"  {key}: {value}")
                    
        except Exception as e:
            print(f"Error exploring dataset: {e}")

    def load_custom_dataset(self, dataset_name, max_samples=500):
        """Load conversations from Hugging Face dataset."""
        try:
            print(f"Loading dataset: {dataset_name}")
            ds = load_dataset(dataset_name)
            conversations = []
            count = 0

            split_to_use = list(ds.keys())[0]

            for example in ds[split_to_use]:
                if count >= max_samples:
                    break

                user_input = example.get('text', '')

                bot_response = example.get('response', '') or example.get('reply', '')

                if not user_input or not bot_response:
                    text_fields = [k for k, v in example.items() if isinstance(v, str)]
                    if len(text_fields) >= 2:
                        user_input = example.get(text_fields[0], '')
                        bot_response = example.get(text_fields[1], '')

                user_input = str(user_input).strip()
                bot_response = str(bot_response).strip()

                if user_input and bot_response:
                    conversations.append([user_input, bot_response])
                    count += 1

            self.conversations = conversations
            print(f"Loaded {len(conversations)} conversation pairs.")
            return conversations

        except Exception as e:
            logger.error(f"Error loading dataset {dataset_name}: {e}")
            return []

    def train_with_huggingface_data(self, dataset_name, max_samples=500):
        """Load conversations and store them for response generation or fine-tuning."""
        print("Exploring dataset structure...")
        self.explore_dataset_structure(dataset_name)

        print(f"Loading up to {max_samples} samples...")
        loaded = self.load_custom_dataset(dataset_name, max_samples)

        if not loaded:
            logger.warning("No conversations were loaded.")
            return False

        print(f"Ready to use {len(loaded)} conversation pairs.")
        return True

    def generate_response(self, prompt, max_length=100):
        """Use the Hugging Face model to generate a response to the user input."""
        if not self.generator:
            logger.error("No text generation pipeline initialized.")
            return "Error: No generator available."

        outputs = self.generator(prompt, max_length=max_length, do_sample=True, top_k=50)
        return outputs[0]['generated_text']

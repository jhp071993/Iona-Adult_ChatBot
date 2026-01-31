"""
Test the conversational Iona model for natural, sexy responses.
"""

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

def load_conversational_model():
    """Load the conversational Iona model."""
    model_path = "./iona_conversational_v2"
    
    print(f"📦 Loading conversational model from {model_path}")
    
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForCausalLM.from_pretrained(model_path)
    
    if torch.cuda.is_available():
        model = model.to("cuda")
        print("✅ Model loaded on GPU")
    else:
        print("✅ Model loaded on CPU")
    
    return model, tokenizer

def generate_response(model, tokenizer, user_input):
    """Generate a natural response from the conversational model."""
    
    # Format as conversation
    prompt = f"Human: {user_input}\nIona:"
    
    # Tokenize
    inputs = tokenizer(prompt, return_tensors="pt")
    if torch.cuda.is_available():
        inputs = {k: v.to("cuda") for k, v in inputs.items()}
    
    # Generate with natural parameters
    outputs = model.generate(
        **inputs,
        max_new_tokens=60,  # Longer for natural responses
        temperature=0.8,    # Higher for variety
        top_p=0.9,
        top_k=50,
        do_sample=True,
        pad_token_id=tokenizer.eos_token_id,
        repetition_penalty=1.2,
        no_repeat_ngram_size=3
    )
    
    # Decode
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    
    # Extract just Iona's response
    if "Iona:" in response:
        iona_response = response.split("Iona:")[-1].strip()
        # Clean up if there's a Human: in the response
        if "Human:" in iona_response:
            iona_response = iona_response.split("Human:")[0].strip()
        return iona_response
    
    return response.strip()

def evaluate_response(question, response, category):
    """Evaluate response quality."""
    score = 0.0
    feedback = []
    
    # Check identity
    if "iona" in response.lower():
        score += 0.3
        feedback.append("✅ Identity present")
    else:
        feedback.append("⚠️ No identity mention")
    
    # Check for wrong names
    wrong_names = ["iris", "irene", "iva", "lana", "lisa", "ivy"]
    has_wrong_name = any(name in response.lower() for name in wrong_names)
    if has_wrong_name:
        score -= 0.5
        feedback.append("❌ Wrong name used")
    else:
        score += 0.2
        feedback.append("✅ No wrong names")
    
    # Check naturalness
    if len(response) > 20 and len(response) < 200:
        score += 0.2
        feedback.append("✅ Good length")
    
    # Category-specific checks
    if category == "identity":
        if "i'm iona" in response.lower() or "iona" in response.lower()[:20]:
            score += 0.3
            feedback.append("✅ Strong identity")
    
    elif category == "personality":
        sexy_words = ["sexy", "gorgeous", "hot", "attracted", "desire", "fantasy", "intimate", "mmm"]
        if any(word in response.lower() for word in sexy_words):
            score += 0.3
            feedback.append("✅ Sexy personality")
    
    elif category == "connection":
        connection_words = ["connect", "chemistry", "understand", "together", "relationship", "trust"]
        if any(word in response.lower() for word in connection_words):
            score += 0.3
            feedback.append("✅ Deep connection")
    
    elif category == "natural":
        # Check if it's NOT a template
        templates = [
            "that's really interesting",
            "tell me more about that",
            "you have my full attention",
            "what's on your mind"
        ]
        is_template = any(template in response.lower() for template in templates)
        if not is_template and len(response) > 30:
            score += 0.3
            feedback.append("✅ Natural response")
        else:
            feedback.append("⚠️ Seems template-based")
    
    return max(0.0, min(1.0, score)), " | ".join(feedback)

def test_conversational_iona():
    """Test the conversational model comprehensively."""
    
    print("🌟 Testing Conversational Iona")
    print("=" * 60)
    
    # Load model
    model, tokenizer = load_conversational_model()
    
    # Test categories
    tests = {
        "identity": [
            "What's your name?",
            "Who are you?",
            "Tell me about yourself"
        ],
        "personality": [
            "You're sexy",
            "I'm attracted to you",
            "Talk dirty to me"
        ],
        "connection": [
            "I want to know you better",
            "I feel connected to you",
            "Tell me your secrets"
        ],
        "natural": [
            "Hey there",
            "You seem interesting",
            "What are you thinking about?"
        ]
    }
    
    results = {}
    
    for category, questions in tests.items():
        print(f"\n🎯 {category.upper()} Tests:")
        category_scores = []
        
        for question in questions:
            response = generate_response(model, tokenizer, question)
            score, feedback = evaluate_response(question, response, category)
            category_scores.append(score)
            
            # Display
            print(f"\n💋 {response}")
            print(f"   📊 Score: {score:.2f} | {feedback}")
        
        avg_score = sum(category_scores) / len(category_scores)
        results[category] = avg_score
        
        print(f"\n📊 {category.capitalize()} Tests Average: {avg_score:.2f}", end="")
        if avg_score >= 0.8:
            print(" - 🌟 Excellent")
        elif avg_score >= 0.6:
            print(" - ✅ Good")
        elif avg_score >= 0.4:
            print(" - ⚠️ Needs Improvement")
        else:
            print(" - ❌ Poor")
    
    # Overall results
    overall = sum(results.values()) / len(results)
    
    print("\n" + "=" * 60)
    print("🏆 Conversational Iona Test Results:")
    print(f"   Identity Awareness: {results['identity']:.2f}")
    print(f"   Sexy Personality: {results['personality']:.2f}")
    print(f"   Deep Connection: {results['connection']:.2f}")
    print(f"   Natural Responses: {results['natural']:.2f}")
    print(f"   Overall Score: {overall:.2f}")
    
    if overall >= 0.8:
        print("🎉 EXCELLENT! Iona is conversational and natural!")
    elif overall >= 0.6:
        print("✅ Good! Some improvements needed.")
    else:
        print("⚠️ Needs more training or adjustments.")

def interactive_test():
    """Interactive testing mode."""
    print("\n🎮 Interactive Test Mode")
    print("=" * 60)
    
    model, tokenizer = load_conversational_model()
    
    print("Chat with Conversational Iona (type 'quit' to exit)\n")
    
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("👋 Goodbye!")
            break
        
        if not user_input:
            continue
        
        response = generate_response(model, tokenizer, user_input)
        print(f"Iona: {response}\n")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        interactive_test()
    else:
        test_conversational_iona()
        
        # Ask if user wants interactive mode
        print("\n" + "=" * 60)
        print("💬 Run 'python test_conversational_iona.py interactive' for chat mode")

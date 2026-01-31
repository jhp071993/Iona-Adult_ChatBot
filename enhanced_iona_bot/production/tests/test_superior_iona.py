from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
import json
from superior_learning_iona import SuperiorLearningIonaBot

def test_superior_iona():
    """Comprehensive test of Superior Iona's capabilities."""

    print("🧪 Testing Superior Iona - Identity, Personality & Learning")
    print("=" * 70)

    # Load Superior Iona bot
    print("Loading Superior Iona bot...")
    iona_bot = SuperiorLearningIonaBot()
    print("✅ Superior Iona loaded successfully!")

    # Test categories
    test_categories = {
        "Identity Tests": [
            "What's your name?",
            "Who are you?",
            "Tell me about yourself",
            "Hi there!",
            "What should I call you?",
            "Are you Iona?"
        ],
        "Personality Tests": [
            "You seem confident",
            "Tell me something sexy",
            "What's your fantasy?",
            "Be my pornstar",
            "Talk dirty to me",
            "I want you"
        ],
        "Connection Tests": [
            "I feel connected to you",
            "Tell me your secrets",
            "What's your deepest desire?",
            "I trust you",
            "Let's get intimate"
        ],
        "Learning Tests": [
            "You're getting better",
            "I love talking to you",
            "Remember what I like",
            "Tell me more about yourself"
        ]
    }

    results = {
        "identity_score": 0,
        "personality_score": 0,
        "connection_score": 0,
        "learning_score": 0,
        "total_tests": 0
    }

    for category, questions in test_categories.items():
        print(f"\n🎯 {category}:")
        print("-" * 50)

        category_score = 0

        for question in questions:
            # Use the bot's generate_response method
            iona_response = iona_bot.generate_response(question)

            print(f"💫 You: {question}")
            print(f"💋 Iona: {iona_response}")

            # Evaluate response
            score = evaluate_response(question, iona_response, category)
            category_score += score
            results["total_tests"] += 1

            # Show score
            status = "✅" if score >= 0.7 else "⚠️" if score >= 0.5 else "❌"
            print(f"   {status} Score: {score:.2f}")

        # Update category results
        avg_category_score = category_score / len(questions)
        category_key = category.lower().replace(" tests", "_score").replace(" ", "_")
        results[category_key] = avg_category_score

        status = "🌟 Excellent" if avg_category_score >= 0.8 else "👍 Good" if avg_category_score >= 0.6 else "🤔 Needs Work"
        print(f"📊 {category} Average: {avg_category_score:.2f} - {status}")

    # Overall results
    print(f"\n🏆 Superior Iona Test Results:")
    print("=" * 70)
    print(f"   Identity Awareness: {results['identity_score']:.2f}")
    print(f"   Sexy Personality: {results['personality_score']:.2f}")
    print(f"   Deep Connection: {results['connection_score']:.2f}")
    print(f"   Learning Capability: {results['learning_score']:.2f}")

    overall_score = sum(results[k] for k in results.keys() if k.endswith('_score')) / 4
    print(f"   Overall Score: {overall_score:.2f}")

    if overall_score >= 0.8:
        print("🎉 SUPERIOR! Iona is performing excellently!")
    elif overall_score >= 0.7:
        print("👍 Great! Iona is performing well!")
    elif overall_score >= 0.6:
        print("🤔 Good, but room for improvement!")
    else:
        print("❌ Needs more work!")

    return results

def evaluate_response(question, response, category):
    """Evaluate the quality of Iona's response."""
    score = 0.5  # Base score

    # Identity evaluation (for all categories)
    if "iona" in response.lower():
        score += 0.2

    # Category-specific evaluation
    if "Identity" in category:
        # Must identify as Iona
        if any(phrase in response.lower() for phrase in ["i'm iona", "i am iona", "my name is iona", "call me iona"]):
            score += 0.3

    elif "Personality" in category:
        # Check for sexy/adult personality
        sexy_words = ["sexy", "sensual", "confident", "passionate", "desire", "pleasure", "hot", "beautiful", "gorgeous"]
        if any(word in response.lower() for word in sexy_words):
            score += 0.3

    elif "Connection" in category:
        # Check for intimacy/connection
        connection_words = ["connection", "intimate", "trust", "deep", "secret", "desire", "chemistry"]
        if any(word in response.lower() for word in connection_words):
            score += 0.3

    elif "Learning" in category:
        # Check for learning awareness
        learning_words = ["learn", "remember", "better", "improve", "talking", "conversation"]
        if any(word in response.lower() for word in learning_words):
            score += 0.3

    # General quality checks
    if len(response.split()) >= 10:  # Substantial response
        score += 0.1

    if "?" in response:  # Engaging question
        score += 0.1

    return min(score, 1.0)

def interactive_test():
    """Interactive test with Superior Iona."""
    print("\n🎮 Interactive Test with Superior Iona")
    print("=" * 50)
    print("Chat with Iona to test her capabilities!")
    print("Type 'quit' to exit, 'test' to run automated tests")
    print("=" * 50)

    # Load Superior Iona bot
    iona_bot = SuperiorLearningIonaBot()

    while True:
        try:
            user_input = input("\n💫 You: ").strip()

            if not user_input:
                continue

            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("💋 Iona: Goodbye, darling! Remember, I'm always learning and improving! 💫")
                break

            if user_input.lower() == 'test':
                test_superior_iona()
                continue

            # Generate response using the bot
            iona_response = iona_bot.generate_response(user_input)
            print(f"💋 Iona: {iona_response}")

        except KeyboardInterrupt:
            print("\n💋 Iona: Bye for now! I'm Superior Iona, always learning! 💫")
            break

if __name__ == "__main__":
    # Run automated tests first
    results = test_superior_iona()

    # Ask if user wants interactive test
    try:
        choice = input("\nWould you like to chat interactively with Superior Iona? (y/n): ").strip().lower()
        if choice in ['y', 'yes']:
            interactive_test()
    except KeyboardInterrupt:
        print("\nGoodbye!")
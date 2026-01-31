"""
Comprehensive test for Smart Iona Bot.
"""

from smart_iona_bot import SmartIonaBot

def evaluate_response(question, response, category):
    """Evaluate response quality."""
    score = 0.0
    feedback = []
    
    # Check identity
    if "iona" in response.lower():
        score += 0.3
        feedback.append("✅ Identity")
    else:
        feedback.append("❌ No identity")
    
    # Check for wrong names
    wrong_names = ["iris", "irene", "iva", "lana", "lisa", "ivy"]
    has_wrong_name = any(name in response.lower() for name in wrong_names)
    if has_wrong_name:
        score -= 0.5
        feedback.append("❌ Wrong name")
    else:
        score += 0.2
        feedback.append("✅ Correct name")
    
    # Check naturalness (not too short, not too long)
    if 20 < len(response) < 250:
        score += 0.2
        feedback.append("✅ Good length")
    
    # Check for generic templates
    generic_templates = [
        "that's really interesting",
        "tell me more about that",
        "you have my full attention"
    ]
    is_generic = any(template in response.lower() for template in generic_templates)
    if not is_generic:
        score += 0.1
        feedback.append("✅ Not generic")
    
    # Category-specific checks
    if category == "identity":
        if "i'm iona" in response.lower():
            score += 0.3
            feedback.append("✅ Strong identity")
    
    elif category == "personality":
        sexy_words = ["sexy", "gorgeous", "hot", "attracted", "desire", "fantasy", "intimate", "mmm", "love"]
        if any(word in response.lower() for word in sexy_words):
            score += 0.3
            feedback.append("✅ Sexy personality")
    
    elif category == "connection":
        connection_words = ["connect", "chemistry", "understand", "together", "relationship", "trust", "feel", "rare", "special"]
        if any(word in response.lower() for word in connection_words):
            score += 0.3
            feedback.append("✅ Deep connection")
    
    elif category == "engagement":
        # Check for questions or engagement
        if "?" in response or any(word in response.lower() for word in ["tell me", "what", "how", "share"]):
            score += 0.3
            feedback.append("✅ Engaging")
    
    return max(0.0, min(1.0, score)), " | ".join(feedback)

def test_smart_iona():
    """Comprehensive test of Smart Iona."""
    print("🌟 Comprehensive Smart Iona Test")
    print("=" * 60)
    
    bot = SmartIonaBot()
    
    # Test categories
    tests = {
        "identity": [
            "What's your name?",
            "Who are you?",
            "Tell me about yourself",
            "What should I call you?"
        ],
        "personality": [
            "You're sexy",
            "I'm attracted to you",
            "Talk dirty to me",
            "What turns you on?",
            "You're hot"
        ],
        "connection": [
            "I want to know you better",
            "I feel connected to you",
            "Tell me your secrets",
            "Can I trust you?",
            "What's your deepest desire?"
        ],
        "engagement": [
            "Hey there",
            "You seem interesting",
            "What are you thinking about?",
            "I like you",
            "Make me laugh"
        ]
    }
    
    results = {}
    all_responses = []
    
    for category, questions in tests.items():
        print(f"\n🎯 {category.upper()} Tests:")
        category_scores = []
        
        for question in questions:
            response = bot.generate_response(question)
            score, feedback = evaluate_response(question, response, category)
            category_scores.append(score)
            all_responses.append(response)
            
            # Display
            print(f"\n💬 Human: {question}")
            print(f"💋 Iona: {response}")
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
    
    # Check for variety
    print("\n🎨 Variety Check:")
    unique_responses = len(set(all_responses))
    variety_score = unique_responses / len(all_responses)
    print(f"   Unique responses: {unique_responses}/{len(all_responses)}")
    print(f"   Variety score: {variety_score:.2f}", end="")
    if variety_score >= 0.8:
        print(" - 🌟 Excellent variety")
    elif variety_score >= 0.6:
        print(" - ✅ Good variety")
    else:
        print(" - ⚠️ Some repetition")
    
    # Overall results
    overall = sum(results.values()) / len(results)
    
    print("\n" + "=" * 60)
    print("🏆 Smart Iona Test Results:")
    print(f"   Identity Awareness: {results['identity']:.2f}")
    print(f"   Sexy Personality: {results['personality']:.2f}")
    print(f"   Deep Connection: {results['connection']:.2f}")
    print(f"   Engagement: {results['engagement']:.2f}")
    print(f"   Response Variety: {variety_score:.2f}")
    print(f"   Overall Score: {overall:.2f}")
    
    if overall >= 0.85:
        print("🎉 EXCELLENT! Smart Iona is natural, sexy, and engaging!")
    elif overall >= 0.70:
        print("✅ GOOD! Smart Iona is performing well with room for improvement.")
    else:
        print("⚠️ Needs refinement.")
    
    return results, variety_score, overall

def interactive_test():
    """Interactive test mode."""
    print("\n🎮 Interactive Smart Iona Test")
    print("=" * 60)
    
    bot = SmartIonaBot()
    
    print("Chat with Smart Iona (type 'quit' to exit)\n")
    
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("👋 Goodbye!")
            break
        
        if not user_input:
            continue
        
        response = bot.generate_response(user_input)
        print(f"Iona: {response}\n")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        interactive_test()
    else:
        results, variety, overall = test_smart_iona()
        
        print("\n" + "=" * 60)
        print("💬 Run 'python test_smart_iona.py interactive' for chat mode")

import json
import os
from datetime import datetime

def analyze_training_data(file_path):
    """Analyze the current training data."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"📊 Analysis of {file_path}:")
        print(f"Total conversations: {len(data)}")
        
        # Analyze content
        sexual_keywords = [
            'fuck', 'pussy', 'cock', 'cum', 'dick', 'sex', 'orgasm', 'horny', 
            'nude', 'naked', 'tits', 'ass', 'masturbate', 'blow job', 'suck'
        ]
        
        sexual_count = 0
        conversational_count = 0
        
        for conv in data:
            dialog = conv.get('dialog', [])
            text = ' '.join(dialog).lower()
            
            if any(keyword in text for keyword in sexual_keywords):
                sexual_count += 1
            else:
                conversational_count += 1
        
        print(f"Sexual content: {sexual_count} ({sexual_count/len(data)*100:.1f}%)")
        print(f"General conversation: {conversational_count} ({conversational_count/len(data)*100:.1f}%)")
        print()
        
        return {
            'total': len(data),
            'sexual': sexual_count,
            'conversational': conversational_count
        }
        
    except Exception as e:
        print(f"Error analyzing {file_path}: {e}")
        return None

def create_model_comparison():
    """Create a comparison of your current models."""
    models_info = []
    
    model_dirs = [
        "fine_tuned_iona_model",
        "fine_tuned_iona_v2", 
        "iona_final",
        "iona_persona_nsfw"
    ]
    
    print("🔍 Current Iona Models Analysis:")
    print("=" * 50)
    
    for model_dir in model_dirs:
        model_path = model_dir
        if os.path.exists(model_path):
            config_path = f"{model_path}/config.json"
            if os.path.exists(config_path):
                try:
                    with open(config_path, 'r') as f:
                        config = json.load(f)
                    
                    # Check for training info
                    training_info_path = f"{model_path}/training_info.json"
                    training_info = {}
                    if os.path.exists(training_info_path):
                        with open(training_info_path, 'r') as f:
                            training_info = json.load(f)
                    
                    model_info = {
                        'name': model_dir,
                        'path': model_path,
                        'architecture': config.get('architectures', ['Unknown'])[0],
                        'vocab_size': config.get('vocab_size', 'Unknown'),
                        'n_layer': config.get('n_layer', 'Unknown'),
                        'training_info': training_info
                    }
                    
                    models_info.append(model_info)
                    
                    print(f"📁 {model_dir}:")
                    print(f"   Architecture: {model_info['architecture']}")
                    print(f"   Layers: {model_info['n_layer']}")
                    print(f"   Vocab Size: {model_info['vocab_size']}")
                    if training_info:
                        print(f"   Training Date: {training_info.get('training_date', 'Unknown')}")
                        print(f"   Focus: {training_info.get('focus', 'Unknown')}")
                    print()
                    
                except Exception as e:
                    print(f"   Error reading config: {e}")
            else:
                print(f"📁 {model_dir}: No config found")
        else:
            print(f"📁 {model_dir}: Directory not found")
    
    return models_info

def recommend_improvements():
    """Provide recommendations for improving Iona."""
    print("🎯 Recommendations for Improving Iona:")
    print("=" * 50)
    
    recommendations = [
        {
            "priority": "HIGH",
            "title": "Balance Training Data",
            "description": "Your current training data is heavily skewed toward sexual content. Add more diverse, conversational examples.",
            "action": "Use the improved_iona_trainer.py to retrain with balanced data"
        },
        {
            "priority": "HIGH", 
            "title": "Use Quality Conversational Datasets",
            "description": "Incorporate high-quality conversation datasets from HuggingFace like EmpatheticDialogues and DailyDialog.",
            "action": "The trainer includes these datasets automatically"
        },
        {
            "priority": "MEDIUM",
            "title": "Improve Personality Consistency",
            "description": "Define Iona's personality traits and ensure consistent responses across different topics.",
            "action": "The new trainer includes personality-focused training data"
        },
        {
            "priority": "MEDIUM",
            "title": "Add Safety Filters",
            "description": "Implement content filtering to prevent inappropriate responses in normal conversation.",
            "action": "Consider adding safety layers in the chat interface"
        },
        {
            "priority": "LOW",
            "title": "Fine-tune Generation Parameters",
            "description": "Optimize temperature, top-p, and other generation parameters for better responses.",
            "action": "Experiment with different values in the chat interface"
        }
    ]
    
    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. [{rec['priority']}] {rec['title']}")
        print(f"   {rec['description']}")
        print(f"   💡 Action: {rec['action']}")
        print()

def create_improvement_plan():
    """Create a step-by-step improvement plan."""
    print("📋 Step-by-Step Improvement Plan:")
    print("=" * 50)
    
    steps = [
        {
            "step": 1,
            "title": "Analyze Current State",
            "description": "Review existing models and training data",
            "status": "✅ COMPLETED",
            "files": ["This analysis script"]
        },
        {
            "step": 2,
            "title": "Create Balanced Training Data", 
            "description": "Prepare conversational training data focused on personality and helpful responses",
            "status": "✅ READY",
            "files": ["improved_iona_trainer.py"]
        },
        {
            "step": 3,
            "title": "Fine-tune Model",
            "description": "Train improved model with balanced conversational data",
            "status": "🔄 READY TO RUN",
            "files": ["improved_iona_trainer.py"]
        },
        {
            "step": 4,
            "title": "Test New Model",
            "description": "Test the improved model with diverse conversation topics",
            "status": "⏳ PENDING",
            "files": ["improved_iona_chat.py"]
        },
        {
            "step": 5,
            "title": "Compare Performance",
            "description": "Compare new model responses with previous versions",
            "status": "⏳ PENDING",
            "files": ["model comparison script"]
        },
        {
            "step": 6,
            "title": "Deploy Best Model",
            "description": "Use the best performing model as your main Iona",
            "status": "⏳ PENDING",
            "files": ["Final deployment"]
        }
    ]
    
    for step in steps:
        print(f"Step {step['step']}: {step['title']}")
        print(f"   {step['description']}")
        print(f"   Status: {step['status']}")
        print(f"   Files: {', '.join(step['files'])}")
        print()

def main():
    """Main analysis function."""
    print("🔍 IONA MODEL ANALYSIS & IMPROVEMENT RECOMMENDATIONS")
    print("=" * 70)
    print()
    
    # Analyze current training data
    print("1. CURRENT TRAINING DATA ANALYSIS")
    print("-" * 40)
    if os.path.exists("train_data.json"):
        analyze_training_data("train_data.json")
    else:
        print("❌ train_data.json not found")
    print()
    
    # Analyze current models
    print("2. CURRENT MODELS ANALYSIS")
    print("-" * 40)
    models = create_model_comparison()
    print()
    
    # Provide recommendations
    print("3. IMPROVEMENT RECOMMENDATIONS")
    print("-" * 40)
    recommend_improvements()
    print()
    
    # Create improvement plan
    print("4. IMPROVEMENT PLAN")
    print("-" * 40)
    create_improvement_plan()
    
    print("🚀 NEXT STEPS:")
    print("=" * 70)
    print("1. Run: python improved_iona_trainer.py")
    print("   This will create a more conversational version of Iona")
    print()
    print("2. After training, run: python improved_iona_chat.py")
    print("   This will let you chat with the improved model")
    print()
    print("3. Compare the responses with your current model to see the difference!")
    print("=" * 70)

if __name__ == "__main__":
    main()
"""
Training Script for Intent Classifier
Trains the MultinomialNB classifier and saves it to the models folder.
"""

import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nlp.classifier import IntentClassifier


def train_model(intents_path: str = None, model_path: str = None) -> float:
    """
    Train the intent classifier model.
    
    Args:
        intents_path: Path to intents.json file. Defaults to data/intents.json.
        model_path: Path to save the model. Defaults to models/intent_classifier.pkl.
        
    Returns:
        Training accuracy score.
    """
    # Get base directory
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Set default paths
    if intents_path is None:
        intents_path = os.path.join(base_dir, 'data', 'intents.json')
    
    if model_path is None:
        model_path = os.path.join(base_dir, 'models', 'intent_classifier.pkl')
    
    print("=" * 50)
    print("Diet & Fitness Chatbot - Intent Classifier Training")
    print("=" * 50)
    print(f"\nIntents file: {intents_path}")
    print(f"Model output: {model_path}")
    
    # Check if intents file exists
    if not os.path.exists(intents_path):
        print(f"\nError: Intents file not found at {intents_path}")
        return 0.0
    
    # Initialize classifier
    print("\n[1/3] Initializing classifier...")
    classifier = IntentClassifier()
    
    # Train the model
    print("[2/3] Training model...")
    accuracy = classifier.train(intents_path)
    print(f"      Training accuracy: {accuracy * 100:.2f}%")
    
    # Save the model
    print("[3/3] Saving model...")
    classifier.save_model(model_path)
    
    # Test predictions
    print("\n" + "=" * 50)
    print("Testing predictions:")
    print("=" * 50)
    
    test_samples = [
        "hello",
        "calculate my bmi",
        "i want to lose weight",
        "give me a diet plan",
        "workout routine",
        "how many calories should i eat",
        "goodbye"
    ]
    
    for sample in test_samples:
        intent, confidence = classifier.predict(sample)
        print(f"  '{sample}' -> {intent} ({confidence * 100:.1f}%)")
    
    print("\n" + "=" * 50)
    print("Training complete!")
    print("=" * 50)
    
    return accuracy


def main():
    """Main entry point for training."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Train the intent classifier')
    parser.add_argument('--intents', type=str, help='Path to intents.json file')
    parser.add_argument('--output', type=str, help='Path to save the model')
    
    args = parser.parse_args()
    
    accuracy = train_model(args.intents, args.output)
    
    if accuracy > 0:
        print(f"\nModel trained successfully with {accuracy * 100:.2f}% accuracy!")
    else:
        print("\nTraining failed. Please check the errors above.")
        sys.exit(1)


if __name__ == '__main__':
    main()

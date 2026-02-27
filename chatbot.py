"""
Chatbot Controller Module
Main controller that integrates classifier, entity extraction, rules engine, and memory.
"""

import os
from typing import Tuple

from nlp.classifier import IntentClassifier
from nlp.entities import EntityExtractor
from core.rules import RulesEngine
from core.memory import ConversationMemory


class DietFitnessChatbot:
    """
    Main chatbot controller that integrates all components:
    - Intent classification
    - Entity extraction
    - Rule-based reasoning
    - Conversation memory
    """
    
    def __init__(self, model_path: str = None):
        """
        Initialize the chatbot with all components.
        
        Args:
            model_path: Path to the trained intent classifier model.
        """
        # Get base directory
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Set default model path
        if model_path is None:
            model_path = os.path.join(self.base_dir, 'models', 'intent_classifier.pkl')
        
        # Initialize components
        print("Initializing Diet & Fitness Chatbot...")
        
        # Initialize conversation memory
        self.memory = ConversationMemory()
        
        # Initialize entity extractor
        print("  - Loading entity extractor (spaCy)...")
        self.entity_extractor = EntityExtractor()
        
        # Initialize rules engine
        self.rules_engine = RulesEngine(self.memory)
        
        # Initialize intent classifier
        print("  - Loading intent classifier...")
        self.classifier = IntentClassifier()
        
        if os.path.exists(model_path):
            self.classifier.load_model(model_path)
            print("  - Model loaded successfully!")
        else:
            print(f"  - Warning: Model not found at {model_path}")
            print("  - Please train the model first using: python train/train_classifier.py")
            # Try to train on the fly
            intents_path = os.path.join(self.base_dir, 'data', 'intents.json')
            if os.path.exists(intents_path):
                print("  - Training model on the fly...")
                self.classifier.train(intents_path)
                self.classifier.save_model(model_path)
                print("  - Model trained and saved!")
        
        print("Chatbot initialized successfully!\n")
    
    def process_message(self, user_message: str) -> str:
        """
        Process a user message and generate a response.
        
        Args:
            user_message: The user's input message.
            
        Returns:
            Bot's response string.
        """
        # Clean input
        user_message = user_message.strip()
        
        if not user_message:
            return "I didn't catch that. Could you please say something?"
        
        # Step 1: Extract entities from message
        entities = self.entity_extractor.extract_entities(user_message)
        
        # Step 2: Classify intent
        intent, confidence = self.classifier.predict(user_message)
        
        # Step 3: Try to get personalized response from rules engine
        personalized_response = self.rules_engine.get_personalized_response(intent, entities)
        
        if personalized_response:
            response = personalized_response
        else:
            # Use default response from intents
            response = self.classifier.get_response(intent)
        
        # Step 4: Store in conversation history
        self.memory.add_to_history(user_message, response, intent, entities)
        
        return response
    
    def get_intent_confidence(self, user_message: str) -> Tuple[str, float]:
        """
        Get intent and confidence for a message (for debugging).
        
        Args:
            user_message: Input message.
            
        Returns:
            Tuple of (intent, confidence).
        """
        return self.classifier.predict(user_message)
    
    def get_entities(self, user_message: str) -> dict:
        """
        Get extracted entities from a message (for debugging).
        
        Args:
            user_message: Input message.
            
        Returns:
            Dictionary of extracted entities.
        """
        return self.entity_extractor.extract_entities(user_message)
    
    def get_user_summary(self) -> str:
        """
        Get summary of stored user information.
        
        Returns:
            Summary string.
        """
        return self.memory.get_summary()
    
    def reset_conversation(self) -> None:
        """Reset conversation memory."""
        self.memory.reset()
        print("Conversation memory reset.")


def run_cli_chatbot():
    """
    Run the chatbot in CLI mode.
    Loops until user exits.
    """
    print("\n" + "=" * 60)
    print("       DIET & FITNESS ASSISTANT CHATBOT")
    print("=" * 60)
    print("\nType 'exit', 'quit', or 'bye' to end the conversation.")
    print("Type 'info' to see what I know about you.")
    print("Type 'reset' to start a new conversation.")
    print("Type 'debug' followed by your message to see intent/entities.")
    print("-" * 60 + "\n")
    
    # Initialize chatbot
    chatbot = DietFitnessChatbot()
    
    # Greeting
    print("Bot: Hello! I'm your diet and fitness assistant. I can help you with:")
    print("     - Calculating your BMI")
    print("     - Creating personalized diet plans")
    print("     - Suggesting workout routines")
    print("     - Tracking your fitness goals")
    print("\n     How can I help you today?\n")
    
    # Main conversation loop
    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()
            
            # Check for empty input
            if not user_input:
                continue
            
            # Check for exit commands
            if user_input.lower() in ['exit', 'quit', 'bye', 'goodbye', 'stop', 'end']:
                print("\nBot: Goodbye! Stay healthy and keep working towards your goals!")
                print("     Remember: Consistency is the key to success!\n")
                break
            
            # Check for info command
            if user_input.lower() == 'info':
                print(f"\nBot: {chatbot.get_user_summary()}\n")
                continue
            
            # Check for reset command
            if user_input.lower() == 'reset':
                chatbot.reset_conversation()
                print("\nBot: Conversation reset! Let's start fresh. How can I help you?\n")
                continue
            
            # Check for debug command
            if user_input.lower().startswith('debug '):
                debug_message = user_input[6:]
                intent, confidence = chatbot.get_intent_confidence(debug_message)
                entities = chatbot.get_entities(debug_message)
                print(f"\n[DEBUG]")
                print(f"  Message: '{debug_message}'")
                print(f"  Intent: {intent} ({confidence * 100:.1f}% confidence)")
                print(f"  Entities: {entities}\n")
                continue
            
            # Process message and get response
            response = chatbot.process_message(user_input)
            
            # Print response
            print(f"\nBot: {response}\n")
            
        except KeyboardInterrupt:
            print("\n\nBot: Goodbye! Take care!\n")
            break
        except Exception as e:
            print(f"\nBot: Oops! Something went wrong: {str(e)}")
            print("     Please try again.\n")


if __name__ == '__main__':
    run_cli_chatbot()

# ===== WEB ENTRY POINT =====

_bot_instance = None


def get_response(user_text: str) -> str:
    global _bot_instance

    if _bot_instance is None:
        _bot_instance = DietFitnessChatbot()

    reply = _bot_instance.process_message(user_text)

    print("FULL RESPONSE:", repr(reply))   # ← ADD THIS

    return reply
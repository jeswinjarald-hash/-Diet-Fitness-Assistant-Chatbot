"""
Chatbot Controller Module
Main controller that integrates classifier, entity extraction, rules engine, and memory.
Enhanced with streak tracking, statistics, and better interactivity.
"""

import os
from typing import Tuple, Optional

from nlp.classifier import IntentClassifier
from nlp.entities import EntityExtractor
from core.rules import RulesEngine
from core.memory import ConversationMemory
from core.utils import HealthTips, FitnessCalculator, FoodDatabase


class DietFitnessBot:
    """
    Main chatbot controller that integrates all components:
    - Intent classification
    - Entity extraction
    - Rule-based reasoning
    - Conversation memory
    - Health tips and motivation
    - Fitness calculations
    """
    
    def __init__(self, model_path: str = None, silent: bool = False):
        """
        Initialize the chatbot with all components.
        
        Args:
            model_path: Path to the trained intent classifier model.
            silent: If True, suppress initialization messages.
        """
        self._silent = silent
        self._log("Initializing Diet & Fitness Chatbot...")
        
        # Get base directory
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Set default model path
        if model_path is None:
            model_path = os.path.join(self.base_dir, 'models', 'intent_classifier.pkl')
        
        # Initialize conversation memory
        self.memory = ConversationMemory(data_dir=self.base_dir)
        self._log("  - Memory system initialized")
        
        # Initialize entity extractor
        self.entity_extractor = EntityExtractor()
        self._log("  - Entity extractor loaded")
        
        # Initialize rules engine
        self.rules_engine = RulesEngine(self.memory)
        self._log("  - Rules engine loaded")
        
        # Initialize utilities
        self.health_tips = HealthTips()
        self.fitness_calc = FitnessCalculator()
        self.food_db = FoodDatabase()
        self._log("  - Utilities loaded")
        
        # Initialize intent classifier
        self.classifier = IntentClassifier()
        
        if os.path.exists(model_path):
            self.classifier.load_model(model_path)
            self._log("  - Intent classifier loaded")
        else:
            self._log(f"  - Warning: Model not found at {model_path}")
            # Try to train on the fly
            intents_path = os.path.join(self.base_dir, 'data', 'intents.json')
            if os.path.exists(intents_path):
                self._log("  - Training model on the fly...")
                self.classifier.train(intents_path)
                self.classifier.save_model(model_path)
                self._log("  - Model trained and saved!")
        
        # Update streak on startup
        streak_result = self.memory.update_streak()
        self._process_streak_result(streak_result)
        
        self._log("Chatbot initialized successfully!\n")
    
    def _log(self, message: str) -> None:
        """Print log message if not silent."""
        if not self._silent:
            print(message)
    
    def _process_streak_result(self, result: dict) -> None:
        """Process streak update result for achievements."""
        if result.get('new_achievements'):
            for ach in result['new_achievements']:
                self._log(f"\n🎉 Achievement Unlocked: {ach['title']}")
                self._log(f"   {ach['description']}")
    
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
        
        # Step 2: Update memory with extracted entities
        self._update_memory_from_entities(entities)
        
        # Step 3: Classify intent
        intent, confidence = self.classifier.predict(user_message)
        
        # Step 4: Update statistics
        self.memory.update_stats(intent)
        
        # Step 5: Generate response
        response = self._generate_response(intent, entities, confidence)
        
        # Step 6: Store in conversation history
        self.memory.add_to_history(user_message, response, intent, entities)
        
        return response
    
    def _update_memory_from_entities(self, entities: dict) -> None:
        """Update memory with extracted entities."""
        # Only update if the entity value is not None to avoid overwriting stored data
        if entities.get('weight'):
            self.memory.update_user_data('weight', entities['weight'])
        if entities.get('height'):
            self.memory.update_user_data('height', entities['height'])
        if entities.get('age'):
            self.memory.update_user_data('age', entities['age'])
        if entities.get('gender'):
            self.memory.update_user_data('gender', entities['gender'])
        if entities.get('activity_level'):
            self.memory.update_user_data('activity_level', entities['activity_level'])
        if entities.get('goal'):
            self.memory.set_goal(entities['goal'])
    
    def _generate_response(self, intent: str, entities: dict, confidence: float) -> str:
        """Generate appropriate response based on intent and entities."""
        # Handle special intents
        if intent == 'motivation':
            return self.rules_engine.get_motivation()
        
        if intent == 'progress':
            return self.rules_engine.get_progress_report()
        
        if intent == 'help':
            return self.rules_engine.get_help_menu()
        
        # Try to get personalized response from rules engine
        personalized_response = self.rules_engine.get_personalized_response(intent, entities)
        
        if personalized_response:
            return personalized_response
        
        # Handle specific intents that need special processing
        special_response = self._handle_special_intents(intent, entities)
        if special_response:
            return special_response
        
        # Use default response from classifier
        return self.rules_engine.handle_intent(intent)
    
    def _handle_special_intents(self, intent: str, entities: dict) -> Optional[str]:
        """Handle intents that need special processing."""
        # Food lookup
        if intent == 'food_info' and 'food' in entities:
            food_name = entities['food']
            info = self.food_db.get_nutrition(food_name)
            if info:
                return (f"📊 {food_name.title()} (per 100g):\n"
                       f"  Calories: {info['calories']} kcal\n"
                       f"  Protein: {info['protein']}g\n"
                       f"  Carbs: {info['carbs']}g\n"
                       f"  Fat: {info['fat']}g")
        
        # High protein foods
        if intent == 'healthy_snacks' or 'protein' in str(entities).lower():
            foods = self.food_db.get_high_protein_foods()[:5]
            return "🥩 High protein foods: " + ", ".join(foods)
        
        return None
    
    def get_welcome_message(self) -> str:
        """Get personalized welcome message."""
        greeting = self.rules_engine.get_daily_greeting()
        streak_msg = self.memory.get_streak_message()
        tip = self.health_tips.get_tip_of_the_day()
        
        return f"{greeting}\n\n{streak_msg}\n\n💡 Tip of the day: {tip}"
    
    def get_memory(self) -> ConversationMemory:
        """Get memory instance."""
        return self.memory
    
    def get_intent_confidence(self, user_message: str) -> Tuple[str, float]:
        """Get intent and confidence for a message."""
        return self.classifier.predict(user_message)
    
    def get_entities(self, user_message: str) -> dict:
        """Get extracted entities from a message."""
        return self.entity_extractor.extract_entities(user_message)
    
    def get_user_summary(self) -> str:
        """Get summary of stored user information."""
        return self.memory.get_summary()
    
    def get_stats(self) -> str:
        """Get session statistics."""
        return self.memory.get_stats_summary()
    
    def get_achievements(self) -> str:
        """Get achievements display."""
        return self.memory.get_achievements_display()
    
    def save_progress(self) -> bool:
        """Save user progress and data."""
        return self.memory.save_data()
    
    def reset(self) -> None:
        """Reset conversation memory."""
        self.memory.reset()


# Keep backward compatibility
DietFitnessChatbot = DietFitnessBot


def run_cli_chatbot():
    """
    Run the chatbot in CLI mode with enhanced interactivity.
    """
    # ANSI color codes
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    RESET = '\033[0m'
    BOLD = '\033[1m'
    
    def print_header():
        """Print chatbot header."""
        print(f"\n{CYAN}{'=' * 60}{RESET}")
        print(f"{CYAN}{BOLD}       🏋️ DIET & FITNESS ASSISTANT CHATBOT 🥗{RESET}")
        print(f"{CYAN}{'=' * 60}{RESET}")
    
    def print_help():
        """Print help commands."""
        print(f"\n{YELLOW}📋 Commands:{RESET}")
        print(f"  {GREEN}exit/quit{RESET}  - End conversation")
        print(f"  {GREEN}info{RESET}       - See your stored profile")
        print(f"  {GREEN}stats{RESET}      - View session statistics")
        print(f"  {GREEN}streak{RESET}     - View your streak info")
        print(f"  {GREEN}achievements{RESET} - View achievements")
        print(f"  {GREEN}tip{RESET}        - Get a health tip")
        print(f"  {GREEN}quote{RESET}      - Get motivation")
        print(f"  {GREEN}reset{RESET}      - Start new conversation")
        print(f"  {GREEN}save{RESET}       - Save your progress")
        print(f"  {GREEN}debug <msg>{RESET} - Debug mode")
        print(f"  {GREEN}help{RESET}       - Show this help")
        print(f"{CYAN}{'-' * 60}{RESET}\n")
    
    print_header()
    print_help()
    
    # Initialize chatbot
    chatbot = DietFitnessBot()
    
    # Show welcome message
    print(f"\n{MAGENTA}Bot:{RESET} {chatbot.get_welcome_message()}\n")
    
    print(f"\n{BLUE}I can help you with:{RESET}")
    print("     📊 Calculating your BMI")
    print("     🥗 Creating personalized diet plans")
    print("     💪 Suggesting workout routines")
    print("     📈 Tracking your fitness goals")
    print("     🔥 Daily motivation and health tips")
    print(f"\n{BLUE}What would you like help with today?{RESET}\n")
    
    # Main conversation loop
    while True:
        try:
            # Get user input
            user_input = input(f"{GREEN}You:{RESET} ").strip()
            
            # Check for empty input
            if not user_input:
                continue
            
            # Check for exit commands
            if user_input.lower() in ['exit', 'quit', 'bye', 'goodbye', 'stop', 'end']:
                # Save progress before exit
                chatbot.save_progress()
                print(f"\n{MAGENTA}Bot:{RESET} Goodbye! 👋 Stay healthy and keep crushing your goals!")
                print(f"     Remember: {chatbot.health_tips.get_motivational_quote()}\n")
                break
            
            # Check for info command
            if user_input.lower() == 'info':
                print(f"\n{MAGENTA}Bot:{RESET} {chatbot.get_user_summary()}\n")
                continue
            
            # Check for stats command
            if user_input.lower() == 'stats':
                print(f"\n{MAGENTA}Bot:{RESET}\n{chatbot.get_stats()}\n")
                continue
            
            # Check for streak command
            if user_input.lower() == 'streak':
                streak = chatbot.memory.get_streak_info()
                print(f"\n{MAGENTA}Bot:{RESET} 🔥 Streak Information:")
                print(f"     Current streak: {streak['current_streak']} days")
                print(f"     Longest streak: {streak['longest_streak']} days")
                print(f"     Total sessions: {streak['total_sessions']}")
                print(f"     {chatbot.memory.get_streak_message()}\n")
                continue
            
            # Check for achievements command
            if user_input.lower() == 'achievements':
                print(f"\n{MAGENTA}Bot:{RESET}\n{chatbot.get_achievements()}\n")
                continue
            
            # Check for tip command
            if user_input.lower() == 'tip':
                tip = chatbot.health_tips.get_random_tip()
                print(f"\n{MAGENTA}Bot:{RESET} 💡 {tip}\n")
                continue
            
            # Check for quote command
            if user_input.lower() == 'quote':
                quote = chatbot.health_tips.get_motivational_quote()
                print(f"\n{MAGENTA}Bot:{RESET} 💪 {quote}\n")
                continue
            
            # Check for reset command
            if user_input.lower() == 'reset':
                chatbot.reset()
                print(f"\n{MAGENTA}Bot:{RESET} Conversation reset! Let's start fresh. How can I help you?\n")
                continue
            
            # Check for save command
            if user_input.lower() == 'save':
                if chatbot.save_progress():
                    print(f"\n{MAGENTA}Bot:{RESET} ✅ Your progress has been saved!\n")
                else:
                    print(f"\n{MAGENTA}Bot:{RESET} ❌ Failed to save progress.\n")
                continue
            
            # Check for help command
            if user_input.lower() == 'help':
                print_help()
                print(f"\n{MAGENTA}Bot:{RESET}\n{chatbot.rules_engine.get_help_menu()}\n")
                continue
            
            # Check for debug command
            if user_input.lower().startswith('debug '):
                debug_message = user_input[6:]
                intent, confidence = chatbot.get_intent_confidence(debug_message)
                entities = chatbot.get_entities(debug_message)
                print(f"\n{YELLOW}[DEBUG]{RESET}")
                print(f"  Message: '{debug_message}'")
                print(f"  Intent: {intent} ({confidence * 100:.1f}% confidence)")
                print(f"  Entities: {entities}\n")
                continue
            
            # Process message and get response
            response = chatbot.process_message(user_input)
            
            # Print response
            print(f"\n{MAGENTA}Bot:{RESET} {response}\n")
            
        except KeyboardInterrupt:
            chatbot.save_progress()
            print(f"\n\n{MAGENTA}Bot:{RESET} Progress saved. Goodbye! Take care! 👋\n")
            break
        except Exception as e:
            print(f"\n{MAGENTA}Bot:{RESET} Oops! Something went wrong: {str(e)}")
            print("     Please try again.\n")


if __name__ == '__main__':
    run_cli_chatbot()

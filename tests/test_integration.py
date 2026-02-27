"""
Integration Tests for Diet & Fitness Assistant Chatbot
Tests the complete chatbot workflow from user input to response.
"""

import unittest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from chatbot import DietFitnessBot


class TestChatbotIntegration(unittest.TestCase):
    """Integration test cases for the complete chatbot."""
    
    @classmethod
    def setUpClass(cls):
        """Set up chatbot for all tests."""
        cls.bot = DietFitnessBot()
    
    def setUp(self):
        """Reset chatbot state before each test."""
        self.bot.reset()
    
    def test_chatbot_initialization(self):
        """Test chatbot initializes correctly."""
        bot = DietFitnessBot()
        self.assertIsNotNone(bot)
    
    # ==================== Basic Conversation Tests ====================
    
    def test_greeting_response(self):
        """Test chatbot responds to greeting."""
        response = self.bot.process_message("hello")
        
        self.assertTrue(len(response) > 0)
    
    def test_goodbye_response(self):
        """Test chatbot responds to goodbye."""
        response = self.bot.process_message("bye")
        
        self.assertTrue(len(response) > 0)
    
    def test_thanks_response(self):
        """Test chatbot responds to thanks."""
        response = self.bot.process_message("thank you")
        
        self.assertTrue(len(response) > 0)
    
    def test_help_response(self):
        """Test chatbot provides help."""
        response = self.bot.process_message("help")
        
        self.assertTrue(len(response) > 0)
        self.assertTrue('help' in response.lower() or 
                       'can' in response.lower() or
                       'bmi' in response.lower())
    
    # ==================== BMI Conversation Tests ====================
    
    def test_bmi_request_flow(self):
        """Test BMI calculation conversation flow."""
        # Request BMI
        response = self.bot.process_message("calculate my bmi")
        
        # Should ask for weight/height if not provided
        self.assertTrue(len(response) > 0)
    
    def test_bmi_with_data_provided(self):
        """Test BMI calculation when data is provided."""
        # Provide data first
        self.bot.process_message("I weigh 70 kg")
        self.bot.process_message("I'm 175 cm tall")
        
        # Request BMI
        response = self.bot.process_message("calculate my bmi")
        
        self.assertIn('BMI', response)
    
    def test_bmi_inline_data(self):
        """Test BMI calculation with inline data."""
        response = self.bot.process_message(
            "I'm 70 kg and 175 cm, what's my bmi?"
        )
        
        # Should provide BMI or acknowledge the data
        self.assertTrue(len(response) > 0)
    
    # ==================== Diet Plan Tests ====================
    
    def test_diet_plan_request(self):
        """Test diet plan request."""
        response = self.bot.process_message("give me a diet plan")
        
        self.assertTrue(len(response) > 50)
    
    def test_diet_plan_with_goal(self):
        """Test diet plan with specific goal."""
        self.bot.process_message("I want to lose weight")
        response = self.bot.process_message("give me a diet plan")
        
        self.assertTrue(len(response) > 50)
    
    # ==================== Workout Plan Tests ====================
    
    def test_workout_plan_request(self):
        """Test workout plan request."""
        response = self.bot.process_message("give me a workout plan")
        
        self.assertTrue(len(response) > 50)
    
    def test_workout_plan_with_goal(self):
        """Test workout plan with specific goal."""
        self.bot.process_message("I want to build muscle")
        response = self.bot.process_message("workout routine")
        
        self.assertTrue(len(response) > 50)
    
    # ==================== Goal Setting Tests ====================
    
    def test_weight_loss_goal(self):
        """Test weight loss goal recognition."""
        response = self.bot.process_message("I want to lose weight")
        
        self.assertTrue(len(response) > 0)
        # Memory should store the goal
        memory = self.bot.get_memory()
        self.assertEqual(memory.get_goal(), 'weight_loss')
    
    def test_weight_gain_goal(self):
        """Test weight gain goal recognition."""
        response = self.bot.process_message("I want to gain weight")
        
        memory = self.bot.get_memory()
        self.assertEqual(memory.get_goal(), 'weight_gain')
    
    def test_muscle_building_goal(self):
        """Test muscle building goal recognition."""
        response = self.bot.process_message("I want to build muscle")
        
        memory = self.bot.get_memory()
        self.assertEqual(memory.get_goal(), 'weight_gain')
    
    # ==================== Entity Memory Tests ====================
    
    def test_remembers_weight(self):
        """Test chatbot remembers weight."""
        self.bot.process_message("I weigh 75 kg")
        
        memory = self.bot.get_memory()
        weight = memory.get_user_value('weight')
        
        self.assertIsNotNone(weight)
        self.assertEqual(weight['value'], 75.0)
    
    def test_remembers_height(self):
        """Test chatbot remembers height."""
        self.bot.process_message("I'm 180 cm tall")
        
        memory = self.bot.get_memory()
        height = memory.get_user_value('height')
        
        self.assertIsNotNone(height)
        self.assertEqual(height['value'], 180.0)
    
    def test_remembers_age(self):
        """Test chatbot remembers age."""
        self.bot.process_message("I am 25 years old")
        
        memory = self.bot.get_memory()
        age = memory.get_user_value('age')
        
        self.assertEqual(age, 25)
    
    def test_remembers_multiple_entities(self):
        """Test chatbot remembers multiple entities from one message."""
        self.bot.process_message(
            "I'm 30 years old, 180 cm, 75 kg"
        )
        
        memory = self.bot.get_memory()
        
        self.assertEqual(memory.get_user_value('age'), 30)
        # Gender extraction is not implemented in EntityExtractor
        self.assertIsNotNone(memory.get_user_value('weight'))
        self.assertIsNotNone(memory.get_user_value('height'))
    
    # ==================== Conversation Flow Tests ====================
    
    def test_conversation_history_tracked(self):
        """Test conversation history is tracked."""
        self.bot.process_message("hello")
        self.bot.process_message("help")
        self.bot.process_message("bye")
        
        memory = self.bot.get_memory()
        history = memory.get_conversation_history()
        
        self.assertEqual(len(history), 3)
    
    def test_multi_turn_conversation(self):
        """Test multi-turn conversation flow."""
        # Start conversation
        self.bot.process_message("hi")
        
        # Provide information
        self.bot.process_message("I'm 25 years old")
        self.bot.process_message("I weigh 70 kg")
        self.bot.process_message("I'm 175 cm tall")
        self.bot.process_message("I want to lose weight")
        
        # Get personalized advice
        response = self.bot.process_message("give me a diet plan")
        
        self.assertTrue(len(response) > 50)
    
    # ==================== Reset Tests ====================
    
    def test_reset_clears_memory(self):
        """Test reset clears all memory."""
        self.bot.process_message("I weigh 70 kg")
        self.bot.process_message("hello")
        
        self.bot.reset()
        
        memory = self.bot.get_memory()
        self.assertIsNone(memory.get_user_value('weight'))
        self.assertEqual(len(memory.get_conversation_history()), 0)
    
    # ==================== Edge Cases ====================
    
    def test_empty_message(self):
        """Test handling of empty message."""
        response = self.bot.process_message("")
        
        # Should still return something
        self.assertTrue(len(response) > 0)
    
    def test_gibberish_message(self):
        """Test handling of gibberish input."""
        response = self.bot.process_message("asdfghjkl qwerty 12345")
        
        # Should return a fallback response
        self.assertTrue(len(response) > 0)
    
    def test_special_characters(self):
        """Test handling of special characters."""
        response = self.bot.process_message("!@#$%^&*()")
        
        self.assertTrue(len(response) > 0)
    
    def test_very_long_message(self):
        """Test handling of very long message."""
        long_message = "hello " * 100
        response = self.bot.process_message(long_message)
        
        self.assertTrue(len(response) > 0)
    
    def test_numbers_only(self):
        """Test handling of numbers only."""
        response = self.bot.process_message("70")
        
        self.assertTrue(len(response) > 0)


class TestChatbotSpecificIntents(unittest.TestCase):
    """Test specific intent handling in chatbot."""
    
    @classmethod
    def setUpClass(cls):
        """Set up chatbot for all tests."""
        cls.bot = DietFitnessBot()
    
    def setUp(self):
        """Reset chatbot state before each test."""
        self.bot.reset()
    
    def test_motivation_request(self):
        """Test motivation request."""
        response = self.bot.process_message("I need some motivation")
        
        self.assertTrue(len(response) > 0)
    
    def test_sleep_advice(self):
        """Test sleep advice request."""
        response = self.bot.process_message("how much sleep do i need")
        
        self.assertTrue(len(response) > 0)
    
    def test_calorie_request(self):
        """Test calorie information request."""
        response = self.bot.process_message("how many calories should i eat")
        
        self.assertTrue(len(response) > 0)
    
    def test_vegetarian_diet(self):
        """Test vegetarian diet request."""
        response = self.bot.process_message("vegetarian diet plan")
        
        self.assertTrue(len(response) > 0)
    
    def test_home_workout(self):
        """Test home workout request."""
        response = self.bot.process_message("workout at home without equipment")
        
        self.assertTrue(len(response) > 0)


class TestChatbotUtilities(unittest.TestCase):
    """Test chatbot utility methods."""
    
    def setUp(self):
        """Set up chatbot."""
        self.bot = DietFitnessBot()
    
    def test_get_memory(self):
        """Test getting memory instance."""
        memory = self.bot.get_memory()
        
        self.assertIsNotNone(memory)
    
    def test_get_welcome_message(self):
        """Test getting welcome message."""
        welcome = self.bot.get_welcome_message()
        
        self.assertTrue(len(welcome) > 0)


if __name__ == '__main__':
    unittest.main()

"""
Tests for Intent Classifier Module
"""

import unittest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nlp.classifier import IntentClassifier


class TestIntentClassifier(unittest.TestCase):
    """Test cases for IntentClassifier class."""
    
    @classmethod
    def setUpClass(cls):
        """Set up classifier for all tests."""
        cls.classifier = IntentClassifier()
        model_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'models', 'intent_classifier.pkl'
        )
        if os.path.exists(model_path):
            cls.classifier.load_model(model_path)
            cls.model_loaded = True
        else:
            cls.model_loaded = False
    
    def test_classifier_initialization(self):
        """Test classifier initializes correctly."""
        classifier = IntentClassifier()
        self.assertIsNotNone(classifier)
    
    @unittest.skipIf(not os.path.exists(
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    'models', 'intent_classifier.pkl')),
        "Model not trained yet")
    def test_greeting_intent(self):
        """Test greeting intent detection."""
        test_cases = [
            "hello",
            "hi there",
            "hey",
            "good morning",
            "howdy"
        ]
        for text in test_cases:
            intent, confidence = self.classifier.predict(text)
            self.assertEqual(intent, 'greeting', 
                           f"Failed for '{text}': got {intent}")
    
    @unittest.skipIf(not os.path.exists(
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    'models', 'intent_classifier.pkl')),
        "Model not trained yet")
    def test_goodbye_intent(self):
        """Test goodbye intent detection."""
        test_cases = [
            "bye",
            "goodbye",
            "see you later",
            "take care"
        ]
        for text in test_cases:
            intent, confidence = self.classifier.predict(text)
            self.assertEqual(intent, 'goodbye',
                           f"Failed for '{text}': got {intent}")
    
    @unittest.skipIf(not os.path.exists(
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    'models', 'intent_classifier.pkl')),
        "Model not trained yet")
    def test_bmi_intent(self):
        """Test BMI calculation intent detection."""
        test_cases = [
            "calculate my bmi",
            "what's my bmi",
            "bmi calculator",
            "check my bmi"
        ]
        for text in test_cases:
            intent, confidence = self.classifier.predict(text)
            self.assertEqual(intent, 'bmi_calculate',
                           f"Failed for '{text}': got {intent}")
    
    @unittest.skipIf(not os.path.exists(
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    'models', 'intent_classifier.pkl')),
        "Model not trained yet")
    def test_diet_plan_intent(self):
        """Test diet plan intent detection."""
        test_cases = [
            "give me a diet plan",
            "meal plan please",
            "what should i eat",
            "suggest diet"
        ]
        for text in test_cases:
            intent, confidence = self.classifier.predict(text)
            self.assertEqual(intent, 'diet_plan',
                           f"Failed for '{text}': got {intent}")
    
    @unittest.skipIf(not os.path.exists(
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    'models', 'intent_classifier.pkl')),
        "Model not trained yet")
    def test_workout_plan_intent(self):
        """Test workout plan intent detection."""
        test_cases = [
            "give me a workout plan",
            "exercise routine",
            "what exercises should i do",
            "training program"
        ]
        for text in test_cases:
            intent, confidence = self.classifier.predict(text)
            self.assertEqual(intent, 'workout_plan',
                           f"Failed for '{text}': got {intent}")
    
    @unittest.skipIf(not os.path.exists(
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    'models', 'intent_classifier.pkl')),
        "Model not trained yet")
    def test_weight_loss_intent(self):
        """Test weight loss intent detection."""
        test_cases = [
            "how to lose weight",
            "weight loss tips",
            "i want to slim down"
        ]
        for text in test_cases:
            intent, confidence = self.classifier.predict(text)
            self.assertEqual(intent, 'weight_loss',
                           f"Failed for '{text}': got {intent}")
    
    @unittest.skipIf(not os.path.exists(
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    'models', 'intent_classifier.pkl')),
        "Model not trained yet")
    def test_motivation_intent(self):
        """Test motivation intent detection."""
        test_cases = [
            "i need motivation",
            "motivate me",
            "inspire me"
        ]
        for text in test_cases:
            intent, confidence = self.classifier.predict(text)
            self.assertEqual(intent, 'motivation',
                           f"Failed for '{text}': got {intent}")
    
    @unittest.skipIf(not os.path.exists(
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    'models', 'intent_classifier.pkl')),
        "Model not trained yet")
    def test_confidence_threshold(self):
        """Test that confidence values are between 0 and 1."""
        intent, confidence = self.classifier.predict("hello")
        self.assertGreaterEqual(confidence, 0.0)
        self.assertLessEqual(confidence, 1.0)
    
    @unittest.skipIf(not os.path.exists(
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    'models', 'intent_classifier.pkl')),
        "Model not trained yet")
    def test_unknown_input(self):
        """Test handling of unknown/gibberish input."""
        intent, confidence = self.classifier.predict("xyz abc 123 random gibberish")
        # Should still return something
        self.assertIsNotNone(intent)


class TestClassifierTraining(unittest.TestCase):
    """Test cases for classifier training functionality."""
    
    def test_train_with_sample_data(self):
        """Test training with sample data."""
        # Classifier uses file-based training, not direct text/intent arrays
        # This test validates loading from the existing intents.json
        classifier = IntentClassifier()
        
        import os
        intents_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'intents.json')
        if os.path.exists(intents_path):
            accuracy = classifier.train(intents_path)
            self.assertGreater(accuracy, 0.5)
            
            # Verify prediction works after training
            intent, _ = classifier.predict("hello")
            self.assertEqual(intent, "greeting")
        else:
            self.skipTest("intents.json not found")
    
    def test_empty_input(self):
        """Test handling of empty input."""
        classifier = IntentClassifier()
        
        # Train with existing intents file
        import os
        intents_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'intents.json')
        if os.path.exists(intents_path):
            classifier.train(intents_path)
        
            # Test empty string
            intent, confidence = classifier.predict("")
            self.assertIsNotNone(intent)
        else:
            self.skipTest("intents.json not found")


if __name__ == '__main__':
    unittest.main()
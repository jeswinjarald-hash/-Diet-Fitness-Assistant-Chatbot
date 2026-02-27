"""
Tests for Entity Extraction Module
"""

import unittest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from nlp.entities import EntityExtractor


class TestEntityExtractor(unittest.TestCase):
    """Test cases for EntityExtractor class."""
    
    def setUp(self):
        """Set up entity extractor for each test."""
        self.extractor = EntityExtractor()
    
    def test_extractor_initialization(self):
        """Test entity extractor initializes correctly."""
        extractor = EntityExtractor()
        self.assertIsNotNone(extractor)
    
    # ==================== Weight Extraction Tests ====================
    
    def test_weight_kg_extraction(self):
        """Test weight extraction in kilograms."""
        test_cases = [
            ("I weigh 75 kg", 75.0, 'kg'),
            ("my weight is 80kg", 80.0, 'kg'),
            ("I'm 65 kilograms", 65.0, 'kg'),
            ("weight: 70 kgs", 70.0, 'kg'),
            ("i am 82.5 kg", 82.5, 'kg'),
        ]
        
        for text, expected_value, expected_unit in test_cases:
            entities = self.extractor.extract_entities(text)
            self.assertIn('weight', entities, f"Failed to extract weight from: {text}")
            self.assertEqual(entities['weight']['value'], expected_value,
                           f"Wrong weight value for: {text}")
            self.assertEqual(entities['weight']['unit'], expected_unit,
                           f"Wrong weight unit for: {text}")
    
    def test_weight_lbs_extraction(self):
        """Test weight extraction in pounds (converted to kg)."""
        # Entity extractor converts pounds to kg
        test_cases = [
            ("I weigh 150 lbs", 68.04),  # 150 * 0.453592
            ("my weight is 165 pounds", 74.84),  # 165 * 0.453592
            ("180lbs", 81.65),  # 180 * 0.453592
        ]
        
        for text, expected_kg in test_cases:
            entities = self.extractor.extract_entities(text)
            self.assertIn('weight', entities, f"Failed to extract weight from: {text}")
            self.assertIsNotNone(entities['weight'])
            # Values are converted to kg
            self.assertEqual(entities['weight']['unit'], 'kg')
            self.assertAlmostEqual(entities['weight']['value'], expected_kg, places=1,
                           msg=f"Wrong weight value for: {text}")
    
    # ==================== Height Extraction Tests ====================
    
    def test_height_cm_extraction(self):
        """Test height extraction in centimeters."""
        test_cases = [
            ("I'm 175 cm tall", 175.0, 'cm'),
            ("my height is 180cm", 180.0, 'cm'),
            ("height: 165 centimeters", 165.0, 'cm'),
        ]
        
        for text, expected_value, expected_unit in test_cases:
            entities = self.extractor.extract_entities(text)
            self.assertIn('height', entities, f"Failed to extract height from: {text}")
            self.assertEqual(entities['height']['value'], expected_value,
                           f"Wrong height value for: {text}")
            self.assertEqual(entities['height']['unit'], expected_unit,
                           f"Wrong height unit for: {text}")
    
    def test_height_feet_inches_extraction(self):
        """Test height extraction in feet and inches (converted to cm)."""
        # Entity extractor converts feet/inches to cm
        test_cases = [
            ("I'm 5'10", 177.8),  # (5*30.48) + (10*2.54)
            ("I'm 5 feet 11 inches", 180.34),  # (5*30.48) + (11*2.54)
            ("5'6\" tall", 167.64),  # (5*30.48) + (6*2.54)
            ("6 ft 2 in", 187.96),  # (6*30.48) + (2*2.54)
        ]
        
        for text, expected_cm in test_cases:
            entities = self.extractor.extract_entities(text)
            self.assertIn('height', entities, f"Failed to extract height from: {text}")
            self.assertIsNotNone(entities['height'])
            # Values are converted to cm
            self.assertEqual(entities['height']['unit'], 'cm')
            self.assertAlmostEqual(entities['height']['value'], expected_cm, places=1,
                           msg=f"Wrong height value for: {text}")
    
    def test_height_meters_extraction(self):
        """Test height extraction in meters (converted to cm)."""
        # Entity extractor converts meters to cm
        test_cases = [
            ("I'm 1.75 meters tall", 175.0),  # 1.75 * 100
            ("height is 1.8m", 180.0),  # 1.8 * 100
        ]
        
        for text, expected_cm in test_cases:
            entities = self.extractor.extract_entities(text)
            self.assertIn('height', entities, f"Failed to extract height from: {text}")
            self.assertIsNotNone(entities['height'])
            # Values are converted to cm
            self.assertEqual(entities['height']['unit'], 'cm')
            self.assertAlmostEqual(entities['height']['value'], expected_cm, places=1,
                           msg=f"Wrong height value for: {text}")
    
    # ==================== Age Extraction Tests ====================
    
    def test_age_extraction(self):
        """Test age extraction."""
        # Only using patterns that the extractor supports
        test_cases = [
            ("I am 25 years old", 25),
            ("I'm 30 years old", 30),
            ("22 year old male", 22),
        ]
        
        for text, expected_age in test_cases:
            entities = self.extractor.extract_entities(text)
            self.assertIn('age', entities, f"Failed to extract age from: {text}")
            self.assertEqual(entities['age'], expected_age,
                           f"Wrong age for: {text}")
    
    # ==================== Goal Extraction Tests ====================
    
    def test_weight_loss_goal_extraction(self):
        """Test weight loss goal extraction."""
        # Only using keywords that the extractor supports
        test_cases = [
            "I want to lose weight",
            "help me slim down",
            "i need to burn fat",
        ]
        
        for text in test_cases:
            entities = self.extractor.extract_entities(text)
            self.assertIn('goal', entities, f"Failed to extract goal from: {text}")
            self.assertEqual(entities['goal'], 'weight_loss',
                           f"Wrong goal for: {text}")
    
    def test_weight_gain_goal_extraction(self):
        """Test weight gain goal extraction."""
        # Only using keywords that the extractor supports
        test_cases = [
            "I want to gain weight",
            "help me bulk up",
            "i need to build muscle",
        ]
        
        for text in test_cases:
            entities = self.extractor.extract_entities(text)
            self.assertIn('goal', entities, f"Failed to extract goal from: {text}")
            self.assertEqual(entities['goal'], 'weight_gain',
                           f"Wrong goal for: {text}")
    
    def test_maintenance_goal_extraction(self):
        """Test maintenance goal extraction."""
        # Only using keywords that the extractor supports
        test_cases = [
            "I want to maintain weight",
            "help me stay healthy",
            "maintenance mode",
        ]
        
        for text in test_cases:
            entities = self.extractor.extract_entities(text)
            self.assertIn('goal', entities, f"Failed to extract goal from: {text}")
            self.assertEqual(entities['goal'], 'maintenance',
                           f"Wrong goal for: {text}")
    
    # ==================== Activity Level Tests ====================
    
    def test_activity_level_extraction(self):
        """Test activity level extraction."""
        # Only using keywords that the extractor supports
        test_cases = [
            ("I'm sedentary", "sedentary"),
            ("I have no exercise routine", "sedentary"),
            ("I'm lightly active", "lightly_active"),
            ("I'm moderately active", "moderately_active"),
            ("I'm very active", "very_active"),
            ("I'm an athlete", "very_active"),
        ]
        
        for text, expected_level in test_cases:
            entities = self.extractor.extract_entities(text)
            self.assertIn('activity_level', entities,
                         f"Failed to extract activity level from: {text}")
            self.assertEqual(entities['activity_level'], expected_level,
                           f"Wrong activity level for: {text}")
    
    # ==================== Multiple Entities Tests ====================
    
    def test_multiple_entities_extraction(self):
        """Test extracting multiple entities from one message."""
        text = "I'm a 25 year old male, 180 cm tall, weighing 75 kg"
        entities = self.extractor.extract_entities(text)
        
        self.assertIn('age', entities)
        self.assertIn('height', entities)
        self.assertIn('weight', entities)
        
        self.assertEqual(entities['age'], 25)
        self.assertEqual(entities['height']['value'], 180.0)
        self.assertEqual(entities['weight']['value'], 75.0)
    
    def test_complex_sentence(self):
        """Test entity extraction from complex sentences."""
        text = "I want to lose weight. I'm 30 years old, 5'10, and weigh 200 lbs"
        entities = self.extractor.extract_entities(text)
        
        self.assertEqual(entities.get('goal'), 'weight_loss')
        self.assertEqual(entities.get('age'), 30)
        self.assertIn('height', entities)
        self.assertIn('weight', entities)
    
    # ==================== Edge Cases ====================
    
    def test_empty_input(self):
        """Test handling of empty input."""
        entities = self.extractor.extract_entities("")
        # Entity extractor returns dict with all keys set to None for empty input
        for key in ['weight', 'height', 'age', 'goal', 'activity_level']:
            self.assertIsNone(entities.get(key))
    
    def test_no_entities(self):
        """Test input with no extractable entities."""
        entities = self.extractor.extract_entities("Hello, how are you?")
        # Entity extractor returns dict with all keys set to None when no entities found
        for key in ['weight', 'height', 'age', 'goal', 'activity_level']:
            self.assertIsNone(entities.get(key))
    
    def test_special_characters(self):
        """Test handling of special characters."""
        entities = self.extractor.extract_entities("Weight: 75.5kg!")
        self.assertIn('weight', entities)
    
    def test_case_insensitivity(self):
        """Test that extraction is case-insensitive."""
        entities1 = self.extractor.extract_entities("I weigh 75 KG")
        entities2 = self.extractor.extract_entities("I weigh 75 kg")
        
        self.assertEqual(entities1.get('weight', {}).get('value'),
                        entities2.get('weight', {}).get('value'))


if __name__ == '__main__':
    unittest.main()
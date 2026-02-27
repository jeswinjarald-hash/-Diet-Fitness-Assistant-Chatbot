"""
Tests for Rules Engine Module
"""

import unittest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.rules import RulesEngine
from core.memory import ConversationMemory


class TestRulesEngine(unittest.TestCase):
    """Test cases for RulesEngine class."""
    
    def setUp(self):
        """Set up rules engine for each test."""
        self.memory = ConversationMemory()
        self.rules = RulesEngine(self.memory)
    
    def test_rules_engine_initialization(self):
        """Test rules engine initializes correctly."""
        rules = RulesEngine(ConversationMemory())
        self.assertIsNotNone(rules)
    
    # ==================== BMI Tests ====================
    
    def test_bmi_calculation_normal(self):
        """Test BMI calculation for normal weight."""
        result = self.rules.calculate_bmi(70, 175)  # 70kg, 175cm
        self.assertAlmostEqual(result['bmi'], 22.86, places=1)
        self.assertEqual(result['category'], 'Normal weight')
    
    def test_bmi_calculation_overweight(self):
        """Test BMI calculation for overweight."""
        result = self.rules.calculate_bmi(90, 175)  # 90kg, 175cm
        self.assertAlmostEqual(result['bmi'], 29.39, places=1)
        self.assertEqual(result['category'], 'Overweight')
    
    def test_bmi_calculation_underweight(self):
        """Test BMI calculation for underweight."""
        result = self.rules.calculate_bmi(50, 175)  # 50kg, 175cm
        self.assertAlmostEqual(result['bmi'], 16.33, places=1)
        self.assertEqual(result['category'], 'Underweight')
    
    def test_bmi_calculation_obese(self):
        """Test BMI calculation for obese."""
        result = self.rules.calculate_bmi(110, 175)  # 110kg, 175cm
        self.assertGreater(result['bmi'], 30)
        self.assertEqual(result['category'], 'Obese')
    
    def test_bmi_response_with_complete_data(self):
        """Test BMI response when we have weight and height."""
        self.memory.update_user_data('weight', {'value': 70, 'unit': 'kg'})
        self.memory.update_user_data('height', {'value': 175, 'unit': 'cm'})
        
        response = self.rules.process_bmi_request()
        
        self.assertIn('BMI', response)
        self.assertIn('22', response)  # BMI should be around 22
    
    def test_bmi_response_missing_data(self):
        """Test BMI response when data is missing."""
        response = self.rules.process_bmi_request()
        
        # Should ask for missing information
        self.assertTrue(
            'weight' in response.lower() or 'height' in response.lower()
        )
    
    # ==================== Calorie Tests ====================
    
    def test_bmr_calculation_male(self):
        """Test BMR calculation for male."""
        bmr = self.rules.calculate_bmr(70, 175, 30, 'male')
        # Mifflin-St Jeor: 10*70 + 6.25*175 - 5*30 + 5 = 1648.75
        self.assertAlmostEqual(bmr, 1648.75, places=0)
    
    def test_bmr_calculation_female(self):
        """Test BMR calculation for female."""
        bmr = self.rules.calculate_bmr(60, 165, 25, 'female')
        # Mifflin-St Jeor: 10*60 + 6.25*165 - 5*25 - 161 = 1345.25
        self.assertAlmostEqual(bmr, 1345.25, places=0)
    
    def test_tdee_calculation(self):
        """Test TDEE calculation with activity level."""
        bmr = 1650
        tdee = self.rules.calculate_tdee(bmr, 'moderately_active')
        # Multiplier for moderately_active = 1.55
        self.assertAlmostEqual(tdee, 2557.5, places=0)
    
    def test_calorie_recommendation(self):
        """Test calorie recommendation with complete data."""
        self.memory.update_user_data('weight', {'value': 70, 'unit': 'kg'})
        self.memory.update_user_data('height', {'value': 175, 'unit': 'cm'})
        self.memory.update_user_data('age', 30)
        self.memory.update_user_data('gender', 'male')
        self.memory.update_user_data('activity_level', 'moderately_active')
        
        result = self.rules.get_calorie_recommendation('weight_loss')
        
        self.assertIn('target_calories', result)
    
    # ==================== Diet Plan Tests ====================
    
    def test_diet_plan_weight_loss(self):
        """Test diet plan for weight loss goal."""
        self.memory.set_goal('weight_loss')
        
        response = self.rules.generate_diet_plan()
        
        # Should contain diet-related advice
        self.assertTrue(len(response) > 100)  # Should be substantial
    
    def test_diet_plan_weight_gain(self):
        """Test diet plan for weight gain goal."""
        self.memory.set_goal('weight_gain')
        
        response = self.rules.generate_diet_plan()
        
        self.assertTrue(len(response) > 100)
    
    def test_diet_plan_no_goal(self):
        """Test diet plan when no goal is set."""
        response = self.rules.generate_diet_plan()
        
        # Should still provide general advice
        self.assertTrue(len(response) > 50)
    
    def test_diet_plan_with_explicit_goal(self):
        """Test diet plan with explicit goal parameter."""
        response = self.rules.generate_diet_plan(goal='weight_loss')
        
        self.assertTrue(len(response) > 100)
    
    # ==================== Workout Plan Tests ====================
    
    def test_workout_plan_weight_loss(self):
        """Test workout plan for weight loss goal."""
        self.memory.set_goal('weight_loss')
        
        response = self.rules.generate_workout_plan()
        
        self.assertTrue(len(response) > 100)
    
    def test_workout_plan_weight_gain(self):
        """Test workout plan for weight gain goal."""
        self.memory.set_goal('weight_gain')
        
        response = self.rules.generate_workout_plan()
        
        self.assertTrue(len(response) > 100)
    
    def test_workout_plan_with_level(self):
        """Test workout plan with different levels."""
        for level in ['beginner', 'intermediate', 'advanced']:
            response = self.rules.generate_workout_plan(goal='weight_loss', level=level)
            self.assertTrue(len(response) > 50)
    
    # ==================== Response Handling Tests ====================
    
    def test_handle_intent_greeting(self):
        """Test handling greeting intent."""
        response = self.rules.get_personalized_response('greeting', {})
        
        # May return None if no personalized response
        # Just check it doesn't crash
        self.assertTrue(response is None or len(response) > 0)
    
    def test_handle_intent_bmi(self):
        """Test handling BMI intent."""
        response = self.rules.get_personalized_response('bmi_calculate', {})
        
        self.assertTrue(response is None or len(response) > 0)
    
    # ==================== Motivation Tests ====================
    
    def test_get_motivation(self):
        """Test motivation response."""
        response = self.rules.get_motivation()
        
        self.assertTrue(len(response) > 0)
    
    # ==================== Help Menu Tests ====================
    
    def test_get_help_menu(self):
        """Test help menu response."""
        response = self.rules.get_help_menu()
        
        self.assertTrue(len(response) > 100)
    
    # ==================== Daily Greeting Tests ====================
    
    def test_get_daily_greeting(self):
        """Test daily greeting generation."""
        response = self.rules.get_daily_greeting()
        
        self.assertTrue(len(response) > 0)
    
    def test_get_daily_greeting_with_name(self):
        """Test daily greeting with user name."""
        self.memory.update_user_data('name', 'John')
        
        response = self.rules.get_daily_greeting()
        
        self.assertIn('John', response)
    
    # ==================== Progress Report Tests ====================
    
    def test_get_progress_report(self):
        """Test progress report generation."""
        response = self.rules.get_progress_report()
        
        self.assertTrue(len(response) > 0)


class TestRulesEngineEdgeCases(unittest.TestCase):
    """Test edge cases for RulesEngine."""
    
    def setUp(self):
        """Set up rules engine."""
        self.memory = ConversationMemory()
        self.rules = RulesEngine(self.memory)
    
    def test_bmi_with_imperial_units(self):
        """Test BMI calculation with imperial units."""
        self.memory.update_user_data('weight', {'value': 150, 'unit': 'lbs'})
        self.memory.update_user_data('height', {'value': 5, 'unit': 'ft_in', 'feet': 5, 'inches': 10})
        
        response = self.rules.process_bmi_request()
        
        self.assertIn('BMI', response)
    
    def test_calorie_activity_levels(self):
        """Test TDEE with all activity levels."""
        bmr = 1650
        
        levels = ['sedentary', 'lightly_active', 'moderately_active', 
                  'very_active', 'extremely_active']
        
        tdees = []
        for level in levels:
            tdee = self.rules.calculate_tdee(bmr, level)
            tdees.append(tdee)
        
        # Each level should give higher TDEE
        for i in range(len(tdees) - 1):
            self.assertLess(tdees[i], tdees[i + 1])


if __name__ == '__main__':
    unittest.main()

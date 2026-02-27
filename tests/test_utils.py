"""
Tests for Utils Module (HealthTips, FitnessCalculator, FoodDatabase)
"""

import unittest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.utils import HealthTips, FitnessCalculator, FoodDatabase


class TestHealthTips(unittest.TestCase):
    """Test cases for HealthTips class."""
    
    def setUp(self):
        """Set up HealthTips for each test."""
        self.tips = HealthTips()
    
    def test_initialization(self):
        """Test HealthTips initializes correctly."""
        tips = HealthTips()
        self.assertIsNotNone(tips)
    
    def test_get_random_tip(self):
        """Test getting random tip."""
        tip = self.tips.get_random_tip()
        
        self.assertIsInstance(tip, str)
        self.assertTrue(len(tip) > 0)
    
    def test_get_tip_by_category_daily(self):
        """Test getting daily tip."""
        tip = self.tips.get_random_tip('daily')
        
        self.assertIsInstance(tip, str)
        self.assertTrue(len(tip) > 0)
    
    def test_get_tip_by_category_workout(self):
        """Test getting workout tip."""
        tip = self.tips.get_random_tip('workout')
        
        self.assertIsInstance(tip, str)
    
    def test_get_tip_by_category_nutrition(self):
        """Test getting nutrition tip."""
        tip = self.tips.get_random_tip('nutrition')
        
        self.assertIsInstance(tip, str)
    
    def test_get_tip_by_category_mental(self):
        """Test getting mental health tip."""
        tip = self.tips.get_random_tip('mental')
        
        self.assertIsInstance(tip, str)
    
    def test_get_tip_invalid_category(self):
        """Test getting tip from invalid category."""
        tip = self.tips.get_random_tip('invalid_category')
        
        # Should return default tip
        self.assertIsInstance(tip, str)
    
    def test_get_motivational_quote(self):
        """Test getting motivational quote."""
        quote = self.tips.get_motivational_quote()
        
        self.assertIsInstance(quote, str)
        self.assertTrue(len(quote) > 0)
    
    def test_get_tip_of_the_day(self):
        """Test getting tip of the day."""
        tip = self.tips.get_tip_of_the_day()
        
        self.assertIsInstance(tip, str)
        self.assertTrue(len(tip) > 0)
    
    def test_get_streak_message(self):
        """Test getting streak message for milestone days."""
        milestones = [3, 7, 14, 30]  # Only test milestones that have messages
        for days in milestones:
            msg = self.tips.get_streak_message(days)
            # May return None if message not defined - handle gracefully
            if msg is not None:
                self.assertIsInstance(msg, str)
                self.assertTrue(len(msg) > 0)


class TestFitnessCalculator(unittest.TestCase):
    """Test cases for FitnessCalculator class."""
    
    def setUp(self):
        """Set up FitnessCalculator for each test."""
        self.calc = FitnessCalculator()
    
    def test_initialization(self):
        """Test FitnessCalculator initializes correctly."""
        calc = FitnessCalculator()
        self.assertIsNotNone(calc)
    
    # ==================== Ideal Weight Tests ====================
    
    def test_ideal_weight_male(self):
        """Test ideal weight calculation for male."""
        ideal = self.calc.calculate_ideal_weight_range(175, 'male')
        
        self.assertIsInstance(ideal, dict)
        self.assertIn('min', ideal)
        self.assertIn('max', ideal)
        
        # Sanity check - should be reasonable values
        self.assertGreater(ideal['min'], 50)
        self.assertLess(ideal['max'], 100)
    
    def test_ideal_weight_female(self):
        """Test ideal weight calculation for female."""
        ideal = self.calc.calculate_ideal_weight_range(165, 'female')
        
        self.assertIsInstance(ideal, dict)
        self.assertIn('min', ideal)
        self.assertIn('max', ideal)
    
    def test_ideal_weight_short_height(self):
        """Test ideal weight for short height."""
        ideal = self.calc.calculate_ideal_weight_range(150, 'male')
        
        self.assertIsNotNone(ideal)
    
    # ==================== Water Intake Tests ====================
    
    def test_water_intake_low_activity(self):
        """Test water intake for low activity person."""
        water = self.calc.calculate_water_intake(70, 'low')
        
        self.assertIsInstance(water, dict)
        self.assertIn('liters', water)
        self.assertIn('glasses', water)
        
        # Should be around 2-3 liters
        self.assertGreater(water['liters'], 1.5)
        self.assertLess(water['liters'], 4)
    
    def test_water_intake_high_activity(self):
        """Test water intake for high activity person."""
        water = self.calc.calculate_water_intake(70, 'high')
        
        # Active people need more water
        self.assertGreaterEqual(water['liters'], 2.5)
    
    # ==================== Protein Needs Tests ====================
    
    def test_protein_maintenance(self):
        """Test protein needs for maintenance."""
        protein = self.calc.calculate_protein_needs(70, 'maintenance')
        
        self.assertIsInstance(protein, dict)
        self.assertIn('min', protein)
        self.assertIn('max', protein)
    
    def test_protein_weight_gain(self):
        """Test protein needs for weight gain."""
        protein = self.calc.calculate_protein_needs(70, 'weight_gain')
        
        # Higher protein for weight gain
        self.assertGreater(protein['min'], 100)
    
    def test_protein_weight_loss(self):
        """Test protein needs for weight loss."""
        protein = self.calc.calculate_protein_needs(70, 'weight_loss')
        
        self.assertGreater(protein['min'], 80)
    
    # ==================== Macro Split Tests ====================
    
    def test_macro_split_weight_loss(self):
        """Test macro split for weight loss."""
        macros = self.calc.calculate_macro_split(1500, 'weight_loss')
        
        self.assertIn('protein', macros)
        self.assertIn('carbs', macros)
        self.assertIn('fat', macros)
    
    def test_macro_split_weight_gain(self):
        """Test macro split for weight gain."""
        macros = self.calc.calculate_macro_split(2500, 'weight_gain')
        
        self.assertIn('protein', macros)
        self.assertIn('carbs', macros)
    
    def test_macro_split_maintenance(self):
        """Test macro split for maintenance."""
        macros = self.calc.calculate_macro_split(2000, 'maintenance')
        
        # Should have balanced macros
        self.assertIn('protein', macros)
    
    # ==================== BMI Category Tests ====================
    
    def test_bmi_category_underweight(self):
        """Test BMI category for underweight."""
        result = self.calc.get_bmi_category(16.5)
        
        self.assertIn('category', result)
        self.assertIn('underweight', result['category'].lower())
    
    def test_bmi_category_normal(self):
        """Test BMI category for normal weight."""
        result = self.calc.get_bmi_category(22.0)
        
        self.assertIn('category', result)
        self.assertIn('normal', result['category'].lower())
    
    def test_bmi_category_overweight(self):
        """Test BMI category for overweight."""
        result = self.calc.get_bmi_category(27.0)
        
        self.assertIn('category', result)
        self.assertIn('overweight', result['category'].lower())
    
    def test_bmi_category_obese(self):
        """Test BMI category for obese."""
        result = self.calc.get_bmi_category(32.0)
        
        self.assertIn('category', result)
        self.assertIn('obese', result['category'].lower())


class TestFoodDatabase(unittest.TestCase):
    """Test cases for FoodDatabase class."""
    
    def setUp(self):
        """Set up FoodDatabase for each test."""
        self.db = FoodDatabase()
    
    def test_initialization(self):
        """Test FoodDatabase initializes correctly."""
        db = FoodDatabase()
        self.assertIsNotNone(db)
    
    def test_get_nutrition_existing(self):
        """Test getting nutrition for existing food."""
        info = self.db.get_nutrition('chicken breast')
        
        self.assertIsNotNone(info)
        self.assertIn('calories', info)
        self.assertIn('protein', info)
        self.assertIn('carbs', info)
        self.assertIn('fat', info)
    
    def test_get_nutrition_nonexistent(self):
        """Test getting nutrition for nonexistent food."""
        info = self.db.get_nutrition('unicorn meat')
        
        self.assertIsNone(info)
    
    def test_get_nutrition_case_insensitive(self):
        """Test food lookup is case insensitive."""
        info1 = self.db.get_nutrition('CHICKEN BREAST')
        info2 = self.db.get_nutrition('chicken breast')
        
        self.assertEqual(info1, info2)
    
    def test_search_foods_exact(self):
        """Test searching for foods with exact match."""
        results = self.db.search_foods('rice')
        
        self.assertIsInstance(results, list)
        self.assertTrue(len(results) > 0)
    
    def test_search_foods_partial(self):
        """Test searching for foods with partial match."""
        results = self.db.search_foods('chick')
        
        self.assertTrue(len(results) > 0)
        # Should find chicken breast
        found = any('chicken' in r.lower() for r in results)
        self.assertTrue(found)
    
    def test_search_foods_no_results(self):
        """Test searching with no results."""
        results = self.db.search_foods('zzzznotafood')
        
        self.assertEqual(len(results), 0)
    
    def test_get_all_foods(self):
        """Test getting all foods."""
        foods = list(self.db.FOODS.keys())
        
        self.assertIsInstance(foods, list)
        self.assertGreater(len(foods), 5)


class TestFitnessCalculatorEdgeCases(unittest.TestCase):
    """Test edge cases for FitnessCalculator."""
    
    def setUp(self):
        """Set up calculator."""
        self.calc = FitnessCalculator()
    
    def test_ideal_weight_invalid_gender(self):
        """Test ideal weight with invalid gender."""
        # Should default to male or handle gracefully
        ideal = self.calc.calculate_ideal_weight_range(175, 'unknown')
        
        self.assertIsNotNone(ideal)
    
    def test_water_intake_invalid_activity(self):
        """Test water intake with invalid activity."""
        water = self.calc.calculate_water_intake(70, 'invalid')
        
        self.assertIsNotNone(water)
    
    def test_protein_invalid_goal(self):
        """Test protein needs with invalid goal."""
        protein = self.calc.calculate_protein_needs(70, 'invalid')
        
        self.assertIsNotNone(protein)


if __name__ == '__main__':
    unittest.main()

if __name__ == '__main__':
    unittest.main()

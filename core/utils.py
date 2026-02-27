"""
Utilities Module
Helper functions for tips, quotes, and additional features.
"""

import json
import os
import random
from typing import Optional, Dict, Any
from datetime import datetime


class HealthTips:
    """Provides health tips and motivational content."""
    
    def __init__(self, data_dir: str = None):
        """Initialize with data directory."""
        if data_dir is None:
            data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        
        self.data_dir = data_dir
        self.tips = self._load_tips()
        self.motivation = self._load_motivation()
    
    def _load_tips(self) -> Dict[str, Any]:
        """Load health tips from JSON file."""
        tips_path = os.path.join(self.data_dir, 'health_tips.json')
        try:
            with open(tips_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return {
                'daily_tips': ['Stay hydrated and exercise regularly!'],
                'workout_tips': ['Always warm up before exercising.'],
                'nutrition_tips': ['Eat a balanced diet with plenty of vegetables.'],
                'mental_health_tips': ['Remember, progress takes time. Be patient!']
            }
    
    def _load_motivation(self) -> Dict[str, Any]:
        """Load motivation quotes from JSON file."""
        motivation_path = os.path.join(self.data_dir, 'motivation.json')
        try:
            with open(motivation_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return {
                'motivation_quotes': [{'quote': 'You can do this!', 'author': 'Unknown'}],
                'progress_messages': ['Keep going!'],
                'streak_messages': {}
            }
    
    def get_random_tip(self, category: str = None) -> str:
        """
        Get a random health tip.
        
        Args:
            category: Optional category ('daily', 'workout', 'nutrition', 'mental')
            
        Returns:
            A random tip string.
        """
        if category:
            category_map = {
                'daily': 'daily_tips',
                'workout': 'workout_tips',
                'nutrition': 'nutrition_tips',
                'mental': 'mental_health_tips'
            }
            key = category_map.get(category, 'daily_tips')
            tips = self.tips.get(key, ['Stay healthy!'])
        else:
            # Random category
            all_tips = []
            for tips_list in self.tips.values():
                all_tips.extend(tips_list)
            tips = all_tips if all_tips else ['Stay healthy!']
        
        return random.choice(tips)
    
    def get_motivational_quote(self) -> str:
        """
        Get a random motivational quote.
        
        Returns:
            Formatted quote string.
        """
        quotes = self.motivation.get('motivation_quotes', [])
        if not quotes:
            return "You've got this! Keep pushing!"
        
        quote_data = random.choice(quotes)
        return f'"{quote_data["quote"]}" - {quote_data["author"]}'
    
    def get_progress_message(self) -> str:
        """Get a random progress encouragement message."""
        messages = self.motivation.get('progress_messages', ['Keep going!'])
        return random.choice(messages)
    
    def get_streak_message(self, days: int) -> Optional[str]:
        """Get message for a streak milestone."""
        streak_msgs = self.motivation.get('streak_messages', {})
        
        milestones = [3, 7, 14, 30, 60, 90, 180, 365]
        for milestone in milestones:
            if days == milestone:
                key = f'{milestone}_days'
                return streak_msgs.get(key)
        
        return None
    
    def get_tip_of_the_day(self) -> str:
        """Get a consistent tip for the day (same tip all day)."""
        # Use date as seed for consistent daily tip
        today = datetime.now().strftime('%Y-%m-%d')
        random.seed(hash(today))
        tip = self.get_random_tip()
        random.seed()  # Reset seed
        return tip


class FitnessCalculator:
    """Additional fitness calculations and utilities."""
    
    @staticmethod
    def calculate_ideal_weight_range(height_cm: float, gender: str = 'male') -> Dict[str, float]:
        """
        Calculate ideal weight range based on height.
        Uses BMI range of 18.5-24.9.
        
        Args:
            height_cm: Height in centimeters.
            gender: 'male' or 'female' (for frame considerations).
            
        Returns:
            Dictionary with min and max ideal weight.
        """
        height_m = height_cm / 100
        min_weight = 18.5 * (height_m ** 2)
        max_weight = 24.9 * (height_m ** 2)
        
        return {
            'min': round(min_weight, 1),
            'max': round(max_weight, 1)
        }
    
    @staticmethod
    def calculate_water_intake(weight_kg: float, activity_level: str = 'moderate') -> Dict[str, float]:
        """
        Calculate recommended daily water intake.
        
        Args:
            weight_kg: Weight in kilograms.
            activity_level: 'low', 'moderate', 'high'
            
        Returns:
            Dictionary with water intake in liters and glasses.
        """
        base_ml_per_kg = {
            'low': 30,
            'moderate': 35,
            'high': 40
        }
        
        ml_per_kg = base_ml_per_kg.get(activity_level, 35)
        total_ml = weight_kg * ml_per_kg
        
        return {
            'liters': round(total_ml / 1000, 1),
            'glasses': round(total_ml / 250)  # 250ml per glass
        }
    
    @staticmethod
    def calculate_protein_needs(weight_kg: float, goal: str = 'maintenance') -> Dict[str, float]:
        """
        Calculate daily protein requirements.
        
        Args:
            weight_kg: Weight in kilograms.
            goal: 'weight_loss', 'maintenance', 'weight_gain'
            
        Returns:
            Dictionary with min and max protein in grams.
        """
        protein_ranges = {
            'weight_loss': (1.2, 1.5),
            'maintenance': (0.8, 1.2),
            'weight_gain': (1.6, 2.2)
        }
        
        min_mult, max_mult = protein_ranges.get(goal, (0.8, 1.2))
        
        return {
            'min': round(weight_kg * min_mult),
            'max': round(weight_kg * max_mult)
        }
    
    @staticmethod
    def calculate_macro_split(calories: float, goal: str = 'maintenance') -> Dict[str, Any]:
        """
        Calculate macronutrient split based on calories and goal.
        
        Args:
            calories: Daily calorie target.
            goal: 'weight_loss', 'maintenance', 'weight_gain'
            
        Returns:
            Dictionary with protein, carbs, fat in grams and percentages.
        """
        # Macro splits by goal (protein%, carbs%, fat%)
        splits = {
            'weight_loss': (30, 40, 30),
            'maintenance': (25, 45, 30),
            'weight_gain': (25, 50, 25)
        }
        
        protein_pct, carbs_pct, fat_pct = splits.get(goal, (25, 45, 30))
        
        # Calories per gram: protein=4, carbs=4, fat=9
        protein_g = round((calories * protein_pct / 100) / 4)
        carbs_g = round((calories * carbs_pct / 100) / 4)
        fat_g = round((calories * fat_pct / 100) / 9)
        
        return {
            'protein': {'grams': protein_g, 'percentage': protein_pct},
            'carbs': {'grams': carbs_g, 'percentage': carbs_pct},
            'fat': {'grams': fat_g, 'percentage': fat_pct}
        }
    
    @staticmethod
    def get_bmi_category(bmi: float) -> Dict[str, Any]:
        """
        Get detailed BMI category information.
        
        Args:
            bmi: BMI value.
            
        Returns:
            Dictionary with category, health risks, and recommendations.
        """
        if bmi < 16:
            return {
                'category': 'Severely Underweight',
                'health_risk': 'High',
                'recommendation': 'Consult a healthcare provider immediately. Focus on nutrient-dense foods and gradual weight gain.'
            }
        elif bmi < 18.5:
            return {
                'category': 'Underweight',
                'health_risk': 'Moderate',
                'recommendation': 'Increase calorie intake with healthy foods. Add strength training to build muscle mass.'
            }
        elif bmi < 25:
            return {
                'category': 'Normal Weight',
                'health_risk': 'Low',
                'recommendation': 'Maintain your current healthy lifestyle. Focus on balanced nutrition and regular exercise.'
            }
        elif bmi < 30:
            return {
                'category': 'Overweight',
                'health_risk': 'Moderate',
                'recommendation': 'Create a modest calorie deficit. Increase physical activity, especially cardio and strength training.'
            }
        elif bmi < 35:
            return {
                'category': 'Obese Class I',
                'health_risk': 'High',
                'recommendation': 'Work with healthcare provider on weight loss plan. Focus on sustainable lifestyle changes.'
            }
        elif bmi < 40:
            return {
                'category': 'Obese Class II',
                'health_risk': 'Very High',
                'recommendation': 'Seek medical guidance. Consider supervised weight loss programs and lifestyle interventions.'
            }
        else:
            return {
                'category': 'Obese Class III',
                'health_risk': 'Extremely High',
                'recommendation': 'Medical intervention recommended. Consult healthcare providers for comprehensive treatment options.'
            }


class FoodDatabase:
    """Simple food nutrition database."""
    
    # Common foods with approximate nutrition per 100g
    FOODS = {
        'chicken breast': {'calories': 165, 'protein': 31, 'carbs': 0, 'fat': 3.6},
        'rice': {'calories': 130, 'protein': 2.7, 'carbs': 28, 'fat': 0.3},
        'brown rice': {'calories': 112, 'protein': 2.3, 'carbs': 24, 'fat': 0.8},
        'eggs': {'calories': 155, 'protein': 13, 'carbs': 1.1, 'fat': 11},
        'oatmeal': {'calories': 68, 'protein': 2.5, 'carbs': 12, 'fat': 1.4},
        'banana': {'calories': 89, 'protein': 1.1, 'carbs': 23, 'fat': 0.3},
        'apple': {'calories': 52, 'protein': 0.3, 'carbs': 14, 'fat': 0.2},
        'salmon': {'calories': 208, 'protein': 20, 'carbs': 0, 'fat': 13},
        'broccoli': {'calories': 34, 'protein': 2.8, 'carbs': 7, 'fat': 0.4},
        'sweet potato': {'calories': 86, 'protein': 1.6, 'carbs': 20, 'fat': 0.1},
        'greek yogurt': {'calories': 59, 'protein': 10, 'carbs': 3.6, 'fat': 0.7},
        'almonds': {'calories': 579, 'protein': 21, 'carbs': 22, 'fat': 50},
        'avocado': {'calories': 160, 'protein': 2, 'carbs': 9, 'fat': 15},
        'spinach': {'calories': 23, 'protein': 2.9, 'carbs': 3.6, 'fat': 0.4},
        'tofu': {'calories': 76, 'protein': 8, 'carbs': 1.9, 'fat': 4.8},
        'lentils': {'calories': 116, 'protein': 9, 'carbs': 20, 'fat': 0.4},
        'quinoa': {'calories': 120, 'protein': 4.4, 'carbs': 21, 'fat': 1.9},
        'cottage cheese': {'calories': 98, 'protein': 11, 'carbs': 3.4, 'fat': 4.3},
        'tuna': {'calories': 132, 'protein': 29, 'carbs': 0, 'fat': 1},
        'whole milk': {'calories': 61, 'protein': 3.2, 'carbs': 4.8, 'fat': 3.3},
        'beef': {'calories': 250, 'protein': 26, 'carbs': 0, 'fat': 15},
        'pasta': {'calories': 131, 'protein': 5, 'carbs': 25, 'fat': 1.1},
        'bread': {'calories': 265, 'protein': 9, 'carbs': 49, 'fat': 3.2},
        'peanut butter': {'calories': 588, 'protein': 25, 'carbs': 20, 'fat': 50},
        'olive oil': {'calories': 884, 'protein': 0, 'carbs': 0, 'fat': 100}
    }
    
    @classmethod
    def get_nutrition(cls, food: str) -> Optional[Dict[str, Any]]:
        """Get nutrition info for a food item."""
        food = food.lower().strip()
        return cls.FOODS.get(food)
    
    @classmethod
    def search_foods(cls, query: str) -> list:
        """Search for foods matching query."""
        query = query.lower()
        return [food for food in cls.FOODS.keys() if query in food]
    
    @classmethod
    def get_high_protein_foods(cls, limit: int = 10) -> list:
        """Get foods sorted by protein content."""
        sorted_foods = sorted(cls.FOODS.items(), key=lambda x: x[1]['protein'], reverse=True)
        return [(food, data['protein']) for food, data in sorted_foods[:limit]]
    
    @classmethod
    def get_low_calorie_foods(cls, limit: int = 10) -> list:
        """Get foods sorted by calorie content (lowest first)."""
        sorted_foods = sorted(cls.FOODS.items(), key=lambda x: x[1]['calories'])
        return [(food, data['calories']) for food, data in sorted_foods[:limit]]

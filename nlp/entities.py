"""
Entity Extraction Module
Regex-based extraction for weight, height, age, and other fitness-related entities.
"""

import re
from typing import Dict, Optional, Any


class EntityExtractor:
    """
    Entity extractor for fitness-related information using regex patterns.
    Extracts: weight, height, age, goals, and other relevant entities.
    """
    
    def __init__(self):
        """Initialize the entity extractor with regex patterns."""
        # Compile regex patterns for better performance
        self._compile_patterns()
    
    def _compile_patterns(self):
        """Compile regex patterns for entity extraction."""
        # Weight patterns
        self.weight_kg_pattern = re.compile(
            r'(\d+(?:\.\d+)?)\s*(?:kg|kgs|kilogram|kilograms|kilos)', re.IGNORECASE
        )
        self.weight_lb_pattern = re.compile(
            r'(\d+(?:\.\d+)?)\s*(?:lb|lbs|pound|pounds)', re.IGNORECASE
        )
        self.weight_simple_pattern = re.compile(
            r'(?:weigh|weight\s+(?:is|of)?)\s*(\d+(?:\.\d+)?)', re.IGNORECASE
        )
        
        # Height patterns
        self.height_cm_pattern = re.compile(
            r'(\d+(?:\.\d+)?)\s*(?:cm|cms|centimeter|centimeters)', re.IGNORECASE
        )
        self.height_m_pattern = re.compile(
            r'(\d+(?:\.\d+)?)\s*(?:m|meter|meters)\b', re.IGNORECASE
        )
        self.height_ft_in_pattern = re.compile(
            r"(\d+)\s*(?:'|feet|foot|ft)\s*(\d+)?\s*(?:\"|inches|inch|in)?", re.IGNORECASE
        )
        self.height_simple_pattern = re.compile(
            r'height\s+(?:is|of)?\s*(\d+(?:\.\d+)?)', re.IGNORECASE
        )
        
        # Age patterns
        self.age_patterns = [
            re.compile(r'(\d+)\s*years?\s*old', re.IGNORECASE),
            re.compile(r'age\s*(?:is|of)?\s*(\d+)', re.IGNORECASE),
            re.compile(r'aged\s*(\d+)', re.IGNORECASE),
            re.compile(r"i'm\s*(\d+)\s*(?:years?)?", re.IGNORECASE),
            re.compile(r"im\s*(\d+)\s*(?:years?)?", re.IGNORECASE),
            re.compile(r"i\s+am\s+(\d+)\s*(?:years?)?", re.IGNORECASE),
        ]
    
    def extract_entities(self, text: str) -> Dict[str, Any]:
        """
        Extract all relevant entities from text.
        
        Args:
            text: Input text to extract entities from.
            
        Returns:
            Dictionary containing extracted entities.
        """
        entities = {
            'weight': None,
            'height': None,
            'age': None,
            'goal': None,
            'activity_level': None
        }
        
        # Extract using custom regex patterns (more reliable for numbers)
        entities['weight'] = self._extract_weight(text)
        entities['height'] = self._extract_height(text)
        entities['age'] = self._extract_age(text)
        entities['goal'] = self._extract_goal(text)
        entities['activity_level'] = self._extract_activity_level(text)
        
        return entities
    
    def _extract_weight(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Extract weight from text.
        
        Args:
            text: Input text.
            
        Returns:
            Dictionary with value and unit, or None.
        """
        text = text.lower()
        
        # Pattern for kg
        kg_pattern = r'(\d+(?:\.\d+)?)\s*(?:kg|kgs|kilogram|kilograms|kilos)'
        match = re.search(kg_pattern, text)
        if match:
            return {'value': float(match.group(1)), 'unit': 'kg'}
        
        # Pattern for pounds
        lb_pattern = r'(\d+(?:\.\d+)?)\s*(?:lb|lbs|pound|pounds)'
        match = re.search(lb_pattern, text)
        if match:
            # Convert to kg
            value_lb = float(match.group(1))
            value_kg = value_lb * 0.453592
            return {'value': round(value_kg, 2), 'unit': 'kg', 'original': f"{value_lb} lbs"}
        
        # Simple pattern: "weigh X" or "weight is X"
        simple_pattern = r'(?:weigh|weight\s+(?:is|of)?)\s*(\d+(?:\.\d+)?)'
        match = re.search(simple_pattern, text)
        if match:
            return {'value': float(match.group(1)), 'unit': 'kg'}  # Assume kg
        
        return None
    
    def _extract_height(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Extract height from text.
        
        Args:
            text: Input text.
            
        Returns:
            Dictionary with value and unit, or None.
        """
        text = text.lower()
        
        # Pattern for cm
        cm_pattern = r'(\d+(?:\.\d+)?)\s*(?:cm|cms|centimeter|centimeters)'
        match = re.search(cm_pattern, text)
        if match:
            return {'value': float(match.group(1)), 'unit': 'cm'}
        
        # Pattern for meters
        m_pattern = r'(\d+(?:\.\d+)?)\s*(?:m|meter|meters)\b'
        match = re.search(m_pattern, text)
        if match:
            value_m = float(match.group(1))
            value_cm = value_m * 100
            return {'value': round(value_cm, 2), 'unit': 'cm', 'original': f"{value_m} m"}
        
        # Pattern for feet and inches (e.g., "5 feet 10 inches", "5'10", "5 ft 10 in")
        feet_inches_pattern = r"(\d+)\s*(?:'|feet|foot|ft)\s*(\d+)?\s*(?:\"|inches|inch|in)?"
        match = re.search(feet_inches_pattern, text)
        if match:
            feet = int(match.group(1))
            inches = int(match.group(2)) if match.group(2) else 0
            value_cm = (feet * 30.48) + (inches * 2.54)
            return {'value': round(value_cm, 2), 'unit': 'cm', 'original': f"{feet}'{inches}\""}
        
        # Simple pattern: "height is X"
        simple_pattern = r'height\s+(?:is|of)?\s*(\d+(?:\.\d+)?)'
        match = re.search(simple_pattern, text)
        if match:
            return {'value': float(match.group(1)), 'unit': 'cm'}  # Assume cm
        
        return None
    
    def _extract_age(self, text: str) -> Optional[int]:
        """
        Extract age from text.
        
        Args:
            text: Input text.
            
        Returns:
            Age as integer, or None.
        """
        text = text.lower()
        
        # Pattern: "X years old", "age X", "X years"
        patterns = [
            r'(\d+)\s*years?\s*old',
            r'age\s*(?:is|of)?\s*(\d+)',
            r'aged\s*(\d+)',
            r"i'm\s*(\d+)\s*(?:years?)?",
            r"im\s*(\d+)\s*(?:years?)?",
            r"i\s+am\s+(\d+)\s*(?:years?)?"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                age = int(match.group(1))
                if 10 <= age <= 120:  # Reasonable age range
                    return age
        
        return None
    
    def _extract_goal(self, text: str) -> Optional[str]:
        """
        Extract fitness goal from text.
        
        Args:
            text: Input text.
            
        Returns:
            Goal string, or None.
        """
        text = text.lower()
        
        # Weight loss indicators
        loss_keywords = ['lose weight', 'weight loss', 'fat loss', 'burn fat', 'slim down', 
                        'reduce weight', 'cut weight', 'lose fat', 'get lean', 'shred']
        for keyword in loss_keywords:
            if keyword in text:
                return 'weight_loss'
        
        # Weight gain indicators
        gain_keywords = ['gain weight', 'weight gain', 'bulk up', 'build muscle', 
                        'gain mass', 'put on weight', 'muscle building', 'bulking',
                        'gain muscle', 'increase weight']
        for keyword in gain_keywords:
            if keyword in text:
                return 'weight_gain'
        
        # Maintenance indicators
        maintain_keywords = ['maintain weight', 'stay fit', 'maintain fitness', 
                           'keep weight', 'maintenance', 'stay healthy']
        for keyword in maintain_keywords:
            if keyword in text:
                return 'maintenance'
        
        return None
    
    def _extract_activity_level(self, text: str) -> Optional[str]:
        """
        Extract activity level from text.
        
        Args:
            text: Input text.
            
        Returns:
            Activity level string, or None.
        """
        text = text.lower()
        
        if any(word in text for word in ['sedentary', 'desk job', 'no exercise', 'inactive']):
            return 'sedentary'
        elif any(word in text for word in ['lightly active', 'light exercise', 'walk']):
            return 'lightly_active'
        elif any(word in text for word in ['moderately active', 'moderate exercise', 'gym 3']):
            return 'moderately_active'
        elif any(word in text for word in ['very active', 'heavy exercise', 'athlete', 'gym daily']):
            return 'very_active'
        elif any(word in text for word in ['extremely active', 'professional athlete', 'physical job']):
            return 'extremely_active'
        
        return None
    
    def parse_numbers(self, text: str) -> list:
        """
        Extract all numbers from text.
        
        Args:
            text: Input text.
            
        Returns:
            List of numbers found in text.
        """
        numbers = re.findall(r'\d+(?:\.\d+)?', text)
        return [float(n) for n in numbers]

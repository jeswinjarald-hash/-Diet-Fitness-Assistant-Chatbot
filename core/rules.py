"""
Rules Engine Module
Rule-based reasoning for generating diet, workout, BMI, and goal-based responses.
"""

from typing import Dict, Any, Optional, List
from .memory import ConversationMemory


class RulesEngine:
    """
    Rule-based reasoning engine for fitness and diet recommendations.
    Generates personalized responses based on user data and goals.
    """
    
    def __init__(self, memory: ConversationMemory):
        """
        Initialize the rules engine.
        
        Args:
            memory: ConversationMemory instance for accessing user data.
        """
        self.memory = memory
    
    def calculate_bmi(self, weight_kg: float, height_cm: float) -> Dict[str, Any]:
        """
        Calculate BMI and return analysis.
        
        Args:
            weight_kg: Weight in kilograms.
            height_cm: Height in centimeters.
            
        Returns:
            Dictionary with BMI value and category.
        """
        height_m = height_cm / 100
        bmi = weight_kg / (height_m ** 2)
        
        if bmi < 18.5:
            category = "Underweight"
            advice = "Consider a calorie surplus diet with strength training to gain healthy weight."
        elif 18.5 <= bmi < 25:
            category = "Normal weight"
            advice = "Great! Maintain your current lifestyle with balanced nutrition and regular exercise."
        elif 25 <= bmi < 30:
            category = "Overweight"
            advice = "Consider a moderate calorie deficit with cardio and strength training."
        else:
            category = "Obese"
            advice = "It's recommended to consult a healthcare provider and start with low-impact exercises."
        
        return {
            'bmi': round(bmi, 2),
            'category': category,
            'advice': advice
        }
    
    def calculate_bmr(self, weight_kg: float, height_cm: float, age: int, gender: str = 'male') -> float:
        """
        Calculate Basal Metabolic Rate using Mifflin-St Jeor equation.
        
        Args:
            weight_kg: Weight in kilograms.
            height_cm: Height in centimeters.
            age: Age in years.
            gender: 'male' or 'female'.
            
        Returns:
            BMR value in calories.
        """
        if gender.lower() == 'male':
            bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
        else:
            bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161
        
        return round(bmr, 0)
    
    def calculate_tdee(self, bmr: float, activity_level: str = 'moderately_active') -> float:
        """
        Calculate Total Daily Energy Expenditure.
        
        Args:
            bmr: Basal Metabolic Rate.
            activity_level: Activity level string.
            
        Returns:
            TDEE value in calories.
        """
        activity_multipliers = {
            'sedentary': 1.2,
            'lightly_active': 1.375,
            'moderately_active': 1.55,
            'very_active': 1.725,
            'extremely_active': 1.9
        }
        
        multiplier = activity_multipliers.get(activity_level, 1.55)
        return round(bmr * multiplier, 0)
    
    def get_calorie_recommendation(self, goal: str) -> Dict[str, Any]:
        """
        Get calorie recommendation based on goal and user data.
        
        Args:
            goal: Fitness goal ('weight_loss', 'weight_gain', 'maintenance').
            
        Returns:
            Dictionary with calorie recommendations.
        """
        user_data = self.memory.get_user_data()
        
        # Check if we have necessary data
        missing = []
        if not user_data.get('weight'):
            missing.append('weight')
        if not user_data.get('height'):
            missing.append('height')
        if not user_data.get('age'):
            missing.append('age')
        
        if missing:
            return {
                'success': False,
                'message': f"I need your {', '.join(missing)} to calculate your calorie needs. Please provide this information."
            }
        
        # Calculate BMR and TDEE
        weight = user_data['weight']['value'] if isinstance(user_data['weight'], dict) else user_data['weight']
        height = user_data['height']['value'] if isinstance(user_data['height'], dict) else user_data['height']
        age = user_data['age']
        activity = user_data.get('activity_level', 'moderately_active')
        
        bmr = self.calculate_bmr(weight, height, age)
        tdee = self.calculate_tdee(bmr, activity)
        
        # Adjust based on goal
        if goal == 'weight_loss':
            target_calories = tdee - 500  # 500 calorie deficit
            description = f"For weight loss, aim for {int(target_calories)} calories/day (500 calorie deficit)."
        elif goal == 'weight_gain':
            target_calories = tdee + 300  # 300 calorie surplus
            description = f"For weight gain, aim for {int(target_calories)} calories/day (300 calorie surplus)."
        else:  # maintenance
            target_calories = tdee
            description = f"For maintenance, aim for {int(target_calories)} calories/day."
        
        return {
            'success': True,
            'bmr': bmr,
            'tdee': tdee,
            'target_calories': int(target_calories),
            'description': description
        }
    
    def generate_diet_plan(self, goal: Optional[str] = None) -> str:
        """
        Generate a diet plan based on user's goal.
        
        Args:
            goal: Fitness goal. If None, uses stored goal.
            
        Returns:
            Diet plan as string.
        """
        if goal is None:
            goal = self.memory.get_goal()
        
        if goal is None:
            return ("I'd love to create a personalized diet plan for you! "
                   "Please tell me your goal - are you looking to lose weight, gain weight, or maintain?")
        
        user_data = self.memory.get_user_data()
        calorie_info = self.get_calorie_recommendation(goal)
        
        if goal == 'weight_loss':
            plan = self._get_weight_loss_diet(calorie_info)
        elif goal == 'weight_gain':
            plan = self._get_weight_gain_diet(calorie_info)
        else:
            plan = self._get_maintenance_diet(calorie_info)
        
        return plan
    
    def _get_weight_loss_diet(self, calorie_info: Dict) -> str:
        """Generate weight loss diet plan."""
        if not calorie_info.get('success'):
            calories_text = "a moderate calorie deficit"
        else:
            calories_text = f"around {calorie_info['target_calories']} calories/day"
        
        return f"""
🥗 **WEIGHT LOSS DIET PLAN**

**Daily Target:** {calories_text}

**Breakfast (25% of calories):**
- Option 1: Oatmeal with berries and a boiled egg
- Option 2: Greek yogurt with nuts and fruits
- Option 3: Whole grain toast with avocado and eggs

**Lunch (35% of calories):**
- Option 1: Grilled chicken salad with olive oil dressing
- Option 2: Quinoa bowl with vegetables and lean protein
- Option 3: Lentil soup with whole grain bread

**Dinner (30% of calories):**
- Option 1: Baked fish with steamed vegetables
- Option 2: Grilled chicken breast with roasted veggies
- Option 3: Stir-fried tofu with brown rice

**Snacks (10% of calories):**
- Fruits, nuts (handful), or vegetables with hummus

**Tips:**
- Drink 8-10 glasses of water daily
- Avoid processed foods and sugary drinks
- Eat slowly and mindfully
- Include fiber-rich foods to stay full longer
"""
    
    def _get_weight_gain_diet(self, calorie_info: Dict) -> str:
        """Generate weight gain diet plan."""
        if not calorie_info.get('success'):
            calories_text = "a calorie surplus"
        else:
            calories_text = f"around {calorie_info['target_calories']} calories/day"
        
        return f"""
🍖 **WEIGHT GAIN DIET PLAN**

**Daily Target:** {calories_text}

**Breakfast (25% of calories):**
- Option 1: 3 whole eggs with toast and peanut butter, banana smoothie
- Option 2: Oatmeal with whole milk, nuts, honey, and banana
- Option 3: Pancakes with Greek yogurt and berries

**Lunch (30% of calories):**
- Option 1: Chicken breast with rice and vegetables
- Option 2: Pasta with meat sauce and cheese
- Option 3: Rice bowl with double protein and avocado

**Pre-Workout Snack:**
- Banana with peanut butter or a protein shake

**Dinner (30% of calories):**
- Option 1: Salmon with mashed potatoes and vegetables
- Option 2: Lean beef steak with sweet potato
- Option 3: Chicken curry with rice

**Evening Snack (15% of calories):**
- Protein shake with milk, cottage cheese, or nuts

**Tips:**
- Eat 5-6 meals per day instead of 3 large ones
- Include protein in every meal (1.6-2.2g per kg)
- Don't skip meals
- Add healthy fats (olive oil, nuts, avocado)
- Drink calories (smoothies, milk)
"""
    
    def _get_maintenance_diet(self, calorie_info: Dict) -> str:
        """Generate maintenance diet plan."""
        if not calorie_info.get('success'):
            calories_text = "maintenance calories"
        else:
            calories_text = f"around {calorie_info['target_calories']} calories/day"
        
        return f"""
🥑 **MAINTENANCE DIET PLAN**

**Daily Target:** {calories_text}

**Balanced Macros:**
- Protein: 25-30% of calories
- Carbs: 45-50% of calories
- Fats: 25-30% of calories

**Breakfast:**
- Whole grain cereal with milk and fruit
- OR Eggs with toast and vegetables

**Lunch:**
- Balanced plate: 1/2 vegetables, 1/4 protein, 1/4 carbs
- Examples: Chicken salad, grain bowls, sandwiches with lean meat

**Dinner:**
- Lean protein with vegetables and whole grains
- Examples: Grilled fish with quinoa, chicken stir-fry

**Snacks:**
- Fresh fruits, nuts, yogurt, or vegetables

**Tips:**
- Listen to your hunger cues
- Stay consistent with meal timing
- Stay active with regular exercise
- Allow occasional treats in moderation
"""
    
    def generate_workout_plan(self, goal: Optional[str] = None, level: str = 'beginner') -> str:
        """
        Generate a workout plan based on goal and fitness level.
        
        Args:
            goal: Fitness goal. If None, uses stored goal.
            level: Fitness level ('beginner', 'intermediate', 'advanced').
            
        Returns:
            Workout plan as string.
        """
        if goal is None:
            goal = self.memory.get_goal()
        
        if goal is None:
            goal = 'maintenance'
        
        if goal == 'weight_loss':
            return self._get_fat_loss_workout(level)
        elif goal == 'weight_gain':
            return self._get_muscle_building_workout(level)
        else:
            return self._get_general_fitness_workout(level)
    
    def _get_fat_loss_workout(self, level: str) -> str:
        """Generate fat loss workout plan."""
        if level == 'beginner':
            intensity = "low to moderate"
            cardio = "20-30 minutes"
        elif level == 'intermediate':
            intensity = "moderate to high"
            cardio = "30-45 minutes"
        else:
            intensity = "high"
            cardio = "45-60 minutes"
        
        return f"""
🏃 **FAT LOSS WORKOUT PLAN** ({level.title()} Level)

**Weekly Schedule:**

**Day 1 - Full Body Strength + Cardio:**
- Squats: 3x12
- Push-ups: 3x10-15
- Dumbbell rows: 3x12
- Lunges: 3x10 each leg
- Plank: 3x30 seconds
- Cardio: {cardio} brisk walking/cycling

**Day 2 - Cardio Focus:**
- HIIT or steady-state cardio: {cardio}
- Core exercises: Crunches, leg raises, bicycle crunches

**Day 3 - Rest or Light Activity:**
- Light stretching or yoga
- 30-minute walk

**Day 4 - Upper Body + Cardio:**
- Push-ups: 3x12
- Shoulder press: 3x12
- Bicep curls: 3x15
- Tricep dips: 3x12
- Cardio: {cardio}

**Day 5 - Lower Body + Cardio:**
- Squats: 4x15
- Deadlifts: 3x12
- Leg press or lunges: 3x12
- Calf raises: 3x20
- Cardio: {cardio}

**Day 6 - Active Recovery:**
- Light yoga or stretching
- Swimming or cycling

**Day 7 - Rest**

**Tips:**
- Intensity: {intensity}
- Keep rest periods short (30-60 seconds)
- Stay hydrated
- Combine with calorie deficit diet
"""
    
    def _get_muscle_building_workout(self, level: str) -> str:
        """Generate muscle building workout plan."""
        if level == 'beginner':
            sets = "3"
            reps = "10-12"
        elif level == 'intermediate':
            sets = "4"
            reps = "8-12"
        else:
            sets = "4-5"
            reps = "6-10"
        
        return f"""
💪 **MUSCLE BUILDING WORKOUT PLAN** ({level.title()} Level)

**Weekly Schedule (Push/Pull/Legs Split):**

**Day 1 - Push (Chest, Shoulders, Triceps):**
- Bench press: {sets}x{reps}
- Incline dumbbell press: {sets}x{reps}
- Overhead shoulder press: {sets}x{reps}
- Lateral raises: 3x15
- Tricep pushdowns: 3x12
- Tricep dips: 3x10

**Day 2 - Pull (Back, Biceps):**
- Deadlifts: {sets}x{reps}
- Lat pulldowns: {sets}x{reps}
- Barbell rows: {sets}x{reps}
- Face pulls: 3x15
- Barbell curls: 3x12
- Hammer curls: 3x12

**Day 3 - Legs:**
- Squats: {sets}x{reps}
- Leg press: {sets}x{reps}
- Romanian deadlifts: {sets}x{reps}
- Leg curls: 3x12
- Leg extensions: 3x12
- Calf raises: 4x15

**Day 4 - Rest**

**Day 5 - Push (variation)**

**Day 6 - Pull (variation)**

**Day 7 - Legs (variation) or Rest**

**Tips:**
- Progressive overload: Increase weight gradually
- Rest 2-3 minutes between heavy sets
- Prioritize compound movements
- Get 7-8 hours of sleep
- Eat in calorie surplus with high protein
"""
    
    def _get_general_fitness_workout(self, level: str) -> str:
        """Generate general fitness workout plan."""
        return f"""
🏋️ **GENERAL FITNESS WORKOUT PLAN** ({level.title()} Level)

**Weekly Schedule:**

**Day 1 - Full Body Strength:**
- Squats: 3x12
- Push-ups: 3x12
- Dumbbell rows: 3x12
- Lunges: 3x10 each leg
- Plank: 3x45 seconds
- Shoulder press: 3x12

**Day 2 - Cardio & Core:**
- 30-40 minutes moderate cardio (running, cycling, swimming)
- Core circuit: Planks, crunches, leg raises, Russian twists

**Day 3 - Active Recovery:**
- Yoga or stretching (30 minutes)
- Light walk

**Day 4 - Upper Body Focus:**
- Bench press or push-ups: 3x12
- Rows: 3x12
- Shoulder exercises: 3x12
- Biceps & triceps: 3x12 each
- Core work

**Day 5 - Lower Body & Cardio:**
- Squats: 3x15
- Deadlifts: 3x12
- Lunges: 3x10
- Calf raises: 3x20
- 20 minutes cardio

**Day 6 - Cardio or Sports:**
- 45-60 minutes of preferred activity
- Swimming, cycling, hiking, sports

**Day 7 - Rest**

**Tips:**
- Mix cardio and strength for balanced fitness
- Stay consistent
- Listen to your body
- Have fun with it!
"""
    
    def process_bmi_request(self) -> str:
        """
        Process BMI calculation request using stored user data.
        
        Returns:
            BMI result string or request for more information.
        """
        user_data = self.memory.get_user_data()
        
        weight = user_data.get('weight')
        height = user_data.get('height')
        
        if not weight or not height:
            missing = []
            if not weight:
                missing.append('weight (in kg)')
            if not height:
                missing.append('height (in cm)')
            return f"To calculate your BMI, please tell me your {' and '.join(missing)}."
        
        weight_val = weight['value'] if isinstance(weight, dict) else weight
        height_val = height['value'] if isinstance(height, dict) else height
        
        result = self.calculate_bmi(weight_val, height_val)
        
        return f"""
📊 **Your BMI Results:**

- **BMI:** {result['bmi']}
- **Category:** {result['category']}

**Recommendation:** {result['advice']}
"""
    
    def get_personalized_response(self, intent: str, entities: Dict[str, Any]) -> Optional[str]:
        """
        Generate personalized response based on intent and extracted entities.
        
        Args:
            intent: Detected intent.
            entities: Extracted entities from user input.
            
        Returns:
            Personalized response string, or None to use default response.
        """
        # Update memory with new entities
        if entities.get('weight'):
            self.memory.update_user_data('weight', entities['weight'])
        if entities.get('height'):
            self.memory.update_user_data('height', entities['height'])
        if entities.get('age'):
            self.memory.update_user_data('age', entities['age'])
        if entities.get('goal'):
            self.memory.set_goal(entities['goal'])
        if entities.get('activity_level'):
            self.memory.update_user_data('activity_level', entities['activity_level'])
        
        # Generate response based on intent
        if intent == 'bmi_calculate':
            return self.process_bmi_request()
        
        elif intent == 'diet_plan':
            return self.generate_diet_plan()
        
        elif intent == 'workout_plan':
            return self.generate_workout_plan()
        
        elif intent == 'weight_loss':
            self.memory.set_goal('weight_loss')
            return self.generate_diet_plan('weight_loss')
        
        elif intent == 'weight_gain':
            self.memory.set_goal('weight_gain')
            return self.generate_diet_plan('weight_gain')
        
        elif intent == 'maintenance':
            self.memory.set_goal('maintenance')
            return self.generate_diet_plan('maintenance')
        
        elif intent == 'calories':
            goal = self.memory.get_goal() or 'maintenance'
            result = self.get_calorie_recommendation(goal)
            if result['success']:
                return f"""
📊 **Your Calorie Needs:**

- **Basal Metabolic Rate (BMR):** {int(result['bmr'])} calories/day
- **Total Daily Energy Expenditure (TDEE):** {int(result['tdee'])} calories/day

{result['description']}
"""
            else:
                return result['message']
        
        elif intent == 'user_info':
            # Acknowledge user info update
            updates = []
            if entities.get('weight'):
                updates.append(f"weight ({entities['weight']['value']} kg)")
            if entities.get('height'):
                updates.append(f"height ({entities['height']['value']} cm)")
            if entities.get('age'):
                updates.append(f"age ({entities['age']} years)")
            
            if updates:
                return f"Got it! I've recorded your {', '.join(updates)}. This will help me give you personalized recommendations."
            return None
        
        elif intent == 'set_goal':
            if entities.get('goal'):
                goal_names = {
                    'weight_loss': 'lose weight',
                    'weight_gain': 'gain weight',
                    'maintenance': 'maintain your current weight'
                }
                goal_name = goal_names.get(entities['goal'], entities['goal'])
                return f"Great! I've set your goal to {goal_name}. I'll personalize my recommendations accordingly. Would you like a diet plan or workout plan?"
            return None
        
        elif intent == 'progress':
            return self.get_progress_report()
        
        elif intent == 'motivation':
            return self.get_motivation()
        
        elif intent == 'help':
            return self.get_help_menu()
        
        # Return None to use default response from intents
        return None
    
    def get_progress_report(self) -> str:
        """Generate a progress report based on stored user data."""
        user_data = self.memory.get_user_data()
        goal = self.memory.get_goal()
        
        report = "📈 **YOUR FITNESS PROFILE**\n\n"
        
        # User stats
        stats_section = ""
        if user_data.get('weight'):
            w = user_data['weight']
            weight_val = w['value'] if isinstance(w, dict) else w
            stats_section += f"- **Weight:** {weight_val} kg\n"
        
        if user_data.get('height'):
            h = user_data['height']
            height_val = h['value'] if isinstance(h, dict) else h
            stats_section += f"- **Height:** {height_val} cm\n"
        
        if user_data.get('age'):
            stats_section += f"- **Age:** {user_data['age']} years\n"
        
        if user_data.get('activity_level'):
            stats_section += f"- **Activity Level:** {user_data['activity_level'].replace('_', ' ').title()}\n"
        
        if stats_section:
            report += "**Your Stats:**\n" + stats_section + "\n"
        else:
            report += "I don't have your stats yet. Tell me your weight, height, and age!\n\n"
        
        # Goal
        if goal:
            goal_names = {
                'weight_loss': '🎯 Lose Weight',
                'weight_gain': '🎯 Gain Weight/Muscle',
                'maintenance': '🎯 Maintain Current Weight'
            }
            report += f"**Current Goal:** {goal_names.get(goal, goal)}\n\n"
        else:
            report += "**Current Goal:** Not set yet. Tell me your fitness goal!\n\n"
        
        # BMI if we have weight and height
        if user_data.get('weight') and user_data.get('height'):
            w = user_data['weight']
            h = user_data['height']
            weight_val = w['value'] if isinstance(w, dict) else w
            height_val = h['value'] if isinstance(h, dict) else h
            bmi_result = self.calculate_bmi(weight_val, height_val)
            report += f"**BMI:** {bmi_result['bmi']} ({bmi_result['category']})\n\n"
        
        # Calorie info if we have all data
        if user_data.get('weight') and user_data.get('height') and user_data.get('age'):
            cal_info = self.get_calorie_recommendation(goal or 'maintenance')
            if cal_info.get('success'):
                report += f"**Daily Calorie Needs:**\n"
                report += f"- BMR: {int(cal_info['bmr'])} cal\n"
                report += f"- TDEE: {int(cal_info['tdee'])} cal\n"
                report += f"- Target: {int(cal_info['target_calories'])} cal\n"
        
        report += "\n💪 Keep tracking your progress!"
        return report
    
    def get_motivation(self) -> str:
        """Get a motivational message with tips."""
        try:
            from .utils import HealthTips
            tips = HealthTips()
            quote = tips.get_motivational_quote()
            tip = tips.get_random_tip()
            
            return f"""
💪 **MOTIVATION BOOST**

{quote}

📝 **Tip of the moment:**
{tip}

Remember: Every step forward, no matter how small, is progress!
"""
        except Exception:
            return """
💪 **MOTIVATION BOOST**

"The only bad workout is the one that didn't happen!"

Remember: Every step forward, no matter how small, is progress. You've got this!
"""
    
    def get_help_menu(self) -> str:
        """Get comprehensive help menu."""
        return """
📚 **HOW I CAN HELP YOU**

**Health Calculations:**
- "Calculate my BMI" - Get your Body Mass Index
- "How many calories should I eat" - Get calorie recommendations
- "How much protein do I need" - Protein requirements

**Diet & Nutrition:**
- "Give me a diet plan" - Personalized meal plans
- "Healthy breakfast ideas" - Meal suggestions
- "Healthy snack ideas" - Smart snacking options

**Fitness & Workouts:**
- "Workout plan" - Exercise routines
- "Home workout" - No-equipment exercises
- "Cardio exercises" - Cardio recommendations
- "Strength training tips" - Build muscle

**Goals & Tracking:**
- "I want to lose weight" - Weight loss guidance
- "I want to gain weight" - Muscle building tips
- "Show my progress" - View your profile

**Other Topics:**
- "Motivate me" - Get inspired
- "Sleep advice" - Recovery tips
- "Supplement advice" - Supplement info
- "Stretching routine" - Flexibility exercises

**Commands:**
- `info` - View what I know about you
- `reset` - Start fresh
- `debug <msg>` - See intent analysis
- `exit` - End conversation

Just ask naturally - I understand many variations!
"""
    
    def get_daily_greeting(self) -> str:
        """Get a personalized daily greeting with tip."""
        from datetime import datetime
        
        hour = datetime.now().hour
        if hour < 12:
            time_greeting = "Good morning"
        elif hour < 17:
            time_greeting = "Good afternoon"
        else:
            time_greeting = "Good evening"
        
        try:
            from .utils import HealthTips
            tips = HealthTips()
            tip = tips.get_tip_of_the_day()
            tip_section = f"\n\n📝 **Tip of the day:** {tip}"
        except Exception:
            tip_section = ""
        
        user_data = self.memory.get_user_data()
        goal = self.memory.get_goal()
        name = user_data.get('name')
        
        # Include name if available
        name_part = f", {name}" if name else ""
        
        personalization = ""
        if goal:
            goal_messages = {
                'weight_loss': "Let's keep working towards your weight loss goal!",
                'weight_gain': "Ready to build some muscle today?",
                'maintenance': "Let's maintain that healthy lifestyle!"
            }
            personalization = f" {goal_messages.get(goal, '')}"
        
        return f"{time_greeting}{name_part}! 👋{personalization}{tip_section}"
    
    def handle_intent(self, intent: str) -> str:
        """
        Handle an intent with a default response.
        
        Args:
            intent: The detected intent string.
            
        Returns:
            A default response string for the intent.
        """
        # Default responses for various intents
        responses = {
            'greeting': "Hello! How can I help you with your fitness and diet goals today?",
            'goodbye': "Goodbye! Take care and stay healthy!",
            'thanks': "You're welcome! Let me know if you need anything else.",
            'help': self.get_help_menu(),
            'motivation': self.get_motivation(),
            'unknown': "I'm not sure I understand. Try asking about diet plans, workouts, BMI, or calories.",
        }
        
        return responses.get(intent, responses['unknown'])
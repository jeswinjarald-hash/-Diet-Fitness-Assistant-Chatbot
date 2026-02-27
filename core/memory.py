"""
Conversation Memory Module
Stores user goals, preferences, and personal data for personalized responses.
Enhanced with streak tracking, progress history, and statistics.
"""

from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import json
import os


class ConversationMemory:
    """
    Manages conversation memory to remember user information,
    goals, conversation history, streaks, and progress tracking.
    """
    
    def __init__(self, data_dir: str = None):
        """Initialize conversation memory."""
        self._data_dir = data_dir or os.path.dirname(os.path.dirname(__file__))
        self._user_data: Dict[str, Any] = {
            'weight': None,       # {'value': float, 'unit': str}
            'height': None,       # {'value': float, 'unit': str}
            'age': None,          # int
            'gender': None,       # str
            'activity_level': None,  # str
            'goal': None,         # str: 'weight_loss', 'weight_gain', 'maintenance'
            'name': None,         # User's name
            'target_weight': None # Target weight goal
        }
        self._conversation_history: List[Dict[str, Any]] = []
        self._context: Dict[str, Any] = {
            'last_intent': None,
            'last_entities': None,
            'awaiting_response': None  # What info we're waiting for
        }
        self._session_start = datetime.now()
        
        # Streak and progress tracking
        self._streak_data: Dict[str, Any] = {
            'current_streak': 0,
            'longest_streak': 0,
            'last_active_date': None,
            'total_sessions': 0,
            'first_session_date': None
        }
        
        # Progress history
        self._progress_history: List[Dict[str, Any]] = []
        
        # Statistics
        self._stats: Dict[str, Any] = {
            'total_messages': 0,
            'intents_used': {},
            'topics_discussed': [],
            'bmi_calculations': 0,
            'diet_plans_requested': 0,
            'workout_plans_requested': 0
        }
        
        # Achievements
        self._achievements: List[Dict[str, Any]] = []
        
        # Load saved data if exists
        self._load_data()
    
    def update_user_data(self, key: str, value: Any) -> None:
        """
        Update user data in memory.
        
        Args:
            key: Data key (weight, height, age, etc.)
            value: Value to store.
        """
        if key in self._user_data:
            self._user_data[key] = value
    
    def get_user_data(self) -> Dict[str, Any]:
        """
        Get all stored user data.
        
        Returns:
            Dictionary of user data.
        """
        return self._user_data.copy()
    
    def get_user_value(self, key: str) -> Optional[Any]:
        """
        Get a specific user data value.
        
        Args:
            key: Data key.
            
        Returns:
            Stored value or None.
        """
        return self._user_data.get(key)
    
    def set_goal(self, goal: str) -> None:
        """
        Set user's fitness goal.
        
        Args:
            goal: Goal string ('weight_loss', 'weight_gain', 'maintenance').
        """
        self._user_data['goal'] = goal
    
    def get_goal(self) -> Optional[str]:
        """
        Get user's fitness goal.
        
        Returns:
            Goal string or None.
        """
        return self._user_data.get('goal')
    
    def add_to_history(self, user_message: str, bot_response: str, 
                       intent: str = None, entities: Dict = None) -> None:
        """
        Add a conversation turn to history.
        
        Args:
            user_message: User's input.
            bot_response: Bot's response.
            intent: Detected intent.
            entities: Extracted entities.
        """
        turn = {
            'timestamp': datetime.now().isoformat(),
            'user': user_message,
            'bot': bot_response,
            'intent': intent,
            'entities': entities
        }
        self._conversation_history.append(turn)
        
        # Update context
        self._context['last_intent'] = intent
        self._context['last_entities'] = entities
    
    def get_conversation_history(self, limit: int = None) -> List[Dict[str, Any]]:
        """
        Get conversation history.
        
        Args:
            limit: Maximum number of recent turns to return.
            
        Returns:
            List of conversation turns.
        """
        if limit:
            return self._conversation_history[-limit:]
        return self._conversation_history.copy()
    
    def get_last_turn(self) -> Optional[Dict[str, Any]]:
        """
        Get the last conversation turn.
        
        Returns:
            Last turn dictionary or None.
        """
        if self._conversation_history:
            return self._conversation_history[-1]
        return None
    
    def set_awaiting(self, awaiting: str) -> None:
        """
        Set what information we're waiting for from user.
        
        Args:
            awaiting: Description of awaited information.
        """
        self._context['awaiting_response'] = awaiting
    
    def get_awaiting(self) -> Optional[str]:
        """
        Get what we're waiting for from user.
        
        Returns:
            Awaited info description or None.
        """
        return self._context.get('awaiting_response')
    
    def clear_awaiting(self) -> None:
        """Clear awaiting status."""
        self._context['awaiting_response'] = None
    
    def get_context(self) -> Dict[str, Any]:
        """
        Get current conversation context.
        
        Returns:
            Context dictionary.
        """
        return self._context.copy()
    
    def get_summary(self) -> str:
        """
        Get a summary of what we know about the user.
        
        Returns:
            Summary string.
        """
        summary_parts = []
        
        if self._user_data['weight']:
            w = self._user_data['weight']
            if isinstance(w, dict):
                summary_parts.append(f"Weight: {w['value']} {w['unit']}")
            else:
                summary_parts.append(f"Weight: {w} kg")
        
        if self._user_data['height']:
            h = self._user_data['height']
            if isinstance(h, dict):
                summary_parts.append(f"Height: {h['value']} {h['unit']}")
            else:
                summary_parts.append(f"Height: {h} cm")
        
        if self._user_data['age']:
            summary_parts.append(f"Age: {self._user_data['age']} years")
        
        if self._user_data['goal']:
            goal_names = {
                'weight_loss': 'Lose Weight',
                'weight_gain': 'Gain Weight',
                'maintenance': 'Maintain Weight'
            }
            summary_parts.append(f"Goal: {goal_names.get(self._user_data['goal'], self._user_data['goal'])}")
        
        if self._user_data['activity_level']:
            summary_parts.append(f"Activity: {self._user_data['activity_level'].replace('_', ' ').title()}")
        
        if summary_parts:
            return "What I know about you: " + ", ".join(summary_parts)
        else:
            return "I don't have any information about you yet."
    
    def has_basic_info(self) -> bool:
        """
        Check if we have basic user info (weight, height, age).
        
        Returns:
            True if we have all basic info.
        """
        return all([
            self._user_data['weight'],
            self._user_data['height'],
            self._user_data['age']
        ])
    
    def reset(self) -> None:
        """Reset conversation memory to initial state."""
        self._user_data = {
            'weight': None,
            'height': None,
            'age': None,
            'gender': None,
            'activity_level': None,
            'goal': None,
            'name': None,
            'target_weight': None
        }
        self._conversation_history = []
        self._context = {
            'last_intent': None,
            'last_entities': None,
            'awaiting_response': None
        }
        self._session_start = datetime.now()
    
    # ==================== STREAK TRACKING ====================
    
    def update_streak(self) -> Dict[str, Any]:
        """
        Update user's streak based on activity.
        Should be called at the start of each session.
        
        Returns:
            Dictionary with streak info and any achievements.
        """
        today = datetime.now().date().isoformat()
        result = {'streak_updated': False, 'new_achievements': []}
        
        # First session ever
        if self._streak_data['first_session_date'] is None:
            self._streak_data['first_session_date'] = today
            self._streak_data['current_streak'] = 1
            self._streak_data['longest_streak'] = 1
            self._streak_data['last_active_date'] = today
            self._streak_data['total_sessions'] = 1
            result['streak_updated'] = True
            result['is_first_session'] = True
            self._check_achievements(result)
            return result
        
        last_active = self._streak_data['last_active_date']
        
        # Already logged in today
        if last_active == today:
            return result
        
        # Calculate days since last activity
        last_date = datetime.fromisoformat(last_active).date()
        today_date = datetime.fromisoformat(today).date()
        days_diff = (today_date - last_date).days
        
        self._streak_data['total_sessions'] += 1
        
        if days_diff == 1:
            # Consecutive day - streak continues
            self._streak_data['current_streak'] += 1
            result['streak_updated'] = True
            result['streak_continued'] = True
        elif days_diff > 1:
            # Streak broken
            self._streak_data['current_streak'] = 1
            result['streak_updated'] = True
            result['streak_reset'] = True
        
        # Update longest streak
        if self._streak_data['current_streak'] > self._streak_data['longest_streak']:
            self._streak_data['longest_streak'] = self._streak_data['current_streak']
            result['new_record'] = True
        
        self._streak_data['last_active_date'] = today
        self._check_achievements(result)
        
        return result
    
    def get_streak_info(self) -> Dict[str, Any]:
        """Get current streak information."""
        return {
            'current_streak': self._streak_data['current_streak'],
            'longest_streak': self._streak_data['longest_streak'],
            'total_sessions': self._streak_data['total_sessions'],
            'first_session': self._streak_data['first_session_date']
        }
    
    def get_streak_message(self) -> str:
        """Get a formatted streak message."""
        streak = self._streak_data['current_streak']
        longest = self._streak_data['longest_streak']
        total = self._streak_data['total_sessions']
        
        if streak == 0:
            return "Start your streak today!"
        elif streak == 1:
            return "Day 1 of your streak! Keep it going!"
        elif streak < 7:
            return f"🔥 {streak} day streak! {7 - streak} more days to your first week!"
        elif streak == 7:
            return f"🎉 One week streak! You're building great habits!"
        elif streak < 30:
            return f"🔥 {streak} day streak! You're on fire!"
        elif streak == 30:
            return f"🏆 30 day streak! One month of dedication!"
        else:
            return f"🌟 {streak} day streak! You're unstoppable! (Best: {longest})"
    
    # ==================== PROGRESS TRACKING ====================
    
    def add_progress_entry(self, weight: float = None, notes: str = None,
                          workout_done: bool = False, diet_followed: bool = False) -> None:
        """
        Add a progress entry.
        
        Args:
            weight: Current weight measurement.
            notes: Any notes for the day.
            workout_done: Whether workout was completed.
            diet_followed: Whether diet plan was followed.
        """
        entry = {
            'date': datetime.now().isoformat(),
            'weight': weight,
            'notes': notes,
            'workout_done': workout_done,
            'diet_followed': diet_followed
        }
        self._progress_history.append(entry)
    
    def get_progress_history(self, days: int = None) -> List[Dict[str, Any]]:
        """
        Get progress history.
        
        Args:
            days: Number of recent days to return. None for all.
            
        Returns:
            List of progress entries.
        """
        if days is None:
            return self._progress_history.copy()
        
        cutoff = datetime.now() - timedelta(days=days)
        return [
            entry for entry in self._progress_history
            if datetime.fromisoformat(entry['date']) > cutoff
        ]
    
    def get_weight_trend(self) -> Dict[str, Any]:
        """
        Analyze weight trend from progress history.
        
        Returns:
            Dictionary with trend analysis.
        """
        weights = [
            (entry['date'], entry['weight'])
            for entry in self._progress_history
            if entry.get('weight') is not None
        ]
        
        if len(weights) < 2:
            return {'trend': 'insufficient_data', 'entries': len(weights)}
        
        first_weight = weights[0][1]
        last_weight = weights[-1][1]
        change = last_weight - first_weight
        
        return {
            'trend': 'losing' if change < 0 else 'gaining' if change > 0 else 'stable',
            'start_weight': first_weight,
            'current_weight': last_weight,
            'change': round(change, 1),
            'entries': len(weights)
        }
    
    # ==================== STATISTICS ====================
    
    def update_stats(self, intent: str = None) -> None:
        """
        Update conversation statistics.
        
        Args:
            intent: The intent detected in the message.
        """
        self._stats['total_messages'] += 1
        
        if intent:
            if intent not in self._stats['intents_used']:
                self._stats['intents_used'][intent] = 0
            self._stats['intents_used'][intent] += 1
            
            # Track specific actions
            if intent == 'bmi_calculate':
                self._stats['bmi_calculations'] += 1
            elif intent == 'diet_plan':
                self._stats['diet_plans_requested'] += 1
            elif intent == 'workout_plan':
                self._stats['workout_plans_requested'] += 1
    
    def get_stats(self) -> Dict[str, Any]:
        """Get conversation statistics."""
        return {
            'total_messages': self._stats['total_messages'],
            'favorite_topic': self._get_favorite_topic(),
            'bmi_calculations': self._stats['bmi_calculations'],
            'diet_plans': self._stats['diet_plans_requested'],
            'workout_plans': self._stats['workout_plans_requested'],
            'session_duration': self._get_session_duration()
        }
    
    def _get_favorite_topic(self) -> Optional[str]:
        """Get most discussed topic."""
        if not self._stats['intents_used']:
            return None
        
        # Exclude generic intents
        excluded = {'greeting', 'goodbye', 'thanks', 'help', 'unknown'}
        filtered = {k: v for k, v in self._stats['intents_used'].items() 
                   if k not in excluded}
        
        if not filtered:
            return None
        
        return max(filtered, key=filtered.get)
    
    def _get_session_duration(self) -> str:
        """Get formatted session duration."""
        duration = datetime.now() - self._session_start
        minutes = int(duration.total_seconds() / 60)
        
        if minutes < 1:
            return "Just started"
        elif minutes == 1:
            return "1 minute"
        elif minutes < 60:
            return f"{minutes} minutes"
        else:
            hours = minutes // 60
            mins = minutes % 60
            return f"{hours}h {mins}m"
    
    def get_stats_summary(self) -> str:
        """Get formatted statistics summary."""
        stats = self.get_stats()
        lines = [
            "📊 Session Statistics:",
            f"  • Messages exchanged: {stats['total_messages']}",
            f"  • Session duration: {stats['session_duration']}"
        ]
        
        if stats['favorite_topic']:
            lines.append(f"  • Most discussed: {stats['favorite_topic'].replace('_', ' ').title()}")
        
        if stats['bmi_calculations'] > 0:
            lines.append(f"  • BMI calculations: {stats['bmi_calculations']}")
        
        streak = self.get_streak_info()
        if streak['current_streak'] > 0:
            lines.append(f"  • Current streak: {streak['current_streak']} days")
        
        return "\n".join(lines)
    
    # ==================== ACHIEVEMENTS ====================
    
    def _check_achievements(self, result: Dict) -> None:
        """Check and award achievements."""
        new_achievements = []
        
        streak = self._streak_data['current_streak']
        total = self._streak_data['total_sessions']
        
        # Streak achievements
        streak_milestones = {
            3: ('streak_3', "🔥 3-Day Streak", "Kept your streak for 3 days!"),
            7: ('streak_7', "🌟 Week Warrior", "One full week streak!"),
            14: ('streak_14', "💪 Two Week Champion", "14 days of dedication!"),
            30: ('streak_30', "🏆 Monthly Master", "30 day streak achieved!"),
            100: ('streak_100', "👑 Centurion", "100 day streak - Legendary!")
        }
        
        for milestone, (id_, title, desc) in streak_milestones.items():
            if streak >= milestone and not self._has_achievement(id_):
                new_achievements.append({
                    'id': id_,
                    'title': title,
                    'description': desc,
                    'earned_date': datetime.now().isoformat()
                })
        
        # Session count achievements
        session_milestones = {
            10: ('sessions_10', "🎯 Getting Started", "10 sessions completed!"),
            50: ('sessions_50', "⭐ Regular User", "50 sessions completed!"),
            100: ('sessions_100', "💎 Fitness Enthusiast", "100 sessions!")
        }
        
        for milestone, (id_, title, desc) in session_milestones.items():
            if total >= milestone and not self._has_achievement(id_):
                new_achievements.append({
                    'id': id_,
                    'title': title,
                    'description': desc,
                    'earned_date': datetime.now().isoformat()
                })
        
        # Add new achievements
        self._achievements.extend(new_achievements)
        result['new_achievements'] = new_achievements
    
    def _has_achievement(self, achievement_id: str) -> bool:
        """Check if user has a specific achievement."""
        return any(a['id'] == achievement_id for a in self._achievements)
    
    def get_achievements(self) -> List[Dict[str, Any]]:
        """Get all earned achievements."""
        return self._achievements.copy()
    
    def get_achievements_display(self) -> str:
        """Get formatted achievements display."""
        if not self._achievements:
            return "No achievements yet. Keep chatting to earn some!"
        
        lines = ["🏅 Your Achievements:"]
        for ach in self._achievements:
            lines.append(f"  {ach['title']} - {ach['description']}")
        
        return "\n".join(lines)
    
    # ==================== PERSISTENCE ====================
    
    def _get_save_path(self) -> str:
        """Get the path for saving user data."""
        return os.path.join(self._data_dir, 'data', 'user_memory.json')
    
    def save_data(self) -> bool:
        """
        Save memory data to file for persistence.
        
        Returns:
            True if save successful.
        """
        try:
            save_data = {
                'user_data': self._user_data,
                'streak_data': self._streak_data,
                'progress_history': self._progress_history,
                'stats': self._stats,
                'achievements': self._achievements
            }
            
            save_path = self._get_save_path()
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=2, default=str)
            
            return True
        except Exception as e:
            print(f"Error saving data: {e}")
            return False
    
    def _load_data(self) -> bool:
        """
        Load memory data from file.
        
        Returns:
            True if load successful.
        """
        try:
            save_path = self._get_save_path()
            
            if not os.path.exists(save_path):
                return False
            
            with open(save_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Restore data with defaults for missing fields
            if 'user_data' in data:
                self._user_data.update(data['user_data'])
            if 'streak_data' in data:
                self._streak_data.update(data['streak_data'])
            if 'progress_history' in data:
                self._progress_history = data['progress_history']
            if 'stats' in data:
                self._stats.update(data['stats'])
            if 'achievements' in data:
                self._achievements = data['achievements']
            
            return True
        except Exception as e:
            print(f"Error loading data: {e}")
            return False
    
    def clear_saved_data(self) -> bool:
        """
        Clear saved data file.
        
        Returns:
            True if clear successful.
        """
        try:
            save_path = self._get_save_path()
            if os.path.exists(save_path):
                os.remove(save_path)
            return True
        except Exception as e:
            print(f"Error clearing data: {e}")
            return False

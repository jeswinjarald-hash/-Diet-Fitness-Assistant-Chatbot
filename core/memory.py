"""
Conversation Memory Module
Stores user goals, preferences, and personal data for personalized responses.
"""

from typing import Dict, Any, Optional, List
from datetime import datetime


class ConversationMemory:
    """
    Manages conversation memory to remember user information,
    goals, and conversation history for personalized responses.
    """
    
    def __init__(self):
        """Initialize conversation memory."""
        self._user_data: Dict[str, Any] = {
            'weight': None,       # {'value': float, 'unit': str}
            'height': None,       # {'value': float, 'unit': str}
            'age': None,          # int
            'gender': None,       # str
            'activity_level': None,  # str
            'goal': None          # str: 'weight_loss', 'weight_gain', 'maintenance'
        }
        self._conversation_history: List[Dict[str, Any]] = []
        self._context: Dict[str, Any] = {
            'last_intent': None,
            'last_entities': None,
            'awaiting_response': None  # What info we're waiting for
        }
        self._session_start = datetime.now()
    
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
            'goal': None
        }
        self._conversation_history = []
        self._context = {
            'last_intent': None,
            'last_entities': None,
            'awaiting_response': None
        }
        self._session_start = datetime.now()

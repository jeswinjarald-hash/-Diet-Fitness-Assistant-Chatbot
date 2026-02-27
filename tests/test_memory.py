"""
Tests for Conversation Memory Module
"""

import unittest
import os
import sys
import tempfile
import shutil

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.memory import ConversationMemory


class TestConversationMemory(unittest.TestCase):
    """Test cases for ConversationMemory class."""
    
    def setUp(self):
        """Set up memory for each test."""
        self.temp_dir = tempfile.mkdtemp()
        self.memory = ConversationMemory(data_dir=self.temp_dir)
    
    def tearDown(self):
        """Clean up temp directory."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_memory_initialization(self):
        """Test memory initializes correctly."""
        memory = ConversationMemory()
        self.assertIsNotNone(memory)
    
    # ==================== User Data Tests ====================
    
    def test_update_user_data(self):
        """Test updating user data."""
        self.memory.update_user_data('weight', {'value': 70, 'unit': 'kg'})
        
        data = self.memory.get_user_data()
        self.assertEqual(data['weight'], {'value': 70, 'unit': 'kg'})
    
    def test_get_user_value(self):
        """Test getting specific user value."""
        self.memory.update_user_data('age', 25)
        
        age = self.memory.get_user_value('age')
        self.assertEqual(age, 25)
    
    def test_get_nonexistent_value(self):
        """Test getting nonexistent value."""
        value = self.memory.get_user_value('nonexistent')
        self.assertIsNone(value)
    
    def test_set_and_get_goal(self):
        """Test setting and getting fitness goal."""
        self.memory.set_goal('weight_loss')
        
        goal = self.memory.get_goal()
        self.assertEqual(goal, 'weight_loss')
    
    def test_invalid_user_data_key(self):
        """Test updating with invalid key."""
        self.memory.update_user_data('invalid_key', 'value')
        
        # Should not raise, but key should not be stored
        value = self.memory.get_user_value('invalid_key')
        self.assertIsNone(value)
    
    # ==================== Conversation History Tests ====================
    
    def test_add_to_history(self):
        """Test adding conversation turn to history."""
        self.memory.add_to_history(
            user_message="hello",
            bot_response="Hi there!",
            intent="greeting"
        )
        
        history = self.memory.get_conversation_history()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]['user'], "hello")
        self.assertEqual(history[0]['bot'], "Hi there!")
        self.assertEqual(history[0]['intent'], "greeting")
    
    def test_get_conversation_history_with_limit(self):
        """Test getting limited conversation history."""
        for i in range(10):
            self.memory.add_to_history(f"message {i}", f"response {i}")
        
        history = self.memory.get_conversation_history(limit=3)
        self.assertEqual(len(history), 3)
        # Should get the last 3 messages
        self.assertEqual(history[0]['user'], "message 7")
    
    def test_get_last_turn(self):
        """Test getting last conversation turn."""
        self.memory.add_to_history("first", "first response")
        self.memory.add_to_history("second", "second response")
        
        last = self.memory.get_last_turn()
        self.assertEqual(last['user'], "second")
    
    def test_get_last_turn_empty(self):
        """Test getting last turn when history is empty."""
        last = self.memory.get_last_turn()
        self.assertIsNone(last)
    
    # ==================== Context Tests ====================
    
    def test_set_and_get_awaiting(self):
        """Test setting and getting awaiting status."""
        self.memory.set_awaiting('weight')
        
        awaiting = self.memory.get_awaiting()
        self.assertEqual(awaiting, 'weight')
    
    def test_clear_awaiting(self):
        """Test clearing awaiting status."""
        self.memory.set_awaiting('weight')
        self.memory.clear_awaiting()
        
        awaiting = self.memory.get_awaiting()
        self.assertIsNone(awaiting)
    
    def test_get_context(self):
        """Test getting conversation context."""
        context = self.memory.get_context()
        
        self.assertIn('last_intent', context)
        self.assertIn('last_entities', context)
        self.assertIn('awaiting_response', context)
    
    def test_context_updates_on_history(self):
        """Test context updates when adding to history."""
        self.memory.add_to_history(
            "hello", "Hi!",
            intent="greeting",
            entities={'name': 'John'}
        )
        
        context = self.memory.get_context()
        self.assertEqual(context['last_intent'], "greeting")
        self.assertEqual(context['last_entities'], {'name': 'John'})
    
    # ==================== Summary Tests ====================
    
    def test_get_summary_with_data(self):
        """Test getting summary with user data."""
        self.memory.update_user_data('weight', {'value': 70, 'unit': 'kg'})
        self.memory.update_user_data('height', {'value': 175, 'unit': 'cm'})
        self.memory.update_user_data('age', 25)
        self.memory.set_goal('weight_loss')
        
        summary = self.memory.get_summary()
        
        self.assertIn('70', summary)
        self.assertIn('175', summary)
        self.assertIn('25', summary)
        self.assertIn('Lose Weight', summary)
    
    def test_get_summary_no_data(self):
        """Test getting summary with no data."""
        summary = self.memory.get_summary()
        
        self.assertIn("don't have any information", summary)
    
    def test_has_basic_info_true(self):
        """Test has_basic_info returns True when complete."""
        self.memory.update_user_data('weight', 70)
        self.memory.update_user_data('height', 175)
        self.memory.update_user_data('age', 25)
        
        self.assertTrue(self.memory.has_basic_info())
    
    def test_has_basic_info_false(self):
        """Test has_basic_info returns False when incomplete."""
        self.memory.update_user_data('weight', 70)
        
        self.assertFalse(self.memory.has_basic_info())
    
    # ==================== Reset Tests ====================
    
    def test_reset(self):
        """Test resetting memory."""
        self.memory.update_user_data('weight', 70)
        self.memory.add_to_history("test", "response")
        self.memory.set_awaiting('height')
        
        self.memory.reset()
        
        self.assertIsNone(self.memory.get_user_value('weight'))
        self.assertEqual(len(self.memory.get_conversation_history()), 0)
        self.assertIsNone(self.memory.get_awaiting())


class TestStreakTracking(unittest.TestCase):
    """Test cases for streak tracking functionality."""
    
    def setUp(self):
        """Set up memory for each test."""
        self.temp_dir = tempfile.mkdtemp()
        self.memory = ConversationMemory(data_dir=self.temp_dir)
    
    def tearDown(self):
        """Clean up temp directory."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_first_session_streak(self):
        """Test streak initialization on first session."""
        result = self.memory.update_streak()
        
        self.assertTrue(result['streak_updated'])
        self.assertTrue(result.get('is_first_session'))
        
        streak = self.memory.get_streak_info()
        self.assertEqual(streak['current_streak'], 1)
        self.assertEqual(streak['total_sessions'], 1)
    
    def test_get_streak_info(self):
        """Test getting streak information."""
        self.memory.update_streak()
        
        streak = self.memory.get_streak_info()
        
        self.assertIn('current_streak', streak)
        self.assertIn('longest_streak', streak)
        self.assertIn('total_sessions', streak)
    
    def test_get_streak_message(self):
        """Test streak message generation."""
        self.memory.update_streak()
        
        message = self.memory.get_streak_message()
        
        self.assertTrue(len(message) > 0)
        self.assertIn('Day 1', message)
    
    def test_same_day_no_update(self):
        """Test that same day login doesn't increase streak."""
        self.memory.update_streak()
        result = self.memory.update_streak()
        
        self.assertFalse(result.get('streak_updated', False))
        
        streak = self.memory.get_streak_info()
        self.assertEqual(streak['total_sessions'], 1)


class TestProgressTracking(unittest.TestCase):
    """Test cases for progress tracking functionality."""
    
    def setUp(self):
        """Set up memory for each test."""
        self.temp_dir = tempfile.mkdtemp()
        self.memory = ConversationMemory(data_dir=self.temp_dir)
    
    def tearDown(self):
        """Clean up temp directory."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_add_progress_entry(self):
        """Test adding progress entry."""
        self.memory.add_progress_entry(
            weight=75.0,
            notes="Feeling good",
            workout_done=True,
            diet_followed=True
        )
        
        history = self.memory.get_progress_history()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]['weight'], 75.0)
        self.assertTrue(history[0]['workout_done'])
    
    def test_get_progress_history_limited(self):
        """Test getting limited progress history."""
        for i in range(10):
            self.memory.add_progress_entry(weight=70 + i)
        
        recent = self.memory.get_progress_history(days=5)
        # All entries are from today, so all should be included
        self.assertEqual(len(recent), 10)
    
    def test_weight_trend_insufficient_data(self):
        """Test weight trend with insufficient data."""
        trend = self.memory.get_weight_trend()
        
        self.assertEqual(trend['trend'], 'insufficient_data')
    
    def test_weight_trend_losing(self):
        """Test weight trend showing loss."""
        self.memory.add_progress_entry(weight=80.0)
        self.memory.add_progress_entry(weight=78.0)
        self.memory.add_progress_entry(weight=75.0)
        
        trend = self.memory.get_weight_trend()
        
        self.assertEqual(trend['trend'], 'losing')
        self.assertEqual(trend['change'], -5.0)
    
    def test_weight_trend_gaining(self):
        """Test weight trend showing gain."""
        self.memory.add_progress_entry(weight=70.0)
        self.memory.add_progress_entry(weight=72.0)
        self.memory.add_progress_entry(weight=75.0)
        
        trend = self.memory.get_weight_trend()
        
        self.assertEqual(trend['trend'], 'gaining')
        self.assertEqual(trend['change'], 5.0)


class TestStatistics(unittest.TestCase):
    """Test cases for statistics functionality."""
    
    def setUp(self):
        """Set up memory for each test."""
        self.temp_dir = tempfile.mkdtemp()
        self.memory = ConversationMemory(data_dir=self.temp_dir)
    
    def tearDown(self):
        """Clean up temp directory."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_update_stats(self):
        """Test updating statistics."""
        self.memory.update_stats(intent='bmi_calculate')
        self.memory.update_stats(intent='diet_plan')
        self.memory.update_stats(intent='bmi_calculate')
        
        stats = self.memory.get_stats()
        
        self.assertEqual(stats['total_messages'], 3)
        self.assertEqual(stats['bmi_calculations'], 2)
        self.assertEqual(stats['diet_plans'], 1)
    
    def test_favorite_topic(self):
        """Test favorite topic calculation."""
        for _ in range(5):
            self.memory.update_stats(intent='diet_plan')
        for _ in range(3):
            self.memory.update_stats(intent='workout_plan')
        
        stats = self.memory.get_stats()
        
        self.assertEqual(stats['favorite_topic'], 'diet_plan')
    
    def test_stats_summary(self):
        """Test stats summary generation."""
        self.memory.update_stats(intent='greeting')
        self.memory.update_stats(intent='diet_plan')
        
        summary = self.memory.get_stats_summary()
        
        self.assertIn('Statistics', summary)
        self.assertIn('2', summary)  # Total messages


class TestAchievements(unittest.TestCase):
    """Test cases for achievements functionality."""
    
    def setUp(self):
        """Set up memory for each test."""
        self.temp_dir = tempfile.mkdtemp()
        self.memory = ConversationMemory(data_dir=self.temp_dir)
    
    def tearDown(self):
        """Clean up temp directory."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_no_achievements_initially(self):
        """Test no achievements at start."""
        achievements = self.memory.get_achievements()
        
        self.assertEqual(len(achievements), 0)
    
    def test_achievements_display_empty(self):
        """Test achievements display when empty."""
        display = self.memory.get_achievements_display()
        
        self.assertIn('No achievements', display)


class TestPersistence(unittest.TestCase):
    """Test cases for data persistence functionality."""
    
    def setUp(self):
        """Set up memory for each test."""
        self.temp_dir = tempfile.mkdtemp()
        # Create data directory
        os.makedirs(os.path.join(self.temp_dir, 'data'), exist_ok=True)
        self.memory = ConversationMemory(data_dir=self.temp_dir)
    
    def tearDown(self):
        """Clean up temp directory."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_save_and_load(self):
        """Test saving and loading data."""
        # Set up data
        self.memory.update_user_data('weight', {'value': 70, 'unit': 'kg'})
        self.memory.update_user_data('age', 25)
        self.memory.set_goal('weight_loss')
        self.memory.update_stats(intent='bmi_calculate')
        
        # Save
        result = self.memory.save_data()
        self.assertTrue(result)
        
        # Create new memory and load
        memory2 = ConversationMemory(data_dir=self.temp_dir)
        
        # Verify data loaded
        self.assertEqual(memory2.get_user_value('age'), 25)
        self.assertEqual(memory2.get_goal(), 'weight_loss')
    
    def test_clear_saved_data(self):
        """Test clearing saved data."""
        self.memory.update_user_data('weight', 70)
        self.memory.save_data()
        
        result = self.memory.clear_saved_data()
        self.assertTrue(result)
        
        # Verify file is gone
        save_path = self.memory._get_save_path()
        self.assertFalse(os.path.exists(save_path))


if __name__ == '__main__':
    unittest.main()

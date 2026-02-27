"""
Intent Classifier Module
Uses sklearn CountVectorizer + MultinomialNB for intent classification.
"""

import json
import pickle
import os
from typing import Tuple, Optional
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import numpy as np


class IntentClassifier:
    """
    Intent classifier using Bag of Words (CountVectorizer) and Multinomial Naive Bayes.
    """
    
    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize the intent classifier.
        
        Args:
            model_path: Path to a pre-trained model file. If None, model must be trained.
        """
        self.pipeline = None
        self.intents_data = None
        self.model_path = model_path
        
        if model_path and os.path.exists(model_path):
            self.load_model(model_path)
    
    def load_intents(self, intents_path: str) -> dict:
        """
        Load intents from JSON file.
        
        Args:
            intents_path: Path to the intents.json file.
            
        Returns:
            Dictionary containing intents data.
        """
        with open(intents_path, 'r', encoding='utf-8') as f:
            self.intents_data = json.load(f)
        return self.intents_data
    
    def prepare_training_data(self, intents_data: dict) -> Tuple[list, list]:
        """
        Prepare training data from intents.
        
        Args:
            intents_data: Dictionary containing intents.
            
        Returns:
            Tuple of (patterns, labels)
        """
        patterns = []
        labels = []
        
        for intent in intents_data['intents']:
            tag = intent['tag']
            for pattern in intent['patterns']:
                patterns.append(pattern.lower())
                labels.append(tag)
        
        return patterns, labels
    
    def train(self, intents_path: str) -> float:
        """
        Train the intent classifier.
        
        Args:
            intents_path: Path to intents.json file.
            
        Returns:
            Training accuracy score.
        """
        # Load intents
        intents_data = self.load_intents(intents_path)
        
        # Prepare data
        patterns, labels = self.prepare_training_data(intents_data)
        
        if len(patterns) == 0:
            raise ValueError("No training patterns found in intents file.")
        
        # Create pipeline with CountVectorizer and MultinomialNB
        self.pipeline = Pipeline([
            ('vectorizer', CountVectorizer(
                lowercase=True,
                ngram_range=(1, 2),  # Unigrams and bigrams
                max_features=1000
            )),
            ('classifier', MultinomialNB(alpha=0.1))
        ])
        
        # Train the model
        self.pipeline.fit(patterns, labels)
        
        # Calculate training accuracy
        accuracy = self.pipeline.score(patterns, labels)
        
        return accuracy
    
    def predict(self, text: str) -> Tuple[str, float]:
        """
        Predict the intent of input text.
        
        Args:
            text: Input text to classify.
            
        Returns:
            Tuple of (predicted_intent, confidence_score)
        """
        if self.pipeline is None:
            raise ValueError("Model not trained. Please train or load a model first.")
        
        # Preprocess text
        text = text.lower().strip()
        
        # Get prediction probabilities
        proba = self.pipeline.predict_proba([text])[0]
        max_idx = np.argmax(proba)
        confidence = proba[max_idx]
        
        # Get predicted class
        predicted_intent = self.pipeline.classes_[max_idx]
        
        # If confidence is too low, return unknown
        if confidence < 0.3:
            return 'unknown', confidence
        
        return predicted_intent, confidence
    
    def get_response(self, intent: str) -> str:
        """
        Get a random response for an intent.
        
        Args:
            intent: The predicted intent tag.
            
        Returns:
            A response string.
        """
        import random
        
        if self.intents_data is None:
            return "I'm not sure how to respond to that."
        
        for intent_data in self.intents_data['intents']:
            if intent_data['tag'] == intent:
                return random.choice(intent_data['responses'])
        
        # Fallback for unknown intent
        for intent_data in self.intents_data['intents']:
            if intent_data['tag'] == 'unknown':
                return random.choice(intent_data['responses'])
        
        return "I didn't understand that. Can you please rephrase?"
    
    def save_model(self, model_path: str) -> None:
        """
        Save the trained model to disk.
        
        Args:
            model_path: Path to save the model.
        """
        if self.pipeline is None:
            raise ValueError("No model to save. Train the model first.")
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        
        # Save model and intents data
        model_data = {
            'pipeline': self.pipeline,
            'intents_data': self.intents_data
        }
        
        with open(model_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"Model saved to {model_path}")
    
    def load_model(self, model_path: str) -> None:
        """
        Load a trained model from disk.
        
        Args:
            model_path: Path to the saved model.
        """
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")
        
        with open(model_path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.pipeline = model_data['pipeline']
        self.intents_data = model_data['intents_data']
        
        print(f"Model loaded from {model_path}")

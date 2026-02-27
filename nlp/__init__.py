"""
NLP Module for Diet and Fitness Chatbot
Contains intent classification and entity extraction components.
"""

from .classifier import IntentClassifier
from .entities import EntityExtractor

__all__ = ['IntentClassifier', 'EntityExtractor']

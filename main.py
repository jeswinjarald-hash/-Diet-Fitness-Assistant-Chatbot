"""
Main Entry Point for Diet & Fitness Chatbot
Run this file to start the chatbot.
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Diet & Fitness Assistant Chatbot',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py              Run the chatbot
  python main.py --train      Train the model first, then run
  python main.py --train-only Train the model without running chatbot
        """
    )
    
    parser.add_argument(
        '--train', 
        action='store_true',
        help='Train the intent classifier before starting the chatbot'
    )
    
    parser.add_argument(
        '--train-only', 
        action='store_true',
        help='Only train the model, do not start chatbot'
    )
    
    args = parser.parse_args()
    
    # Check if we need to train
    if args.train or args.train_only:
        print("\n" + "=" * 60)
        print("            TRAINING INTENT CLASSIFIER")
        print("=" * 60 + "\n")
        
        from train.train_classifier import train_model
        accuracy = train_model()
        
        if args.train_only:
            print("\nTraining complete. Exiting.")
            return
        
        print("\n")
    
    # Run chatbot
    from chatbot import run_cli_chatbot
    run_cli_chatbot()


if __name__ == '__main__':
    main()

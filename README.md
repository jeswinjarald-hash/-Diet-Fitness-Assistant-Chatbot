# Diet & Fitness Assistant Chatbot 🏋️🥗

A complete conversational AI chatbot for diet and fitness assistance built in Python.

## Features

- **Intent Classification**: Uses sklearn's CountVectorizer + MultinomialNB for accurate intent detection
- **Entity Extraction**: Regex-based extraction for weight, height, age, and fitness goals
- **Rule-Based Reasoning**: Generates personalized diet plans, workout routines, and BMI calculations
- **Conversation Memory**: Remembers user information and goals for personalized responses
- **Streak Tracking**: Tracks daily usage streaks to encourage consistency
- **Achievements System**: Unlockable achievements for fitness milestones
- **Session Statistics**: Tracks conversation metrics and topic usage
- **Health Tips & Motivation**: Daily tips and motivational quotes
- **Data Persistence**: Saves user progress between sessions
- **Modular Architecture**: Clean separation of concerns with dedicated modules

## Project Structure

```
chat bot/
├── data/
│   ├── intents.json          # Intent training dataset
│   ├── health_tips.json      # Health tips database
│   ├── motivation.json       # Motivational quotes
│   └── user_memory.json      # Saved user data (generated)
├── nlp/
│   ├── __init__.py
│   ├── classifier.py         # Intent classifier (CountVectorizer + MultinomialNB)
│   └── entities.py           # Regex-based entity extractor
├── core/
│   ├── __init__.py
│   ├── rules.py              # Rule-based reasoning engine
│   ├── memory.py             # Conversation memory management
│   └── utils.py              # Health tips, fitness calculator, food database
├── models/
│   └── intent_classifier.pkl # Trained model (generated after training)
├── train/
│   ├── __init__.py
│   └── train_classifier.py   # Training script
├── tests/
│   ├── __init__.py
│   ├── run_tests.py          # Test runner
│   ├── test_classifier.py    # Classifier tests
│   ├── test_entities.py      # Entity extraction tests
│   ├── test_integration.py   # Integration tests
│   ├── test_memory.py        # Memory system tests
│   ├── test_rules.py         # Rules engine tests
│   └── test_utils.py         # Utilities tests
├── chatbot.py                # Main chatbot controller
├── main.py                   # Entry point
├── requirements.txt          # Dependencies
└── README.md                 # This file
```

## Installation

### 1. Create a virtual environment (recommended)

```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On Linux/Mac:
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Train the Intent Classifier

Before running the chatbot for the first time, train the intent classifier:

```bash
# Option 1: Train only
python main.py --train-only

# Option 2: Train and then start chatbot
python main.py --train

# Option 3: Run training script directly
python train/train_classifier.py
```

### Run the Chatbot

```bash
python main.py
```

Or directly:

```bash
python chatbot.py
```

## Chatbot Commands

Once the chatbot is running:

| Command | Description |
|---------|-------------|
| `info` | See what the bot knows about you |
| `stats` | View session statistics |
| `streak` | View your streak information |
| `achievements` | View unlocked achievements |
| `tip` | Get a random health tip |
| `quote` | Get a motivational quote |
| `save` | Save your progress |
| `reset` | Clear conversation memory |
| `help` | Show help menu |
| `debug <message>` | See intent classification and entity extraction |
| `exit` / `quit` / `bye` | End the conversation |

## Example Conversations

```
You: Hello
Bot: Hello! I'm your diet and fitness assistant. How can I help you today?

You: My weight is 75 kg and height is 175 cm
Bot: Got it! I've recorded your weight (75.0 kg), height (175.0 cm). 
     This will help me give you personalized recommendations.

You: Calculate my BMI
Bot: 📊 Your BMI Results:
     - BMI: 24.49
     - Category: Normal weight
     - Recommendation: Great! Maintain your current lifestyle with 
       balanced nutrition and regular exercise.

You: I want to lose weight
Bot: 🥗 WEIGHT LOSS DIET PLAN
     [Personalized diet plan based on your stats...]

You: Give me a workout plan
Bot: 🏃 FAT LOSS WORKOUT PLAN
     [Personalized workout routine...]

You: How many calories should I eat?
Bot: 📊 Your Calorie Needs:
     - BMR: 1735 calories/day
     - TDEE: 2689 calories/day
     For weight loss, aim for 2189 calories/day (500 calorie deficit).

You: bye
Bot: Goodbye! Stay healthy and keep working towards your goals!
```

## Supported Intents

| Intent | Description | Example Phrases |
|--------|-------------|-----------------|
| `greeting` | Greet the user | "hello", "hi", "hey" |
| `goodbye` | End conversation | "bye", "exit", "quit" |
| `thanks` | Express gratitude | "thanks", "thank you" |
| `bmi_calculate` | Calculate BMI | "calculate my bmi", "what is my bmi" |
| `diet_plan` | Get diet recommendations | "give me a diet plan", "what should i eat" |
| `workout_plan` | Get workout routine | "workout plan", "exercise routine" |
| `weight_loss` | Weight loss goal | "i want to lose weight", "burn fat" |
| `weight_gain` | Weight gain goal | "i want to gain weight", "build muscle" |
| `maintenance` | Maintain weight | "maintain my weight", "stay fit" |
| `calories` | Calorie requirements | "how many calories should i eat" |
| `user_info` | Provide personal stats | "my weight is 70 kg", "i am 25 years old" |
| `water_intake` | Hydration advice | "how much water should i drink" |
| `protein_intake` | Protein requirements | "how much protein do i need" |
| `motivation` | Get motivated | "motivate me", "i need inspiration" |
| `progress` | Track progress | "show my progress", "how am i doing" |
| `sleep` | Sleep advice | "how much sleep do i need" |
| `supplements` | Supplement advice | "what supplements should i take" |
| `stretching` | Flexibility exercises | "stretching routine", "how to stretch" |
| `about_bot` | Bot information | "who are you", "what can you do" |

## Entity Extraction

The bot extracts the following entities from user messages:

| Entity | Formats Supported | Example |
|--------|-------------------|---------|
| Weight | kg, lbs, pounds | "75 kg", "165 lbs" |
| Height | cm, m, feet/inches | "175 cm", "5'10", "1.75 m" |
| Age | years | "25 years old", "age 30" |
| Goal | keywords | "lose weight", "build muscle" |
| Activity | levels | "sedentary", "very active" |

## Customization

### Adding New Intents

Edit `data/intents.json` to add new intents:

```json
{
    "tag": "new_intent",
    "patterns": [
        "pattern 1",
        "pattern 2",
        "pattern 3"
    ],
    "responses": [
        "Response 1",
        "Response 2"
    ]
}
```

Then retrain the model:

```bash
python main.py --train-only
```

### Modifying Diet/Workout Plans

Edit `core/rules.py` to customize:
- Diet plan content and recommendations
- Workout routines for different goals
- BMI categories and advice
- Calorie calculation formulas

### Adjusting the Classifier

Edit `nlp/classifier.py` to modify:
- Vectorizer settings (ngram_range, max_features)
- Classifier hyperparameters (alpha)
- Confidence threshold for unknown intents

## Technical Details

### Intent Classification
- **Vectorizer**: CountVectorizer with unigrams and bigrams (1,2)
- **Classifier**: Multinomial Naive Bayes (alpha=0.1)
- **Confidence Threshold**: 0.3 (below this returns 'unknown')

### Calorie Calculations
- **BMR**: Mifflin-St Jeor equation
  - Men: (10 × weight) + (6.25 × height) - (5 × age) + 5
  - Women: (10 × weight) + (6.25 × height) - (5 × age) - 161
- **TDEE**: BMR × activity multiplier (1.2 to 1.9)
- **Weight Loss**: TDEE - 500 calories
- **Weight Gain**: TDEE + 300 calories

### Activity Multipliers
| Level | Multiplier | Description |
|-------|------------|-------------|
| Sedentary | 1.2 | Little or no exercise |
| Lightly Active | 1.375 | Light exercise 1-3 days/week |
| Moderately Active | 1.55 | Moderate exercise 3-5 days/week |
| Very Active | 1.725 | Hard exercise 6-7 days/week |
| Extremely Active | 1.9 | Very hard exercise, physical job |

## Dependencies

- **scikit-learn**: Machine learning library for intent classification
- **numpy**: Numerical computing library

## Running Tests

Run all tests:

```bash
python -m pytest tests/
```

Or use the test runner:

```bash
python tests/run_tests.py
```

## Troubleshooting

### Model not found error
Run the training script first:
```bash
python main.py --train-only
```

### Low confidence predictions
- Add more training patterns to `data/intents.json`
- Retrain the model after adding patterns

### Entity not detected
- Check if the format matches supported patterns
- Use explicit units (e.g., "75 kg" instead of just "75")

## License

MIT License - Feel free to use and modify!

## Contributing

Contributions are welcome! Feel free to:
- Add new intents to `data/intents.json`
- Improve entity extraction patterns
- Add new health tips and motivational quotes
- Enhance diet/workout plans

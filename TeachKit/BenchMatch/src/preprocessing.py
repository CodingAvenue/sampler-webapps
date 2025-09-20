import pandas as pd
from sklearn.preprocessing import MultiLabelBinarizer
from . import config

def load_data(file_path=config.TRAINING_DATA_FILE):
    """Loads the training data from a CSV file."""
    if not file_path.exists():
        # Create a dummy dataframe for now
        dummy_data = {
            'question': [
                'What is the capital of France?',
                'Who wrote Hamlet?',
                'What is the formula for water?',
                'Solve for x in the equation 2x + 5 = 15.',
                'What are the primary colors?',
                'This is a question about history and geography.',
            ],
            'standards': [
                'Geography',
                'Literature',
                'Chemistry',
                'Algebra',
                'Art',
                'History,Geography',
            ]
        }
        df = pd.DataFrame(dummy_data)
        df.to_csv(file_path, index=False)

    df = pd.read_csv(file_path)
    # Ensure standards are treated as strings
    df['standards'] = df['standards'].astype(str)
    return df

def clean_text(text):
    """A simple text cleaning function."""
    text = text.lower()
    # More cleaning steps can be added here (e.g., removing punctuation, stopwords)
    return text

def preprocess_labels(labels):
    """Transforms a comma-separated string of labels into a list of lists."""
    return [item.split(',') for item in labels]

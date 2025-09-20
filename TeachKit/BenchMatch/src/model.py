import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.multioutput import MultiOutputClassifier
from sklearn.preprocessing import MultiLabelBinarizer

from . import config
from . import preprocessing

class Model:
    def __init__(self):
        self.vectorizer = TfidfVectorizer()
        self.model = MultiOutputClassifier(LogisticRegression())
        self.label_encoder = MultiLabelBinarizer()
        self.training_data = pd.DataFrame()

    def train(self, df):
        """Trains the model on the given dataframe."""
        # Combine new data with existing training data
        self.training_data = pd.concat([self.training_data, df]).drop_duplicates().reset_index(drop=True)

        X = self.training_data['question'].apply(preprocessing.clean_text)
        y = preprocessing.preprocess_labels(self.training_data['standards'])

        X_vec = self.vectorizer.fit_transform(X)
        y_bin = self.label_encoder.fit_transform(y)

        self.model.fit(X_vec, y_bin)

    def predict(self, question):
        """Makes a prediction on a single question."""
        question_cleaned = preprocessing.clean_text(question)
        question_vec = self.vectorizer.transform([question_cleaned])
        prediction_bin = self.model.predict(question_vec)
        prediction = self.label_encoder.inverse_transform(prediction_bin)
        return prediction[0]

    def save(self):
        """Saves the model, vectorizer, label encoder and training data."""
        joblib.dump(self.model, config.MODEL_FILE)
        joblib.dump(self.vectorizer, config.VECTORIZER_FILE)
        joblib.dump(self.label_encoder, config.LABEL_ENCODER_FILE)
        self.training_data.to_csv(config.SAVED_TRAINING_DATA_FILE, index=False)

    @classmethod
    def load(cls):
        """Loads a pre-trained model."""
        instance = cls()
        instance.model = joblib.load(config.MODEL_FILE)
        instance.vectorizer = joblib.load(config.VECTORIZER_FILE)
        instance.label_encoder = joblib.load(config.LABEL_ENCODER_FILE)
        if config.SAVED_TRAINING_DATA_FILE.exists():
            instance.training_data = pd.read_csv(config.SAVED_TRAINING_DATA_FILE)
        return instance
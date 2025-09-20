import unittest
import pandas as pd
from src import preprocessing

class TestPreprocessing(unittest.TestCase):

    def test_clean_text(self):
        self.assertEqual(preprocessing.clean_text("Hello World"), "hello world")

    def test_preprocess_labels(self):
        labels = pd.Series(["a,b", "c"])
        processed_labels = preprocessing.preprocess_labels(labels)
        self.assertEqual(processed_labels, [['a', 'b'], ['c']])

if __name__ == '__main__':
    unittest.main()

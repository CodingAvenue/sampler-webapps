import unittest
from src.model import Model
from src import preprocessing

class TestModel(unittest.TestCase):

    def test_train_and_predict(self):
        # This is more of an integration test
        df = preprocessing.load_data()
        model = Model()
        model.train(df)
        prediction = model.predict("what is the capital of france?")
        self.assertIn("Geography", prediction)

if __name__ == '__main__':
    unittest.main()

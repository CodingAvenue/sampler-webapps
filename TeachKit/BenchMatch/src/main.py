import argparse
import pandas as pd

from . import config
from . import preprocessing
from .model import Model

def main():
    """Main function to train the model."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--retrain", action="store_true", help="Force a full retrain of the model.")
    args = parser.parse_args()

    if args.retrain:
        print("Forcing full retrain...")
        model = Model()
    else:
        try:
            print("Loading existing model...")
            model = Model.load()
        except FileNotFoundError:
            print("No existing model found. Creating a new one.")
            model = Model()

    print("Loading new data...")
    df = preprocessing.load_data()

    print("Training model...")
    model.train(df)

    print("Saving model...")
    model.save()

    print("Training complete.")

if __name__ == "__main__":
    main()
import argparse
from pathlib import Path

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

models_dir = Path(__file__).resolve().parent / "models"


def train(csv_path):
    df = pd.read_csv(csv_path)
    expected_columns = joblib.load(models_dir / "feature_columns.pkl")

    # feature_columns.pkl selects the same dummy columns as the original notebook.
    y = df["HeartDisease"]
    df_encode = pd.get_dummies(df.drop(columns="HeartDisease"), dtype=int)
    X = df_encode.reindex(columns=expected_columns, fill_value=0).astype(float)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    # Use the training averages when BP or cholesterol is recorded as zero.
    zero_replacements = {}
    for column in ["RestingBP", "Cholesterol"]:
        mean = float(X_train.loc[X_train[column] != 0, column].mean())
        zero_replacements[column] = mean
        X_train[column] = X_train[column].replace(0, mean)
        X_test[column] = X_test[column].replace(0, mean)

    lr_heart = LogisticRegression(solver="newton-cholesky")
    lr_heart.fit(X_train, y_train)

    accuracy = lr_heart.score(X_test, y_test)
    print(f"Logistic Regression accuracy: {accuracy:.4f} ({len(y_test)} test rows)")

    joblib.dump(
        {"model": lr_heart, "zero_replacements": zero_replacements},
        models_dir / "logistic_regression_unscaled.pkl",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train logistic regression without scaling.")
    parser.add_argument("csv", help="Path to heart.csv")
    train(parser.parse_args().csv)

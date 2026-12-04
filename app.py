from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request

project_dir = Path(__file__).resolve().parent
lr_heart_path = project_dir / "models" / "logistic_regression_unscaled.pkl"
expected_columns = joblib.load(project_dir / "models" / "feature_columns.pkl")

GROUPS = (
    ("Patient details", (
        ("Age", "Age", "years", 1, 120, 1),
        ("Sex", "Sex", {"F": "Female", "M": "Male"}),
        ("ChestPainType", "Chest pain type", {
            "ATA": "Atypical angina", "NAP": "Non anginal pain",
            "TA": "Typical angina", "ASY": "Asymptomatic",
        }),
    )),
    ("Resting measurements", (
        ("RestingBP", "Resting blood pressure", "mmHg", 0, 300, 1),
        ("Cholesterol", "Cholesterol", "mg/dL", 0, 1500, 1),
        ("FastingBS", "Fasting blood sugar above 120 mg/dL", {"0": "No", "1": "Yes"}),
        ("RestingECG", "Resting ECG", {"Normal": "Normal", "ST": "ST–T abnormality", "LVH": "LV hypertrophy"}),
    )),
    ("Exercise measurements", (
        ("MaxHR", "Maximum heart rate", "bpm", 1, 300, 1),
        ("ExerciseAngina", "Exercise induced angina", {"N": "No", "Y": "Yes"}),
        ("Oldpeak", "Oldpeak", "ST depression", -10, 20, 0.1),
        ("ST_Slope", "ST slope", {"Up": "Upsloping", "Flat": "Flat", "Down": "Downsloping"}),
    )),
)
FIELDS = [field for _, fields in GROUPS for field in fields]
app = Flask(__name__)


def prepare_input(form_data):
    """Map raw CSV field names to the saved feature order."""
    input_data = dict.fromkeys(expected_columns, 0)
    for key, label, *spec in FIELDS:
        value = form_data.get(key)
        if isinstance(spec[0], dict):
            option = str(value)
            if option not in spec[0]:
                raise ValueError(f"Choose a value for {label}.")
            if key == "FastingBS":
                input_data[key] = int(option)
            else:
                column = f"{key}_{option}"
                if column in input_data:
                    input_data[column] = 1
            continue

        _, low, high, step = spec
        try:
            number = float(value)
        except (TypeError, ValueError, OverflowError):
            raise ValueError(f"Enter a number for {label}.") from None
        if isinstance(value, bool) or not low <= number <= high:
            raise ValueError(f"{label} must be between {low} and {high}.")
        if step == 1 and not number.is_integer():
            raise ValueError(f"{label} must be a whole number.")
        input_data[key] = number

    return pd.DataFrame([input_data], columns=expected_columns)


@app.get("/")
def index():
    return render_template("index.html", groups=GROUPS)


@app.post("/predict")
def predict():
    form_data = request.get_json(silent=True)
    if not isinstance(form_data, dict):
        return jsonify(error="Enter the profile details and try again."), 400
    try:
        input_df = prepare_input(form_data)
    except ValueError as error:
        return jsonify(error=str(error)), 400
    if not lr_heart_path.is_file():
        return jsonify(error="The model file is missing. Run train_model.py to restore it."), 503
    artifact = joblib.load(lr_heart_path)
    for column, mean in artifact["zero_replacements"].items():
        input_df[column] = input_df[column].replace(0, mean)
    lr_heart = artifact["model"]
    score = lr_heart.predict_proba(input_df)[0, 1]
    label = lr_heart.predict(input_df)[0]
    return jsonify(score=float(score), label=int(label))


if __name__ == "__main__":
    app.run()

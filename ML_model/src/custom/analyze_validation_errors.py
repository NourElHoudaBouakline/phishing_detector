
import os

import pandas as pd

from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ML_model.src.custom.features_custom import FEATURE_NAMES

PHISHING_LABEL = 0
D = "ML_model/data/processed/features_custom/"

# Load only train and validation
train = pd.read_csv(D + "train.csv")
val = pd.read_csv(D + "validation.csv")

FEATURES = FEATURE_NAMES

X_train = train[FEATURES]
y_train = train["label"]

X_val = val[FEATURES]
y_val = val["label"]

# Convert labels: phishing = 1, legitimate = 0
y_val_phishing = (y_val == PHISHING_LABEL).astype(int)

MODELS = {
    "logreg": make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=2000)
    ),
    "hgb": HistGradientBoostingClassifier(random_state=42),
}

os.makedirs("ML_model/results", exist_ok=True)

for model_name, model in MODELS.items():

    print(f"\nTraining {model_name}...", flush=True)

    model.fit(X_train, y_train)

    # Find the probability column for phishing (label 0)
    phishing_index = list(model.classes_).index(PHISHING_LABEL)

    probabilities = model.predict_proba(X_val)[:, phishing_index]

    # Use the original threshold of 0.5 for this analysis
    predictions = (probabilities >= 0.5).astype(int)

    # Actual labels: phishing = 1, legitimate = 0
    actual = y_val_phishing.to_numpy()

    # Identify errors
    false_negative = (actual == 1) & (predictions == 0)
    false_positive = (actual == 0) & (predictions == 1)

    # Create a results table
    errors = val[["URL", "label"] + FEATURES].copy()

    errors["actual_phishing"] = actual
    errors["predicted_phishing"] = predictions
    errors["phishing_probability"] = probabilities

    errors["error_type"] = "correct"

    errors.loc[false_negative, "error_type"] = "false_negative"
    errors.loc[false_positive, "error_type"] = "false_positive"

    # Keep only incorrect predictions
    errors = errors[errors["error_type"] != "correct"].copy()

    # Save errors for each model
    output = f"ML_model/results/{model_name}_validation_errors.csv"

    errors.to_csv(output, index=False)

    print(f"\n===== {model_name.upper()} =====")
    print("False negatives:", false_negative.sum())
    print("False positives:", false_positive.sum())
    print("Total errors:", len(errors))

    print("\nFalse negative examples:")
    print(
        errors[errors["error_type"] == "false_negative"]
        [["URL", "phishing_probability"]]
        .head(10)
        .to_string(index=False)
    )

    print("\nFalse positive examples:")
    print(
        errors[errors["error_type"] == "false_positive"]
        [["URL", "phishing_probability"]]
        .head(10)
        .to_string(index=False)
    )

    print(f"\nSaved: {output}")

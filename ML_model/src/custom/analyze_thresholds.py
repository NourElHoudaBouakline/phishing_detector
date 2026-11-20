
import os

import pandas as pd

from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

from ML_model.src.custom.features_custom import FEATURE_NAMES

PHISHING_LABEL = 0
D = "ML_model/data/processed/features_custom/"

train = pd.read_csv(D + "train.csv")
val = pd.read_csv(D + "validation.csv")

FEATURES = FEATURE_NAMES

X_train = train[FEATURES]
y_train = train["label"]

X_val = val[FEATURES]
y_val = val["label"]

# Convert phishing label to positive class
y_val_phishing = (y_val == PHISHING_LABEL).astype(int)

MODELS = {
    "logreg": make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=2000)
    ),
    "hgb": HistGradientBoostingClassifier(random_state=42),
}

THRESHOLDS = [
    0.10, 0.15, 0.20, 0.25, 0.30,
    0.35, 0.40, 0.45, 0.50, 0.55,
    0.60, 0.65, 0.70, 0.75, 0.80
]

rows = []

for model_name, model in MODELS.items():

    print(f"\nTraining {model_name}...", flush=True)

    model.fit(X_train, y_train)

    phishing_index = list(model.classes_).index(PHISHING_LABEL)

    probabilities = model.predict_proba(X_val)[:, phishing_index]

    for threshold in THRESHOLDS:

        predictions = (probabilities >= threshold).astype(int)

        tn, fp, fn, tp = confusion_matrix(
            y_val_phishing,
            predictions,
            labels=[0, 1]
        ).ravel()

        rows.append({
            "model": model_name,
            "threshold": threshold,
            "precision": precision_score(
                y_val_phishing, predictions, zero_division=0
            ),
            "recall": recall_score(
                y_val_phishing, predictions, zero_division=0
            ),
            "f1": f1_score(
                y_val_phishing, predictions, zero_division=0
            ),
            "TP": tp,
            "FN": fn,
            "FP": fp,
            "TN": tn
        })

results = pd.DataFrame(rows).round(4)

os.makedirs("ML_model/results", exist_ok=True)

results.to_csv(
    "ML_model/results/threshold_analysis.csv",
    index=False
)

for model_name in MODELS:

    print(f"\n===== {model_name.upper()} =====")

    print(
        results[results["model"] == model_name]
        .to_string(index=False)
    )

print("\nSaved: ML_model/results/threshold_analysis.csv")

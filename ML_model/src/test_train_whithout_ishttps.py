
from pathlib import Path

import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    roc_auc_score,
)

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "ML_model" / "data" / "processed" / "sets"

train_df = pd.read_csv(DATA_DIR / "train.csv")
val_df = pd.read_csv(DATA_DIR / "validation.csv")

FEATURES = [
    "URLLength",
    "DomainLength",
    "IsDomainIP",
    "TLDLength",
    "NoOfSubDomain",
    "HasObfuscation",
    "NoOfObfuscatedChar",
    "ObfuscationRatio",
    "NoOfLettersInURL",
    "LetterRatioInURL",
    "NoOfDegitsInURL",
    "DegitRatioInURL",
    "NoOfEqualsInURL",
    "NoOfQMarkInURL",
    "NoOfAmpersandInURL",
    "NoOfOtherSpecialCharsInURL",
    "SpacialCharRatioInURL",
]

TARGET = "label"
PHISHING_LABEL = 0

X_train = train_df[FEATURES]
y_train = train_df[TARGET]

X_val = val_df[FEATURES]
y_val = val_df[TARGET]

model = RandomForestClassifier(
    n_estimators=300,
    random_state=42,
    n_jobs=-1,
)

model.fit(X_train, y_train)

predictions = model.predict(X_val)

phishing_index = list(model.classes_).index(PHISHING_LABEL)
probabilities = model.predict_proba(X_val)[:, phishing_index]

print("Random Forest WITHOUT IsHTTPS")
print("--------------------------------")
print(f"Accuracy:  {accuracy_score(y_val, predictions):.4f}")
print(f"Precision: {precision_score(y_val, predictions, pos_label=0):.4f}")
print(f"Recall:    {recall_score(y_val, predictions, pos_label=0):.4f}")
print(f"F1-score:  {f1_score(y_val, predictions, pos_label=0):.4f}")
print(
    f"ROC-AUC:   "
    f"{roc_auc_score((y_val == 0).astype(int), probabilities):.4f}"
)

print("\nConfusion Matrix:")
print(confusion_matrix(y_val, predictions, labels=[0, 1]))

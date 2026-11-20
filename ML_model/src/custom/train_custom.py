import os
import tempfile
import time

import joblib
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, confusion_matrix,
                             f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ML_model.src.custom.features_custom import FEATURE_NAMES, NUMERIC, SEMANTIC_RULES

PHISHING_LABEL = 0
D = "ML_model/data/processed/features_custom/"

train = pd.read_csv(D + "train.csv")
val = pd.read_csv(D + "validation.csv")      # the test file is NOT loaded here


def evaluate(model, X, y):
    y_ph = (y == PHISHING_LABEL).astype(int)
    col = list(model.classes_).index(PHISHING_LABEL)   # never hardcode [:, 1]
    proba = model.predict_proba(X)[:, col]
    pred = (proba >= 0.5).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_ph, pred).ravel()
    return {
        "precision": precision_score(y_ph, pred),
        "recall": recall_score(y_ph, pred),
        "f1": f1_score(y_ph, pred),
        "pr_auc": average_precision_score(y_ph, proba),
        "roc_auc": roc_auc_score(y_ph, proba),
        "TP": tp, "FN": fn, "FP": fp, "TN": tn,
    }


def size_mb(model):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "m.joblib")
        joblib.dump(model, path)
        return os.path.getsize(path) / 1e6


MODELS = {
    "logreg": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)),
    "rf": lambda: RandomForestClassifier(n_estimators=300, n_jobs=-1, random_state=42),
    "hgb": lambda: HistGradientBoostingClassifier(random_state=42),
}

# Decided in advance: no new sets added after seeing results
FEATURE_SETS = {
    "all": FEATURE_NAMES,
    "no_not_https": [f for f in FEATURE_NAMES if f != "not_https"],
    "numeric_only": NUMERIC,
    "numeric+semantic": NUMERIC + SEMANTIC_RULES,
}

rows = []
for fs_name, cols in FEATURE_SETS.items():
    for m_name, make in MODELS.items():
        t0 = time.time()
        model = make().fit(train[cols], train["label"])
        fit_s = time.time() - t0
        metrics = evaluate(model, val[cols], val["label"])
        row = {"features": fs_name, "model": m_name, **metrics,
               "fit_s": round(fit_s, 1), "size_mb": round(size_mb(model), 1)}
        rows.append(row)
        print(row, flush=True)               # progress while it runs

results = pd.DataFrame(rows).round(4)
os.makedirs("ML_model/results", exist_ok=True)
results.to_csv("ML_model/results/validation_custom.csv", index=False)
print("\n", results.to_string(index=False))
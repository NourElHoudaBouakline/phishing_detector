
from pathlib import Path

#saves and loads tested models to and from disk (.joblib files). It is the standard tool for scikit-learn models.
import joblib

import pandas as pd
#simple linear model that outputs a probability. It is fast and easy to interpret
from sklearn.linear_model import LogisticRegression
#many decision trees that vote together. It handles non-linear relationships and needs no scaling
from sklearn.ensemble import RandomForestClassifier
#imports the vectorizer that turns raw URL text into character n-gram TF-IDF features
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report,
    confusion_matrix,
)

# Project paths
ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "ML_model" / "data" / "processed" / "sets"
MODEL_DIR = ROOT / "ML_model" / "models"


# Dataset columns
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
    "IsHTTPS",
]

TARGET = "label"

#in this dataset label 0 = phishing and label 1 = legitimate; metrics will use 0 as the "positive" class
PHISHING_LABEL = 0

# Load test data
test_df = pd.read_csv(DATA_DIR / "test.csv")


X_test = test_df[FEATURES]
y_test = test_df[TARGET]


# random forest model
model = joblib.load(MODEL_DIR / "random_forest.joblib")

#predict returns the hard class (0 or 1) for each validation row.
predictions = model.predict(X_test)
#predict_proba returns a probability per class. [:, 0] keeps only the probability of class 0 (phishing)
phishing_index= list(model.classes_).index(PHISHING_LABEL)
probabilities = model.predict_proba(X_test)[:, phishing_index]
#keep the output readable
print(f"\n{'=' * 50}")
print(f"Random forset model - Test Evalution")
print("=" * 50)
#Share of all predictions that are correct
print(f"Accuracy:  {accuracy_score(y_test, predictions):.4f}")
#Of the URLs flagged as phishing, how many really are?
print(f"Precision: {precision_score(y_test, predictions,pos_label=PHISHING_LABEL):.4f}")
#Of the real phishing URLs, how many were caught?
print(f"Recall:    {recall_score(y_test, predictions, pos_label=PHISHING_LABEL):.4f}")
#The harmonic mean of precision and recall, a single balanced number
print(f"F1-score:  {f1_score(y_test, predictions, pos_label=PHISHING_LABEL):.4f}")
#Measures how well the model ranks phishing above legitimate across all possible thresholds (1.0 is perfect, 0.5 is random).
#It uses probabilities, not hard predictions.
print(f"ROC-AUC:   {roc_auc_score((y_test==PHISHING_LABEL).astype(int), probabilities):.4f}")
#shows exactly where errors occur
print("\nConfusion Matrix(labels:[0, 1]):")
print(confusion_matrix(y_test, predictions,labels=[0, 1]))
#A text summary with precision,recall,F1 and support(number of samples) for each class
print("\nClassification Report:")
print(classification_report(y_test, predictions, labels=[0, 1]))
        










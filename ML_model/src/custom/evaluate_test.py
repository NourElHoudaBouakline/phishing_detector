
# Import os to create the results directory.
import os

# Import joblib to load the saved model package.
import joblib

# Import pandas to read datasets and save evaluation results.
import pandas as pd

# Import evaluation metrics.
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    roc_auc_score,
    confusion_matrix
)


# Path to the saved model package.
MODEL_PATH = "ML_model/models/custom_v1.joblib"

# Path to the custom test dataset.
TEST_PATH = "ML_model/data/processed/features_custom/test.csv"

# Directory where evaluation results will be saved.
RESULTS_DIR = "ML_model/results/"

# Create the results directory if it does not exist.
os.makedirs(RESULTS_DIR, exist_ok=True)


# Load the saved model package.
package = joblib.load(MODEL_PATH)

# Retrieve the trained Logistic Regression pipeline.
model = package["model"]

# Retrieve the feature names in their original training order.
FEATURE_NAMES = package["feature_names"]

# Retrieve the selected classification threshold.
THRESHOLD = package["threshold"]

# The positive class in the trained model represents phishing.
PHISHING_LABEL = 1


# Load the test dataset for the final evaluation.
test = pd.read_csv(TEST_PATH)

# Select the same 25 features used during training.
X_test = test[FEATURE_NAMES]

# Retrieve the original labels from the test dataset.
y_test = test["label"]

# Convert original labels so phishing becomes class 1.
y_test_phishing = (y_test == 0).astype(int)


# Find the probability column corresponding to phishing class 1.
phishing_index = list(model.classes_).index(PHISHING_LABEL)

# Calculate phishing probabilities for all test URLs.
probabilities = model.predict_proba(X_test)[:, phishing_index]

# Classify URLs using the threshold selected on validation data.
predictions = (probabilities >= THRESHOLD).astype(int)


# Calculate the confusion matrix.
# Class 0 represents legitimate and class 1 represents phishing.
tn, fp, fn, tp = confusion_matrix(
    y_test_phishing,
    predictions,
    labels=[0, 1]
).ravel()


# Calculate precision.
precision = precision_score(
    y_test_phishing,
    predictions,
    zero_division=0
)

# Calculate recall.
recall = recall_score(
    y_test_phishing,
    predictions,
    zero_division=0
)

# Calculate the F1-score.
f1 = f1_score(
    y_test_phishing,
    predictions,
    zero_division=0
)

# Calculate the area under the Precision-Recall curve.
pr_auc = average_precision_score(
    y_test_phishing,
    probabilities
)

# Calculate the area under the ROC curve.
roc_auc = roc_auc_score(
    y_test_phishing,
    probabilities
)


# Display the final evaluation results.
print("\n===== FINAL TEST RESULTS =====")

# Display the model name.
print(f"Model: {package['model_name']}")

# Display the model version.
print(f"Version: {package['version']}")

# Display the classification threshold.
print(f"Threshold: {THRESHOLD}")

# Display the number of test samples.
print(f"Test samples: {len(test)}")

# Display the evaluation metrics.
print(f"Precision: {precision:.4f}")
print(f"Recall:    {recall:.4f}")
print(f"F1-score:  {f1:.4f}")
print(f"PR-AUC:    {pr_auc:.4f}")
print(f"ROC-AUC:   {roc_auc:.4f}")

# Display the confusion matrix counts.
print("\nConfusion Matrix:")
print(f"TP: {tp}")
print(f"FN: {fn}")
print(f"FP: {fp}")
print(f"TN: {tn}")


# Store the metrics in a dictionary.
metrics = {
    "model": package["model_name"],
    "version": package["version"],
    "threshold": THRESHOLD,
    "test_samples": len(test),
    "precision": precision,
    "recall": recall,
    "f1": f1,
    "pr_auc": pr_auc,
    "roc_auc": roc_auc,
    "TP": tp,
    "FN": fn,
    "FP": fp,
    "TN": tn
}

# Convert the metrics dictionary into a DataFrame.
metrics_df = pd.DataFrame([metrics])

# Save the final metrics report.
metrics_path = os.path.join(
    RESULTS_DIR,
    "test_custom_v1_metrics.csv"
)

metrics_df.to_csv(metrics_path, index=False)


# Create a separate table containing individual test predictions.
predictions_df = pd.DataFrame({
    # Keep the original URL for identifying each test example.
    "URL": test["URL"],

    # Store the original dataset label (0 = phishing, 1 = legitimate).
    "true_label": y_test,

    # Store the actual phishing indicator (1 = phishing).
    "true_phishing": y_test_phishing,

    # Store the predicted phishing indicator (1 = phishing).
    "predicted_phishing": predictions,

    # Convert predictions back to the original dataset label convention.
    "predicted_label": (predictions == 0).astype(int),

    # Store the predicted phishing probability.
    "phishing_probability": probabilities
})

# Save individual predictions for later error analysis.
predictions_path = os.path.join(
    RESULTS_DIR,
    "test_custom_v1_predictions.csv"
)

predictions_df.to_csv(predictions_path, index=False)


# Display the paths of the saved results.
print("\nEvaluation reports saved:")
print(metrics_path)
print(predictions_path)

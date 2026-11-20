
from pathlib import Path
import sys

import joblib
import pandas as pd


# --------------------------------------------------
# 1. Define project paths
# --------------------------------------------------

# Project root: phishguard/
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Add project root and custom folder to Python's import path
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "ML_model" / "src" / "custom"))

# Import the existing feature extraction functions
from features_custom import safe_extract, to_vector, FEATURE_NAMES


# Input file containing the 32 URLs
URL_FILE = PROJECT_ROOT / "ML_model" / "data" / "external" / "handmade_url.txt"

# Saved model package
MODEL_FILE = PROJECT_ROOT / "ML_model" / "models" / "custom_v1.joblib"

# Output file
OUTPUT_DIR = PROJECT_ROOT / "ML_model" / "results"
OUTPUT_FILE = OUTPUT_DIR / "external_urls_predictions.csv"


# --------------------------------------------------
# 2. Load the saved model package
# --------------------------------------------------

package = joblib.load(MODEL_FILE)

model = package["model"]
feature_names = package["feature_names"]
threshold = package["threshold"]

# Check that the feature order matches the training order
if feature_names != FEATURE_NAMES:
    raise ValueError("Feature order does not match the saved model!")

# Class 1 represents phishing in this saved model
phishing_index = list(model.classes_).index(1)

print("Model loaded:", package["model_name"])
print("Threshold:", threshold)
print("Number of features:", len(feature_names))


# --------------------------------------------------
# 3. Read the external URLs
# --------------------------------------------------

with open(URL_FILE, "r", encoding="utf-8") as file:
    urls = [
        line.strip()
        for line in file
        if line.strip()
    ]

print("\nNumber of URLs loaded:", len(urls))


# --------------------------------------------------
# 4. Extract features from each URL
# --------------------------------------------------

valid_urls = []
feature_vectors = []

results = []

for url in urls:

    # Reuse the existing safe feature extractor
    features = safe_extract(url)

    # If extraction fails, keep the URL in the report
    if features is None:
        results.append({
            "url": url,
            "status": "feature_extraction_failed",
            "phishing_probability": None,
            "predicted_phishing": None,
            "prediction": None,
        })
        continue

    # Convert features into the exact training order
    vector = to_vector(features)

    valid_urls.append(url)
    feature_vectors.append(vector)


# --------------------------------------------------
# 5. Predict using the saved model
# --------------------------------------------------

if feature_vectors:

    # Build a DataFrame with the expected feature columns
    X_external = pd.DataFrame(
        feature_vectors,
        columns=feature_names
    )

    # Get phishing probabilities
    probabilities = model.predict_proba(X_external)[
        :, phishing_index
    ]

    # Apply the threshold selected using validation data
    predictions = (probabilities >= threshold).astype(int)

    # Store predictions
    for url, probability, prediction in zip(
        valid_urls,
        probabilities,
        predictions
    ):

        results.append({
            "url": url,
            "status": "success",
            "phishing_probability": round(float(probability), 6),
            "predicted_phishing": int(prediction),
            "prediction": (
                "Phishing" if prediction == 1
                else "Legitimate"
            ),
        })


# --------------------------------------------------
# 6. Save the results
# --------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

results_df = pd.DataFrame(results)

results_df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8"
)


# --------------------------------------------------
# 7. Display a summary
# --------------------------------------------------

successful = results_df[
    results_df["status"] == "success"
]

print("\n===== EXTERNAL URL TEST RESULTS =====")

print("Total URLs:", len(urls))
print("Successfully analyzed:", len(successful))
print("Extraction failures:", len(urls) - len(successful))

if not successful.empty:

    print(
        "Predicted phishing:",
        (successful["predicted_phishing"] == 1).sum()
    )

    print(
        "Predicted legitimate:",
        (successful["predicted_phishing"] == 0).sum()
    )

print("\nResults saved to:")
print(OUTPUT_FILE)

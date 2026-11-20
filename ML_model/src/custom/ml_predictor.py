
from pathlib import Path
import joblib
import pandas as pd

from ML_model.src.custom.features_custom import (
    FEATURE_NAMES,
    safe_extract,
    to_vector,
)

# Locate the project root independently of the current working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Path to the saved model package.
MODEL_PATH = PROJECT_ROOT / "ML_model" / "models" / "custom_v1.joblib"

# Load the saved model package.
model_package = joblib.load(MODEL_PATH)

# Retrieve the trained model and its configuration.
model = model_package["model"]
threshold = model_package["threshold"]
model_name = model_package["model_name"]
model_version = model_package["version"]
model_features = model_package["feature_names"]

# Verify that the API uses the same features and order as training.
if list(model_features) != FEATURE_NAMES:
    raise ValueError("ML feature order mismatch!")

# Find the classifier's positive class (1 = phishing).
phishing_class_index = list(model.classes_).index(1)


def predict_url(raw_url: str) -> dict:
    """
    Analyze a URL using the trained custom ML model.
    """

    # Extract the same 25 features used during training.
    features = safe_extract(raw_url)

    if features is None:
        raise ValueError("Unable to extract URL features.")

    # Convert the features into the correct ordered vector.
    vector = to_vector(features)

    # Get probabilities for both classes.
    input_data = pd.DataFrame([vector], columns=FEATURE_NAMES)

    probabilities = model.predict_proba(input_data)[0]
    # Probability that the URL is phishing.
    phishing_probability = float(
        probabilities[phishing_class_index]
    )

    # Apply the threshold selected during validation.
    prediction = int(phishing_probability >= threshold)

    return {
        "prediction": "phishing" if prediction == 1 else "legitimate",
        "is_phishing": bool(prediction),
        "probability": phishing_probability,
        "threshold": threshold,
        "model_name": model_name,
        "model_version": model_version,
    }
if __name__ == "__main__":
    test_urls = [
        "https://www.google.com",
        "http://suspicious-example.com/login",
        "https://paypal.com",
    ]

    for url in test_urls:
        result = predict_url(url)

        print(f"\nURL: {url}")
        print(f"Prediction: {result['prediction']}")
        print(f"Probability: {result['probability']:.4f}")
import os
# Import joblib to save the trained model.
import joblib
# Import pandas to read the training CSV file.
import pandas as pd
# Import Logistic Regression, our selected classification algorithm.
from sklearn.linear_model import LogisticRegression
# Import make_pipeline to combine preprocessing and classification.
from sklearn.pipeline import make_pipeline
# Import StandardScaler to standardize numerical features.
from sklearn.preprocessing import StandardScaler
# Import the exact feature names and their order.
from ML_model.src.custom.features_custom import FEATURE_NAMES

# Original label representing phishing URLs.
PHISHING_LABEL = 0
# Path to the directory containing the custom feature datasets.
D = "ML_model/data/processed/features_custom/"
# Path where the final trained model will be saved.
MODEL_DIR = "ML_model/models/"
# Name of the saved model file.
MODEL_PATH = os.path.join(MODEL_DIR, "custom_v1.joblib")

# Select the threshold chosen using validation results.
THRESHOLD = 0.25

# Read ONLY the training dataset.
train = pd.read_csv(D + "train.csv")

# Select the 25 custom features in their original order.
X_train = train[FEATURE_NAMES]

# Extract the original labels.
y_train = train["label"]

# Convert labels so phishing becomes the positive class (1).
y_train_phishing = (y_train == PHISHING_LABEL).astype(int)

# Create the Logistic Regression pipeline.
model = make_pipeline(
    # Standardize the input features before classification.
    StandardScaler(),

    # Create the Logistic Regression classifier.
    LogisticRegression(max_iter=2000)
)

# Train the pipeline using the training features and converted labels.
model.fit(X_train, y_train_phishing)

# Create the directory if it does not already exist.
os.makedirs(MODEL_DIR, exist_ok=True)

# Package the model and its configuration together.
model_package = {
    # Store the fitted Logistic Regression pipeline.
    "model": model,

    # Store feature names in the exact order used during training.
    "feature_names": FEATURE_NAMES,

    # Store the original dataset label representing phishing.
    "phishing_label": PHISHING_LABEL,

    # Store the probability threshold selected on validation data.
    "threshold": THRESHOLD,

    # Store the model name for identification.
    "model_name": "logreg_custom_v1",

    # Store the model version.
    "version": "1.0"
}

# Save the complete model package to disk.
joblib.dump(model_package, MODEL_PATH)

# Display a confirmation message.
print("\nModel training and saving completed successfully!")

# Display the saved model location.
print(f"Model saved to: {MODEL_PATH}")

# Display the number of features used during training.
print(f"Number of features: {len(FEATURE_NAMES)}")

# Display the selected classification threshold.
print(f"Threshold: {THRESHOLD}")

# Display the labels used by the trained classifier.
print(f"Model classes: {model.classes_}")

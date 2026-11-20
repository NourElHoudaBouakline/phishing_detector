
from pathlib import Path

import pandas as pd
from sklearn.metrics import roc_auc_score

from ML_model.src.custom.features_custom import FEATURE_NAMES


# --------------------------------------------------
# 1. Paths
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[2]

VALIDATION_PATH = (
    ROOT_DIR
    / "ML_model"
    / "data"
    / "processed"
    / "features_custom"
    / "validation.csv"
)

RESULTS_DIR = ROOT_DIR / "ML_model" / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_CSV = RESULTS_DIR / "single_feature_auc.csv"
OUTPUT_REPORT = RESULTS_DIR / "single_feature_auc.md"


# --------------------------------------------------
# 2. Load validation data
# --------------------------------------------------

if not VALIDATION_PATH.exists():
    raise FileNotFoundError(
        f"Validation feature table not found: {VALIDATION_PATH}"
    )

df = pd.read_csv(VALIDATION_PATH)

required_columns = ["label"] + FEATURE_NAMES
missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing columns in validation.csv: {missing_columns}"
    )

if df["label"].isna().any():
    raise ValueError("The validation labels contain missing values.")

# Phishing = positive class (1)
y_phishing = (df["label"] == 0).astype(int)

if set(y_phishing.unique()) != {0, 1}:
    raise ValueError(
        "The validation set must contain both phishing and legitimate URLs."
    )


# --------------------------------------------------
# 3. Calculate individual feature AUC
# --------------------------------------------------

results = []

for feature in FEATURE_NAMES:

    values = pd.to_numeric(df[feature], errors="coerce")

    if values.isna().any():
        raise ValueError(
            f"Feature '{feature}' contains missing or non-numeric values."
        )

    if values.nunique() < 2:
        results.append({
            "feature": feature,
            "auc": None,
            "auc_strength": None,
            "direction": "constant feature",
        })
        continue

    auc = roc_auc_score(y_phishing, values)

    # AUC below 0.5 means the feature is inversely associated
    # with phishing. auc_strength measures predictive strength
    # regardless of direction.
    auc_strength = max(auc, 1 - auc)

    if auc > 0.5:
        direction = "higher values associated with phishing"
    elif auc < 0.5:
        direction = "lower values associated with phishing"
    else:
        direction = "no discrimination"

    results.append({
        "feature": feature,
        "auc": auc,
        "auc_strength": auc_strength,
        "direction": direction,
    })


# --------------------------------------------------
# 4. Sort and save results
# --------------------------------------------------

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="auc_strength",
    ascending=False,
    na_position="last",
)

results_df.to_csv(OUTPUT_CSV, index=False)


# --------------------------------------------------
# 5. Generate a Markdown report
# --------------------------------------------------

report_lines = [
    "# Single-Feature ROC-AUC Analysis",
    "",
    "- Dataset: validation feature table",
    "- Positive class: phishing (`label = 0`)",
    f"- Number of validation rows: {len(df)}",
    f"- Number of features analyzed: {len(FEATURE_NAMES)}",
    "- Test set: not used",
    "",
    "## Results",
    "",
    "| Feature | ROC-AUC | AUC strength | Direction |",
    "|---|---:|---:|---|",
]

for _, row in results_df.iterrows():

    if pd.isna(row["auc"]):
        auc_text = "N/A"
        strength_text = "N/A"
    else:
        auc_text = f"{row['auc']:.4f}"
        strength_text = f"{row['auc_strength']:.4f}"

    report_lines.append(
        f"| {row['feature']} | {auc_text} "
        f"| {strength_text} | {row['direction']} |"
    )

report_lines.extend([
    "",
    "## Interpretation guide",
    "",
    "- ROC-AUC near 0.5: the feature alone has little discriminatory power.",
    "- ROC-AUC near 1.0: higher feature values strongly rank phishing URLs.",
    "- ROC-AUC near 0.0: lower feature values strongly rank phishing URLs.",
    "- AUC strength is `max(AUC, 1 - AUC)` and measures strength regardless of direction.",
    "- A high individual AUC does not by itself prove data leakage.",
    "",
    "Investigate unusually strong features to determine whether their predictive "
    "power comes from a meaningful URL characteristic or a dataset-specific artifact.",
    "",
])

OUTPUT_REPORT.write_text(
    "\n".join(report_lines),
    encoding="utf-8",
)

print("Single-feature AUC analysis completed.")
print(f"CSV report: {OUTPUT_CSV}")
print(f"Markdown report: {OUTPUT_REPORT}")
print()
print(results_df.to_string(index=False))

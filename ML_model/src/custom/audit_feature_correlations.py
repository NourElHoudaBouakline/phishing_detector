
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "ML_model/data/processed/sets/train.csv"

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

df = pd.read_csv(DATA_PATH)

print("Feature correlations with label:")
correlations = (
    df[FEATURES + ["label"]]
    .corr(numeric_only=True)["label"]
    .drop("label")
    .sort_values(key=abs, ascending=False)
)

print(correlations.to_string())

print("\nUnique values per feature:")
print(df[FEATURES].nunique().sort_values().to_string())

print("\nFeatures with only one value:")
print(df[FEATURES].nunique()[lambda x: x <= 1])

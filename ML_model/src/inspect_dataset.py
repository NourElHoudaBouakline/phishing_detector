import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

#for this dataset label=1 means legit url and label=0 means phishing url
df = pd.read_csv("ML_model/data/raw/PhiUSIIL_Phishing_URL_Dataset.csv")

#display the dimensions of the dataset
print("====Dataset shape====")
print(df.shape)

# Display the first 5 rows
print("====First 5 rows====")
print(df.head())

# Display column names
print("====Columns====")
print(df.columns.tolist())

# Display information (types)about columns
print("====Dataset information====")
df.info()

# Check missing values
print("====Missing values====")
print(df.isnull().sum())

# Check class distribution
print("====Label distribution====")
print(df["label"].value_counts())

# Check duplicate URLs
print("====Duplicate URLs====")
# Find all duplicated URLs
#keep=False marks all duplicates as True, not just the first or last occurrence
duplicates = df[df["URL"].duplicated(keep=False)]

print("Total duplicated rows:", len(duplicates))

# Display the first 20 duplicated records
print(duplicates[["URL", "label"]].head(20))
# Group records by URL and count distinct labels
label_counts = df.groupby("URL")["label"].nunique()

# URLs associated with more than one label
conflicting_urls = label_counts[label_counts > 1]

print("Number of URLs with conflicting labels:",
      len(conflicting_urls))

print(conflicting_urls)
#scheme verification to decide whether i change the normalization function to add https:// or not
has_scheme = df["URL"].str.match(
    r"^[a-zA-Z][a-zA-Z0-9+.-]*://",
    na=False
)

print("URLs with scheme:", has_scheme.sum())
print("URLs without scheme:", (~has_scheme).sum())

# The is no conflicting urls so we can drop the duplicates and keep the first occurrence
cleaned_df = df.drop_duplicates(subset="URL", keep="first")
cleaned_df.to_csv(
    "ML_model/data/processed/cleaned_dataset.csv",
    index=False
)
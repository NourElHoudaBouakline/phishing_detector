import pandas as pd
import sys
from pathlib import Path
import tldextract
from urllib.parse import urlsplit
import ipaddress
# ==============     Select URL-based features ================
selected_features = [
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
        "IsHTTPS"
    ]
def main():
    #the next two lines for resolving the import error 
    #they add the root directory to the system path so that the module can be imported
    ROOT_DIR = Path(__file__).resolve().parents[2]
    sys.path.append(str(ROOT_DIR))

    from rule_based_analyzer_baseline.normalize_urls import normalize_url

    df= pd.read_csv("ML_model/data/processed/cleaned_dataset.csv")

    # ======== another check before proceeding with feature selection ========

    # Check labels
    print("\nLabel distribution:")
    print(df["label"].value_counts())

    # Check missing values
    print("\nTotal missing values:", df.isnull().sum().sum())

    # Check duplicates
    print("\nDuplicate URLs:", df["URL"].duplicated().sum())

    # ================        Validate URLs      ====================
    invalid_urls = []

    for index, url in df["URL"].items():
        try:
            normalize_url(url)
        except (ValueError, TypeError) as e:
            invalid_urls.append((index, url, str(e)))

    print("Total URLs:", len(df))
    print("Invalid URLs:", len(invalid_urls))

    print("\nInvalid URL details:")

    for index, url, error in invalid_urls:
        print(f"Index: {index}")
        print(f"URL: {url}")
        print(f"Reason: {error}")
        print("-" * 50)

    # Remove rows containing invalid URLs
    invalid_indices = [item[0] for item in invalid_urls]

    df = df.drop(index=invalid_indices)

    # Reset row indexes
    df = df.reset_index(drop=True)

    print("Dataset shape after removing invalid URLs:", df.shape)


    print()



    

    # Separate input features and target
    X = df[selected_features]
    y = df["label"]

    # Inspect the result
    print("Features shape:", X.shape)
    print("Target shape:", y.shape)

    print("\nFeature columns:")
    print(X.columns.tolist())

    print("\nFeature data types:")
    print(X.dtypes)

    print("\nTarget distribution:")
    print(y.value_counts())


    # =================   Extract registered domain  to avoid domain name leakage================
    #check the domains
    def get_registered_domain(url):
        extracted = tldextract.extract(url)

        if not extracted.domain or not extracted.suffix:
            return None

        return f"{extracted.domain}.{extracted.suffix}"

    df["registered_domain"] = df["URL"].apply(get_registered_domain)
    print(df[["URL", "Domain", "registered_domain"]].head(20))
    print("Unique registered domains:", df["registered_domain"].nunique())
    print("Missing registered domains:", df["registered_domain"].isna().sum())
    missing_domains = df[df["registered_domain"].isna()]
    print("Number of rows:", len(missing_domains))
    print(missing_domains[["URL", "Domain"]].head(20))
    #========= group the columns by domains ==========
    def get_group_domain(url):
        hostname = urlsplit(url).hostname

        if not hostname:
            return None

        # Case 1: The hostname is an IP address
        try:
            ipaddress.ip_address(hostname)
            return hostname
        except ValueError:
            pass

        # Case 2: The hostname is a regular domain
        extracted = tldextract.extract(hostname)

        if not extracted.domain or not extracted.suffix:
            return None

        return f"{extracted.domain}.{extracted.suffix}"
    #create a new column for the group domain to store the result of the function get_group_domain
    df["group_domain"] = df["URL"].apply(get_group_domain)

    #verify the results
    print("Missing groups:", df["group_domain"].isna().sum())
    print("Unique groups:", df["group_domain"].nunique())

    print(
        df[df["Domain"].apply(lambda x: isinstance(x, str) and x.count(".") == 3)]
        [["URL", "group_domain"]]
        .head(10)
    )


    #move the prepared dataset to the processed folder for future use
    df.to_csv(
        "ML_model/data/processed/prepared_dataset.csv",
        index=False
    )
if __name__ == "__main__":
    main()
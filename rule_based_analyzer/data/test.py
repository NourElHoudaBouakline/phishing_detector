import tldextract

# Read URLs from each file
def load_domains(path):
    domains = set()

    with open(path, "r",encoding="UTF-8") as f:
        for line in f:
            url = line.strip()

            if url:
                extracted = tldextract.extract(url)
                domain = extracted.registered_domain

                if domain:
                    domains.add(domain)

    return domains


# Load the three datasets
val_legit = load_domains("rule_based_analyzer/data/validation/legit.txt")
val_phishing = load_domains("rule_based_analyzer/data/validation/phish.txt")
train_phishing = load_domains("rule_based_analyzer/data/train/phishing_urls.txt")
train_legit = load_domains("rule_based_analyzer/data/train/legit_urls.txt")


test_legit = load_domains("rule_based_analyzer/data/test/legit.txt")
test_phishing = load_domains("rule_based_analyzer/data/test/phish.txt")


# Check intersections
print("Train & Val:", train_legit.intersection(val_legit))
print("Train & Test:", train_legit.intersection(test_legit))
print("Val & Test:", val_legit.intersection(test_legit))
print("Train Phishing & Val Phishing:", train_phishing.intersection(val_phishing))
print("Train Phishing & Test Phishing:", train_phishing.intersection(test_phishing))
print("Val Phishing & Test Phishing:", val_phishing.intersection(test_phishing))
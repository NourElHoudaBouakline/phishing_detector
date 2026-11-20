
import math
from collections import Counter
from urllib.parse import urlsplit

import tldextract

from rule_based_analyzer_baseline.normalize_urls import normalize_url

# Reuse the functions from the existing analyzer
from rule_based_analyzer_baseline.analyze import (
    rule_hostname_length,
    rule_many_hyphens,
    rule_subdomain_depth,
    rule_digits,
    rule_ip_adresse,
    rule_has_at_symbol,
    rule_no_https,
    rule_key_words,
    rule_brand_lookalike,
    rule_brand_placement,
    rule_suspicious__tld,
)
_EXTRACT = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None)

def rule_to_feature(result):
    """
    Convert an existing rule result into a numeric feature.

    A rule returns a reason string when triggered,
    or None when it is not triggered.
    """
    return int(result is not None)

#the missing rule 
def calculate_entropy(value):
    """Calculate the character entropy of a string."""

    if not value:
        return 0.0

    counts = Counter(value)
    length = len(value)

    entropy = 0.0

    for count in counts.values():
        probability = count / length
        entropy -= probability * math.log2(probability)

    return entropy


def extract_url_features(raw_url):
    """
    Extract numeric features from a URL.

    This function is shared by:
    - ML model training
    - API prediction

    It returns a dictionary containing only numeric values.
    """

    # Normalize the URL first
    url = normalize_url(raw_url)

    # Parse URL components
    parsed_url = urlsplit(url)

    hostname = parsed_url.hostname or ""
    path = parsed_url.path or ""

    # Extract domain information
    extracted = _EXTRACT(hostname)

    domain = extracted.domain.lower()
    subdomain = extracted.subdomain.lower()
    suffix = extracted.suffix.lower()

    # --------------------------------------------------
    # 1. Reuse the existing rule functions
    # --------------------------------------------------

    features = {
        "long_hostname_rule": rule_to_feature(
            rule_hostname_length(url)
        ),

        "many_hyphens_rule": rule_to_feature(
            rule_many_hyphens(url)
        ),

        "deep_subdomain_rule": rule_to_feature(
            rule_subdomain_depth(url)
        ),

        "many_digits_rule": rule_to_feature(
            rule_digits(url)
        ),

        "is_ip": rule_to_feature(
            rule_ip_adresse(url)
        ),

        "has_at_symbol": rule_to_feature(
            rule_has_at_symbol(url)
        ),

        "not_https": rule_to_feature(
            rule_no_https(url)
        ),

        "has_keywords": rule_to_feature(
            rule_key_words(url)
        ),

        "brand_lookalike": rule_to_feature(
            rule_brand_lookalike(url)
        ),

        "brand_placement": rule_to_feature(
            rule_brand_placement(url)
        ),

        "suspicious_tld": rule_to_feature(
            rule_suspicious__tld(url)
        ),
    }

    # --------------------------------------------------
    # 2. Numerical URL measurements
    # --------------------------------------------------

    # Number of subdomain components, excluding www
    subdomains = [
        part for part in subdomain.split(".")
        if part and part != "www"
    ]

    # Number of digits in the registered domain
    domain_digit_count = sum(
        char.isdigit() for char in domain
    )

    # Total number of digits in the URL
    digit_count = sum(
        char.isdigit() for char in url
    )

    # Total number of letters in the URL
    letter_count = sum(
        char.isalpha() for char in url
    )

    # Total number of special characters
    special_char_count = sum(
        not char.isalnum() for char in url
    )

    # Ratio of digits to URL length
    digit_ratio = (
        digit_count / len(url) if url else 0.0
    )

    # Ratio of letters to URL length
    letter_ratio = (
        letter_count / len(url) if url else 0.0
    )

    features.update({

        # Length measurements
        "url_length": len(url),
        "domain_length": len(domain),
        "tld_length": len(suffix),

        # Domain structure
        "subdomain_depth": len(subdomains),
        "hyphen_count": domain.count("-"),
        "domain_digit_count": domain_digit_count,

        # URL character statistics
        "digit_count": digit_count,
        "digit_ratio": digit_ratio,
        "letter_count": letter_count,
        "letter_ratio": letter_ratio,
        "special_char_count": special_char_count,
        "dot_count": url.count("."),

        # URL components
        "path_length": len(path),

        # URL complexity
        "entropy": calculate_entropy(url),
    })

    return features
# ------------------------------------------------------------
# Feature groups and fixed column order (the "contract")
# ------------------------------------------------------------
SEMANTIC_RULES = ["has_keywords", "brand_lookalike", "brand_placement", "suspicious_tld"]

OTHER_RULES = [
    "long_hostname_rule", "many_hyphens_rule", "deep_subdomain_rule",
    "many_digits_rule", "is_ip", "has_at_symbol", "not_https",
]

NUMERIC = [
    "url_length", "domain_length", "tld_length", "subdomain_depth",
    "hyphen_count", "domain_digit_count", "digit_count", "digit_ratio",
    "letter_count", "letter_ratio", "special_char_count", "dot_count",
    "path_length", "entropy",
]

FEATURE_NAMES = SEMANTIC_RULES + OTHER_RULES + NUMERIC   # 4 + 7 + 14 = 25


def safe_extract(raw_url):
    """Return the feature dict, or None if the URL cannot be parsed."""
    try:
        return extract_url_features(raw_url)
    except Exception:
        return None


def to_vector(features):
    return [features[name] for name in FEATURE_NAMES]
from ML_model.src.custom.features_custom import extract_url_features, FEATURE_NAMES

def test_feature_names_match_extractor():
    out = extract_url_features("https://www.example.com/login?id=1")
    assert set(out) == set(FEATURE_NAMES)

def test_no_scheme_does_not_crash():
    assert extract_url_features("example.com") is not None
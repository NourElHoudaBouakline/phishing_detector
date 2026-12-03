# PhishGuard

PhishGuard is a mobile application for phishing URL detection. Users submit a URL through the Flutter application, and the backend analyzes it using a machine learning model and a rule-based analyzer to assess its risk.

The goal is to provide an understandable risk assessment and highlight suspicious URL characteristics without visiting the submitted URL.

## Features

- Phishing URL detection using a custom machine learning model and a rule-based analyzer.
- URL analysis without opening or fetching the submitted URL.
- Combined risk assessment based on machine learning predictions and security rules.
- Low, Medium, and High risk levels.
- Explanations of suspicious characteristics detected by the rule-based analyzer.
- REST API built with FastAPI.
- Flutter mobile application for submitting URLs and viewing results.

> Mobile-app features are subject to the current implementation status.


### Application Screenshots


The main interface allows users to enter a URL and start the security analysis.

![PhishGuard Home Screen](docs/result_images/1.png)

![PhishGuard Home Screen](docs/result_images/2.png)



## System Architecture

PhishGuard follows a client-server architecture.

The Flutter mobile application allows users to submit URLs and view analysis results. The FastAPI backend validates the submitted URL and sends it to two independent detection components:

- **Machine Learning Model:** Extracts URL-based features and predicts whether the URL is phishing or legitimate.
- **Rule-Based Analyzer:** Evaluates predefined suspicious URL characteristics and produces a risk score with explanations.

The backend combines both results to determine the final risk level and returns the analysis to the mobile application.

```mermaid
flowchart TD
    A[User] --> B[Flutter Mobile App]
    B --> C[FastAPI Backend]
    C --> D[URL Validation and Feature Extraction]
    D --> E[Custom ML Model]
    D --> F[Rule-Based Analyzer]
    E --> G[Combined Risk Assessment]
    F --> G
    G --> H[API Response]
    H --> B
    B --> I[Display Results]
```

## Detection System

PhishGuard uses a hybrid detection approach combining machine learning and rule-based analysis.

### 1. Rule-Based Detection

The rule-based analyzer evaluates suspicious URL characteristics using weighted security rules. Each triggered rule contributes to a risk score.

| Risk Level | Score |
|---|---|
| Low | Below 2 |
| Medium | 2 to below 4 |
| High | 4 or above |

The analyzer also provides explanations describing the suspicious characteristics detected in the URL.

### 2. Machine Learning Detection

PhishGuard uses a custom machine learning model trained on URL-based features. The model analyzes numerical characteristics extracted from URLs to predict phishing or legitimate URLs and provides a phishing probability.

### 3. Combined Analysis

Both detection components operate independently. Their results are combined by the backend to produce a final risk assessment, allowing PhishGuard to consider both learned patterns and predefined suspicious characteristics.

## Rule-Based Detector Evaluation

### Analyzer Versions

| Version | Mean Phishing | Mean Legit | Phishing Missed | False Alarms |
|---|---:|---:|---:|---:|
| v1 (8 rules) | 4.06 | 1.24 | 8 / 16 | 3 / 17 |
| v2 (8 rules) | 4.06 | 0.17 | 8 / 16 | 0 / 17 |
| v3 (10 rules) | 3.9375 | 0.17 | 7 / 16 | 0 / 17 |
| v4 (11 rules) | 3.9375 | 0.17 | 5 / 16 | 0 / 17 |

### Threshold Selection

Thresholds were selected using the validation dataset, which contains 15 phishing URLs and 15 legitimate URLs.

- **T_flag = 2:** The lowest threshold that produces at most one false positive (1 out of 15 legitimate URLs).
- **T_high = 4:** The lowest threshold that produces zero false positives on the validation dataset.

The application uses three risk levels:

- **Low:** score below 2.
- **Medium:** score from 2 to below 4.
- **High:** score of 4 or above.

At T = 4, the detector achieves 100% precision on the validation dataset, but its recall is only 13.33%. This indicates that many phishing URLs are missed. This is an important limitation of the current rule-based detector.

### Weight Tuning Experiments

Two weight adjustments were tested using the training and validation datasets.

**Experiment 1: HTTP rule**

- Original weight: 3
- Tested weight: 2
- Result: No change in validation precision, recall, or F1 at the tested thresholds.
- Decision: Restore the original weight.

**Experiment 2: Keyword rule**

- Original weight: 4
- Tested weight: 3
- Result: At T = 4, validation TP decreased from 2 to 0, and recall decreased from 13.33% to 0%.
- Decision: Restore the original weight.

**Conclusion:** Neither adjustment demonstrated an improvement on the validation dataset. Tuning was stopped after two rounds to avoid overfitting to the small validation set.

### Final Rule Weights

| Rule | Weight | Type |
|---|---:|---|
| `rule_url_length` | 5 | Weak |
| `rule_many_hyphens` | 5 | Weak |
| `rule_subdomain_depth` | 4 | Weak |
| `rule_digits` | 4 | Weak |
| `rule_ip_address` | 7 | Strong |
| `rule_has_at_symbol` | 7 | Strong |
| `rule_no_http` | 3 | Weak |
| `rule_keywords` | 4 | Weak |
| `rule_brand_placement` | 9 | Strong |
| `rule_brand_lookalike` | 9 | Strong |
| `rule_suspicious_tld` | 3 | Weak |

### Held-Out Test Results (rules-v1)

Thresholds were defined before the held-out test evaluation:
flagged = score ≥ 2, high risk = score ≥ 4.
The test set was evaluated once.

| Decision | Threshold | TP | FN | FP | TN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Flagged (medium or high) | ≥ 2 | 11 | 4 | 2 | 15 | 0.85 | 0.73 | 0.79 |
| High risk | ≥ 4 | 4 | 11 | 1 | 16 | 0.80 | 0.27 | 0.40 |

On validation, T = 4 gave 100% precision; on test it dropped to 80%, showing a gap between tuned validation results and unseen data. With 15 phishing URLs, one URL equals 6.7 points of recall, so these numbers are indicative only. Flagging at ≥ 2 reaches 73% recall mostly through low-confidence signals.

### Examples of Missed Phishing URLs (Score 0)

| URL pattern | Why the rules miss it |
|---|---|
| `roblox.et/...` | Name equals a brand; the suffix is not checked |
| `apple-casereport.com` | Brand inside a hyphenated registered domain |
| `tckan.org` | No visible signal in the address |
| `convex-porcupine-739838.framer.app` | Free hosting platform; digits in the subdomain not examined |

## Machine Learning Model

PhishGuard uses a custom URL-based machine learning pipeline to detect phishing URLs.

### Feature Engineering

The model uses numerical features extracted directly from URLs, including:

- URL and domain length
- Number of subdomains
- IP address detection
- HTTPS information
- Digit and special-character statistics
- Obfuscation characteristics
- Character ratios

The feature extraction process transforms each URL into a numerical representation suitable for machine learning inference.

### Model

- **Model:** Logistic Regression
- **Feature set:** Custom URL-based features
- **Decision threshold:** 0.25
- **Model version:** Custom V1.0

The model produces a phishing prediction and a probability score.

### Evaluation

The model was evaluated using separate training, validation, and test datasets.

| Metric | Validation | Test |
|---|---:|---:|
| Precision | 0.9993 | 0.9980 |
| Recall | 0.9932 | 0.9974 |
| F1-score | 0.9963 | 0.9977 |
| PR-AUC | 0.9983 | 0.9994 |
| ROC-AUC | 0.9976 | 0.9992 |

These results reflect performance on the selected dataset and do not guarantee equivalent performance on real-world URLs.

## Combined Risk Assessment

PhishGuard combines the outputs of the machine learning model and the rule-based analyzer.

| ML Result | Rule-Based Result | Final Risk | Agreement |
|---|---|---|---|
| Phishing | Medium/High | High | Both |
| Phishing | Low | Medium | ML only |
| Legitimate | Medium/High | Medium | Rules only |
| Legitimate | Low | Low | None |

This approach allows PhishGuard to distinguish between URLs flagged by both detection methods and URLs flagged by only one detector.

The combined risk level represents the system's assessment and is not a guarantee that a URL is safe or malicious.

## API

PhishGuard provides a REST API developed using FastAPI.

### Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Check API availability |
| `POST` | `/analyze` | Analyze a URL |
| `GET` | `/docs` | Interactive API documentation |

### Analyze URL

**Request:**

```json
{
  "url": "https://example.com"
}
```

**Response (illustrative):**

```json
{
  "url": "https://example.com",
  "score": 0,
  "level": "low",
  "reasons": [],
  "prediction": "legitimate",
  "probability": 0.05,
  "threshold": 0.25,
  "model_name": "logreg_custom_v1",
  "model_version": "1.0",
  "risk_level": "low",
  "agreement": "none"
}
```

The values above are illustrative; actual results depend on the URL being analyzed.

### API Documentation

FastAPI automatically generates interactive documentation:

- Swagger UI: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

## Security Measures

- **No URL visiting:** Submitted URLs are analyzed as strings. The backend does not navigate to or fetch the submitted URL.
- **Input validation:** URL inputs are validated and restricted to supported URL schemes.
- **Request size validation:** URL length is limited to 2048 characters.
- **Rate limiting:** The `/analyze` endpoint is limited to 10 requests per minute per IP address.
- **CORS configuration:** Cross-origin requests are restricted to configured origins.
- **Error handling:** Unexpected backend errors return generic error messages instead of exposing internal exception details.

## Installation and Usage

### Requirements

- Python
- pip

### Clone the repository

```bash
git clone https://github.com/NourElHoudaBouakline/phishing_detector.git
cd phishing_detector
```

### Create a virtual environment

```bash
python -m venv ml-env
```

Activate it on Windows:

```powershell
.\ml-env\Scripts\Activate.ps1
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the API

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Access the interactive documentation:

```text
http://127.0.0.1:8000/docs
```

## Limitations

### Rule-Based Detector

- Some phishing URLs contain no obvious suspicious characteristics.
- Brand impersonation is not always detected when the brand appears inside the registered domain.
- Legitimate URLs may trigger suspicious rules.
- The rule-based detector has limited recall, especially at the high-risk threshold.
- The rules are based on predefined patterns and cannot recognize every new phishing technique.

### Machine Learning Model

- Performance depends on the dataset used for training and evaluation.
- High test performance does not guarantee generalization to unseen real-world phishing URLs.
- Some legitimate URLs may be incorrectly classified as phishing.
- The model relies on URL-based features and does not inspect webpage content.

### Application

- Phishing URLs may change their structure to bypass detection.
- The system does not guarantee that a URL is safe.
- Detection results should be considered an additional security indicator, not a replacement for user awareness or other security mechanisms.

## Future Improvements

- Improve detection of brand impersonation and lookalike domains.
- Evaluate model generalization using more diverse and recent phishing URLs.
- Improve false-positive handling.
- Expand detection rules.
- Improve the mobile application's user experience.
- Add local analysis history.
- Deploy the backend to a secure production environment.
- Improve evaluation using larger and more representative datasets.

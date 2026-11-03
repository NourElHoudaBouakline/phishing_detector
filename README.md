
# PhishGard

A mobile application for detecting phishing urls, The idea: A Flutter application where the user enters a URL  → the backend analyzes it → an AI/ML model + security rules determine the risk → the app explains why it is suspicious.

#
### Table of versions for the analyzer 

| Version | Mean Phishing | Mean Legit | Phishing Missed | False Alarms |
| :--- | :---: | :---: | :---: | :---: |
| **v1 (8 rules)** | 4.06 | 1.24 | 8 / 16 | 3 / 17 |
| **v2 (8 rules)** | 4.06 | 0.17 | 8 / 16 | 0/ 17 |
| **v3 (10 rules)** |  3.9375 | 0.17 | 7 / 16 | 0/ 17 |
| **v4 (11 rules)** |  3.9375 | 0.17 | 5 / 16 | 0/ 17 |


### Threshold Selection

The thresholds were selected using the validation dataset, which contains 15 phishing URLs and 15 legitimate URLs.

- **T_flag = 2:** The lowest threshold that produces at most one false positive (1 out of 15 legitimate URLs).
- **T_high = 4:** The lowest threshold that produces zero false positives on the validation dataset.

The application uses three risk levels:
- Low: score below 2.
- Medium: score from 2 to below 4.
- High: score of 4 or above.

At T=4, the detector achieves 100% precision on the validation dataset, but its recall is only 13.33%. This indicates that many phishing URLs are missed. This is an important limitation of the current rule-based detector.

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
- Result: At T=4, validation TP decreased from 2 to 0, and recall decreased from 13.33% to 0%.
- Decision: Restore the original weight.

**Conclusion:** Neither adjustment demonstrated an improvement on the validation dataset. The 

**Tuning was stopped after two rounds to avoid overfitting to the small validation set**


## Final weight
| Rule name | Weight | kind |
| :--- | :---: | :---: |
 rule_url_length | 5 | weak |
     |rule_many_hyphens |  5 |  weak | 
    |rule_subdomain_depth | 4 |  weak | 
    |rule_digits | 4 |  weak | 
    |rule_ip_adresse | 7 |  strong | 
    |rule_has_at_symbol | 7 |  strong | 
    |rule_no_http | 3 |  weak  | 
    |rule_key_words | 4 |  weak | 
    |rule_brand_placement | 9 | strong | 
    |rule_brand_lookalike | 9 | strong | 
    |rule_suspicious__tld | 3 | weak

## Test results (rules-v1, held-out test set: 15 phishing + 17 legit URLs)

Thresholds were defined in this README before the test run (commit `<hash>`): flagged = score ≥ 2, high risk = score ≥ 4. The test set was evaluated once.

| Decision | Threshold | TP | FN | FP | TN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|
| Flagged (medium or high) | ≥ 2 | 11 | 4 | 2 | 15 | 0.85 | 0.73 | 0.79 |
| High risk | ≥ 4 | 4 | 11 | 1 | 16 | 0.80 | 0.27 | 0.40 |

On validation, T = 4 gave 100% precision; on test it dropped to 80%, the usual gap between tuned and unseen data. With 15 phishing URLs, one URL equals 6.7 points of recall, so these numbers are indicative only. Flagging at ≥ 2 reaches 73% recall mostly through low-confidence signals.

## Limitations (missed phishing URLs, score 0)

| URL pattern | Why the rules miss it |
|---|---|
| `roblox.et/...` | Name equals a brand; the suffix is not checked |
| `apple-casereport.com` | Brand inside a hyphenated registered domain |
| `tckan.org` | No visible signal in the address |
| `convex-porcupine-739838.framer.app` | Free hosting platform; digits in the subdomain not examined |
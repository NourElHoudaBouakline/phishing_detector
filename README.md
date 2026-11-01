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

**Conclusion:** Neither adjustment demonstrated an improvement on the validation dataset. The original weights were retained.
**Stop at two rounds to avoid overfitting**
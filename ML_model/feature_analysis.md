# Feature Analysis
#
## Selected features:
#
## 1. URL-based features
URLLength, DomainLength, IsDomainIP, TLDLength, NoOfSubDomain, HasObfuscation, NoOfObfuscatedChar, ObfuscationRatio, NoOfLettersInURL, LetterRatioInURL, NoOfDegitsInURL, DegitRatioInURL, NoOfEqualsInURL, NoOfQMarkInURL, NoOfAmpersandInURL, NoOfOtherSpecialCharsInURL, SpacialCharRatioInURL, IsHTTPS,TLD
#
## Excluded features
#
## 2. HTML-based features (for that version the model cannot work with it )
LineOfCode, LargestLineLength, HasTitle, Title, DomainTitleMatchScore, URLTitleMatchScore, HasFavicon, Robots, IsResponsive, NoOfURLRedirect, NoOfSelfRedirect, HasDescription, NoOfPopup, NoOfiFrame, HasExternalFormSubmit, HasSocialNet, HasSubmitButton, HasHiddenFields, HasPasswordField, HasCopyrightInfo, NoOfImage, NoOfCSS, NoOfJS, NoOfSelfRef, NoOfEmptyRef, NoOfExternalRef

## 3. Metadata 

- Domain: retain for domain-level analysis and dataset splitting.
- URL: retain for feature extraction and traceability.

## 4. Excluded columns

- FILENAME: dataset metadata, not a model input.
- HTML-based features: excluded because the model will receive only a URL.
- label: target variable, not an input feature.

## HTTPS Feature Bias Analysis
- IsHTTPS accounts for 40.12% of Random Forest feature importance.

- All HTTP URLs in train, validation and test are phishing.

- Removing IsHTTPS decreases Random Forest phishing recall from 99.30% to 99.24%.

-This indicates a dataset limitation and a potential source of optimistic performance.

- IsHTTPS is retained for the current experiments, with the limitation explicitly acknowledged.
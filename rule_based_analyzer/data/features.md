**Total URL length |** weight:5 |reason:"Phishing URLs often hide things in long strings (length<80)."

**Number of hyphens in the domain** **|** weight:6 |reason:"Multiple hyphens(>1) can indicate deceptive naming,"

**Number of dots / subdomain depth** **|** weight:6 |reason:" Many subdomains(>=3) often means someone is faking a trusted name."

**Contains digits in the domain** **|** weight:4 |reason:"Too many legit domains have digits, it only can fire up if it is a typosquatting (>2)."

**Uses an IP address instead of a domain** **|** weight:8|reason:"direct IP access can be suspicious."

**Contains @** **|** weight:8 |reason:"Very rare in legit URLs"

**Not using HTTPS** **|** weight:3 |reason:"Phishing sites can use HTTPS but still a http site is suspicious"

**Suspicious keywords** **|** weight:6 |reason:"It can idicate phishing but it appears on legitimate sites(like secure/bank ...)"

**A known brand name appearing in the subdomain or path** **|** weight:9 |reason:"It is misleading for users when they see a trusted brand name in the url"

**Randomness (entropy) of the domain name** **|** weight:4|reason:"Randomness is suspicious for trusted websites but it is unreliable on short names"

**Lookalike brand** **|** weight:9 |reason:"like netflx, paypa1"




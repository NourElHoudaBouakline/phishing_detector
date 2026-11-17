from rule_based_analyzer_baseline.features import extract_url_features

urls = [
    "https://hotmail.com-desenrolabrasil481475208@176.189.202.64.host.secureserver.net/desenrola/",
    "https://netflx.renewal-myaccount.com/index.php",
    "http://175.165.86.250:47877/i",
]
keys = ["has_at_symbol", "subdomain_depth", "brand_lookalike", "hyphen_count", "is_ip", "not_https"]
for u in urls:
    f = extract_url_features(u)
    print(u)
    print({k: f[k] for k in keys})
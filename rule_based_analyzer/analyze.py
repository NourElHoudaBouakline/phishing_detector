from urllib.parse import urlparse,urlsplit
import tldextract
import ipaddress
# the re library stands for regular expression (it treats not the exact text but a generic form of it check the use u will understand)
import re

def rule_url_length(url):
    hostname=urlparse(url).hostname
    if (len(hostname)>=80):
        return "the Url length is too long from the standard URLs"
    return None

def rule_many_hyphens(url):
    domain = tldextract.extract(url).domain    
    hyphens = domain.count("-")
    if hyphens >= 2:
        return f"The domain name '{domain}' contains {hyphens} hyphens."
    return None

def rule_subdomain_depth(url):
    subdomain = tldextract.extract(url).subdomain
    if not subdomain:
        return None
    
    # Split the subdomain string into a list of segments by dots (.)
    parts = subdomain.split(".")
    
    # Count parts, skipping 'www' since it's standard and harmless
    parts_count = 0
    for part in parts:
        if part == "www":
            continue
        parts_count += 1
        
    if parts_count >= 3:
         return "The subdomain is too deep"
    return None

def rule_digits(url):
     domain = tldextract.extract(url).domain 
     digit_count = sum(c.isdigit() for c in domain)
     if digit_count > 2:
        return "The domain contains too many digits"
     return None

def rule_ip_adresse(url):
    hostname=urlparse(url).hostname
    if not hostname:
        return None
    # we use try not if because ipaddress.ip_address don't return true or false it either cruches or succeed
    try:
        # Check if the hostname is a valid IPv4 or IPv6 address
        ipaddress.ip_address(hostname)
        return "The URL uses a raw IP address instead of a domain name"
    except ValueError:
        # If it raises a ValueError, it's a standard domain name, not an IP
        return None
def rule_has_at_symbol(url):
    netloc = urlparse(url).netloc          
    if "@" in netloc:
        return "The address contains an @ symbol, so the real site is the part after it."
    return None

def rule_no_http(url):
    scheme=urlparse(url).scheme
    if(scheme!="https"):
        return "The site doesn't use https scheme"
    return None


def rule_key_words(url):
    suspicious_keywords = {
    # English
    "login", "signin", "verify", "secure", "update", "account", "confirm",
    "banking", "wallet", "payment", "billing", "invoice", "checkout", "security",
    # French
    "livraison", "commande", "remboursement", "contestation", 
    "confirmation", "compte", "essai", "enregistrement"
}
    subdomain=tldextract.extract(url).subdomain.lower()
    domain=tldextract.extract(url).domain.lower()
    path = urlsplit(url).path.lower()
    combined_text = f"{subdomain} {domain} {path}".lower()
    #r: Stands for "raw string" tells python to treat the text as it is
    #this line break the text into clean alphabetical words or parts
    parts = re.findall(r'[a-z]+', combined_text)
    for part in parts:
        if (part in suspicious_keywords ):
            return f"the word {part} is suspicious"
    return None



# Each rule is paired with its weight
RULES = [
    (rule_url_length,5, "weak"),
    (rule_has_at_symbol, 8, "strong"),
    (rule_subdomain_depth,6, "strong"),
    (rule_digits,4, "weak"),
    (rule_many_hyphens, 6, "strong"),
    (rule_ip_adresse,8, "strong"),
    (rule_no_http,3, "weak" ),
    (rule_key_words,6, "strong"),
]


def check_url(url):
    url = url.strip()
    score = 0
    reasons = []
    domain_suffix=tldextract.extract(url).domain+"." + tldextract.extract(url).suffix
    trusted_domain=(domain_suffix in ["google.com","amazonaws.com","facebook.com","googleapis.com","azure.com","office.com","microsoftonline.com","cloudfront.net","whatsapp.net","x.com","bing.com","netflix.com","icloud.com","skype.com","yahoo.com","zoom.us","spotify.com","reddit.com","wordpress.com","mozilla.org","roblox.com","tiktokcdn.com","tiktok.com","adobe.com","dns-parking.com","paypal.com","telegram.org","samsungcloud.com"])
    for rule, weight,kind in RULES:
        if trusted_domain and kind == "weak": 
            break
        reason = rule(url)
        if reason:
                score += weight
                reasons.append(reason)

    return {"url": url, "score": min(score, 100), "reasons": reasons}
#the first if is for  when FastAPI runs my code(analyzer.py) the wrapped code will not run (it is just for test)
if __name__ == "__main__":
    with open("rule_based_analyzer/data/debug.txt", "r",encoding="UTF-8") as f:
        for line in f:
            url=line.strip()
            if not url:
                continue
            print(check_url(url))
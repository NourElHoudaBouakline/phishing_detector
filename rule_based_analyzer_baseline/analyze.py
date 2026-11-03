from urllib.parse import urlparse,urlsplit
import tldextract
import ipaddress
# the re library stands for regular expression (it treats not the exact text but a generic form of it check the use u will understand)
import re
from .normalize_urls import (
    normalize_url,
    InvalidURLError,
)

def rule_url_length(url):
    hostname=urlparse(url).hostname
    if not hostname:
        return None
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

#get the brands names
with open("rule_based_analyzer_baseline/data/brands.txt", "r",encoding="UTF-8") as f:
     BRANDS = [line.strip().lower() for line in f if line.strip()]
#The Levenshtein Distance function: This function calculates how many edits are needed to change one word into another(calculte the diffrence between two words)
def levenshtein_distance(w1, w2):
    rows=len(w1)+1
    cols=len(w2)+1
    #3malt matrice cells mte3ha =0 matrice rows*cols
    table=[[0] *cols for _ in range (rows)]
    for i in range (rows):
        table[i][0]=i
    for i in range (cols):
            table[0][i]=i
    for i in range(1,rows):
        for j in range(1,cols):
            m=min(table[i][j-1],table[i-1][j-1],table[i-1][j])
            if(w1[i-1]==w2[j-1]):
                table[i][j]=table[i-1][j-1]
            else :
                table[i][j]=m+1
    #the bottom right cell is the final distance score (what acutally matters) we return it
    return table[-1][-1]

#Threshold = the maximum allowed distance for a brand to be considered a possible lookalike.
#those threshold are not tested yet 
def threshold(brand):
    return 2 if len(brand) >= 8 else 1

def is_lookalike(word, brand):
    # close to the brand, but not the brand itself
    if len(word) < 5 or word == brand:
        return False
    return levenshtein_distance(word, brand) <= threshold(brand)
#This rule compares the registered domain name with every brand in your list
def rule_brand_lookalike(url):
    domain=tldextract.extract(url).domain.lower()
    for brand in BRANDS:
        condition=is_lookalike(domain,brand)
        if condition:
             return f"the word {domain} is suspicious lookalike brand"
    return None
#This rule checks whether a brand appears in a subdomain or URL path while the registered domain is different.
def rule_brand_placement(url):
    domain=tldextract.extract(url).domain.lower()
    sub_parts = re.findall(r'[a-z]+', tldextract.extract(url).subdomain.lower())
    path_parts = re.findall(r'[a-z]+', urlsplit(url).path.lower())
    if domain in BRANDS:
        return None  # The domain is the brand itself, so no issue.
    # exact brand in the subdomain or path
    for brand in BRANDS:
        if brand in sub_parts or brand in path_parts:
            return f"The brand '{brand}' appears in the subdomain or path, but it is not the real owner of the site."

    # 2) a lookalike of a brand in the subdomain
    for part in sub_parts:
        for brand in BRANDS:
            if is_lookalike(part, brand):
                return f"'{part}' looks like the brand '{brand}' but is not the real site."
    return None
            
#get the suspicious tlds
with open("rule_based_analyzer_baseline/data/suspicious_tlds.txt", "r",encoding="UTF-8") as f:
     TLDS = [line.strip().lower() for line in f if line.strip()]
def rule_suspicious__tld(url):
    suffix=tldextract.extract(url).suffix.lower()
    #the last label only
    tld=suffix.split(".")[-1]
    if tld in TLDS:
             return f"The domain ends in '.{tld}', an extension often used for abusive sites."
    return None
    
            
        
        




# Each rule is paired with its weight and kind
RULES = [
    (rule_url_length,5, "weak"),
     (rule_many_hyphens, 5, "weak"),
    (rule_subdomain_depth,4, "weak"),
    (rule_digits,4, "weak"),
    (rule_ip_adresse,7, "strong"),
    (rule_has_at_symbol,7, "strong"),
    (rule_no_http,3, "weak" ),
    (rule_key_words,4, "weak"),
    (rule_brand_placement,9,"strong"),
    (rule_brand_lookalike,9,"strong"),
    (rule_suspicious__tld,3,"weak")
]


def check_url(url):
    url = normalize_url(url)
    score = 0
    reasons = []
    domain_suffix=tldextract.extract(url).domain+"." + tldextract.extract(url).suffix
    trusted_domain=(domain_suffix in ["google.com","amazonaws.com","facebook.com","googleapis.com","azure.com","office.com","microsoftonline.com","cloudfront.net","whatsapp.net","x.com","bing.com","netflix.com","icloud.com","skype.com","yahoo.com","zoom.us","spotify.com","reddit.com","wordpress.com","mozilla.org","roblox.com","tiktokcdn.com","tiktok.com","adobe.com","dns-parking.com","paypal.com","telegram.org","samsungcloud.com"])
    for rule, weight,kind in RULES:
        if trusted_domain and kind == "weak": 
            continue
        reason = rule(url)
        if reason:
                score += weight
                reasons.append(reason)

    return {"url": url, "score": min(score, 100), "reasons": reasons}
#the first if is for  when FastAPI runs my code(analyzer.py) the wrapped code will not run (it is just for test)
if __name__ == "__main__":
    with open("rule_based_analyzer_baseline/data/debug.txt", "r",encoding="UTF-8") as f:
        for line in f:
            url=line.strip()
            if not url:
                continue
            print(check_url(url))
   

import sys
from analyze import RULES
from normalize_urls import normalize_url

split = sys.argv[1]
high=14
def load_urls(path):
    urls=[]
    with open(path, "r",encoding="UTF-8") as f:
            for l in f:                
                url = normalize_url(l)
                if not url:
                    continue
                urls.append(url)
    return urls

if __name__== "__main__":
    phish=load_urls(f"rule_based_analyzer/data/{split}/phish.txt")
    legit=load_urls(f"rule_based_analyzer/data/{split}/legit.txt")

    for rule, weight, kind in RULES:

        phish_hits = [u for u in phish if rule(u)]
        legit_hits = [u for u in legit if rule(u)]

        print("\nRule:", rule.__name__)
        print("Weight:", weight)

        print("Phishing hits:", len(phish_hits))
        for url in phish_hits:
            print("  -", url)

        print("Legitimate hits:", len(legit_hits))
        for url in legit_hits:
            print("  -", url)
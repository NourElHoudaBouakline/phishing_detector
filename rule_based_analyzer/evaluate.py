from analyze import check_url
high=14
def load_urls(path):
    urls=[]
    with open(path, "r",encoding="UTF-8") as f:
            for line in f:
                url=line.strip()
                if not url:
                    continue
                urls.append(url)
    return urls

def score_file(path):
     results=[]
     for url in load_urls(path):
          result=check_url(url)
          results.append((url,result["score"],result["reasons"]))
     return results

def mean (values):
     s=0
     j=0
     if not values:
          return None
     else:
          for i in values:
               s+=i
               j+=1
     return s/j

if __name__== "__main__":
     phishing=score_file("rule_based_analyzer/data/train/phishing_urls.txt")
     legit=score_file("rule_based_analyzer/data/legit_urls.txt")

     phishing_scores = [score for url, score, reasons in phishing]
     legit_scores = [score for url, score, reasons in legit]

     print("Mean phishing score:", mean(phishing_scores))
     print("Mean legit score:", mean(legit_scores))

     print("\nPhishing URLs with score 0 (misses):")
     for url, score, reasons in phishing:
        if score == 0:
            print("  ", url)

     print("\nLegit URLs with a high score (false alarms):")
     for url, score, reasons in legit:
             if score >=high:
                 print("  ", url)
     

from analyze import check_url
import sys

split = sys.argv[1]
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












def counts(phish_scores, legit_scores, T):
    #TP true positive: The URL is phishing, and the detector catches it. Good
    #number of phishing URLs that are correctly identified as phishing
    tp = sum(1 for s in phish_scores if s >= T)
    #FN: The URL is phishing, but the detector doesn't catch it. Bad
    #number of phishing URLs that are not caught
    fn = len(phish_scores) - tp
    #FP false positive: The URL is legitimate, but the detector flags it as phishing. Bad
    #number of legitimate URLs that are incorrectly flagged as phishing
    fp = sum(1 for s in legit_scores if s >= T)
    #TN: The URL is legitimate, and the detector correctly ignores it. Good
    #number of legit urls that are correctly identified as legitimate
    tn = len(legit_scores) - fp
    return tp, fn, fp, tn

def metrics(tp, fn, fp, tn):
     #number of urls that were flagged as phishing and actually they are phishing out of all the urls that were flagged as phishing
     # how many of the flagged urls are acutally phishing
     precision = tp / (tp + fp) if (tp + fp) else None
     #number of phishing urls that were caught out of all the phishing urls
     # how many of the actual phishing urls were caught
     recall = tp / (tp + fn) if (tp + fn) else None
     #F1 helps us evaluate the balance between precision and recall= harmonic mean of precision and recall
     #because the detector can have high precision but low recall or vice versa
     f1 = (2 * precision * recall / (precision + recall)) if precision and recall else None
     return precision, recall, f1

if __name__== "__main__":
     phishing=score_file(f"rule_based_analyzer/data/{split}/phish.txt")
     legit=score_file(f"rule_based_analyzer/data/{split}/legit.txt")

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
                 
     print("\nThreshold Results")

     for T in [2, 4, 6, 8, 10, 12, 14]:

          tp, fn, fp, tn = counts(phishing_scores, legit_scores, T)

          precision, recall, f1 = metrics(tp, fn, fp, tn)

          print(
               f"T={T} | "
               f"TP={tp} FN={fn} FP={fp} TN={tn} | "
               f"Precision={precision} | "
               f"Recall={recall} | "
               f"F1={f1}"
          )
     

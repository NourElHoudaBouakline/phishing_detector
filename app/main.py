from fastapi import FastAPI, HTTPException
from .schemas import AnalyzeRequest, AnalyzeResponse
from rule_based_analyzer_baseline.analyze import check_url, InvalidURLError


#create an instance of FastAPI
app = FastAPI(title="PhishGuard")
#a decorator to tell the app that this function should be called when a POST request is made to the /analyze
# post is used for creating 
@app.post("/analyze", response_model=AnalyzeResponse)

def analyze(req: AnalyzeRequest):
       try:
           result = check_url(req.url)  
       except InvalidURLError as e:
           raise HTTPException(status_code=400, detail=str(e))
       #the levels are chosen based on the result of the baseline analyzer
       level = "high" if result["score"] >= 4 else "medium" if result["score"] >= 2 else "low"
       #the result is a dictionary containing the url score and reasons 
       return {**result, "level": level}


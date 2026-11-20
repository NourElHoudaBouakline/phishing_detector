from fastapi import FastAPI, HTTPException,Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import AnalyzeRequest, AnalyzeResponse
from rule_based_analyzer_baseline.analyze import check_url, InvalidURLError
from ML_model.src.custom.ml_predictor import predict_url
#the api does not expose internal errors 
import logging
from fastapi.responses import JSONResponse
logger = logging.getLogger(__name__)

#create an instance of FastAPI
app = FastAPI(title="PhishGuard")
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unexpected API error")

    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )
    
# used to limit the requested to avoid DOS
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)
#CORS controls which frontend origins (web applications running in a browser) are allowed to access my API
#http://localhost:5500 is just an exemple after the frontend dev and dep i will change it
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

#a decorator to tell the app that this function should be called when a POST request is made to the /analyze
# post is used for creating 
@app.post("/analyze", response_model=AnalyzeResponse)
@limiter.limit("10/minute")
def analyze(request: Request,req: AnalyzeRequest):
    
    # ======= Rule-based analysis =========
       try:
           result = check_url(req.url)  
       except InvalidURLError as e:
           raise HTTPException(status_code=400, detail=str(e))
       #the levels are chosen based on the result of the baseline analyzer
       level = "high" if result["score"] >= 4 else "medium" if result["score"] >= 2 else "low"
      
    # ========== ML analysis ==========
       try:
               ml_result = predict_url(req.url)
       except ValueError as e:
               raise HTTPException(status_code=400, detail=str(e))
       
   # =========== Combined risk assessment  ==========
       ml_is_phishing = ml_result["is_phishing"]
       rules_detect_suspicion = level in ("medium", "high")
       if ml_is_phishing and rules_detect_suspicion:
            risk_level = "high"
            agreement = "both"

       elif ml_is_phishing:
            risk_level = "medium"
            agreement = "ml_only"

       elif rules_detect_suspicion:
            risk_level = "medium"
            agreement = "rules_only"

       else:
            risk_level = "low"
            agreement = "none"
       
       return {
        **result,
        "level": level,
        **ml_result,
        "risk_level": risk_level,
        "agreement": agreement,
    }
       
#simple check for the health
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "api": "PhishGuard",
        "model": "loaded"
    }

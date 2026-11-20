# Describes the shape of the data (what a request must look like)

# We use pydantic to validate the data that is sent to the API
#Field help us to add validation constraints
from pydantic import BaseModel, Field

# create a schema for the request creation request
class AnalyzeRequest(BaseModel):
    url: str = Field(min_length=1,max_length=2048)
    

class AnalyzeResponse(BaseModel):
    
    #url : identifies the analyzed URL
    url: str
    #score: Represents the phishing score
    score: int
    #level: indicates low,medium and high risk
    level: str
    # reasons:explains why the score was assigned
    reasons: list[str]
    
    # ML model results
    prediction: str
    #phishing probability
    probability: float
    threshold: float
    model_name: str
    model_version: str
    #the final interpreted risk (low, medium, high)
    risk_level: str
    #how the two detectors relate (both, ml_only, rules_only, none)
    agreement: str
   
    

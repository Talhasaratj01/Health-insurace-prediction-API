from fastapi import FastAPI
from pydantic import BaseModel, Field
from enum import Enum

app = FastAPI()

class Gender(str, Enum):
    male = "male"
    female = "female"
    other = "other"

class Smoker(str, Enum):
    yes = "yes"
    no = "no"

class Conditions(str, Enum):
    none = "none"
    diabetes = "diabetes"
    hypertension = "hypertension"
    heart = "heart"
    multiple = "multiple"

class Exercise(str, Enum):
    never = "never"
    rarely = "rarely"
    weekly = "weekly"
    daily = "daily"

class OccupationRisk(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"

class InsuranceRequest(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    age: int = Field(ge=18, le=80)
    gender: Gender
    height_cm: float = Field(ge=100, le=250)
    weight_kg: float = Field(ge=30, le=200)
    smoker: Smoker
    conditions: Conditions = Conditions.none
    coverage_amount: int = Field(ge=500000, le=5000000)
    dependents: int = Field(ge=0, le=10, default=0)
    exercise: Exercise = Exercise.weekly
    occupation_risk: OccupationRisk = OccupationRisk.low

class InsuranceResponse(BaseModel):
    name: str
    bmi: float
    risk_score: int
    monthly_premium: int
    annual_premium: int
    risk_level: str

@app.post("/predict-premium", response_model=InsuranceResponse)
def predict_premium(data: InsuranceRequest):
    
    # 1. BMI calculate 
    bmi = data.weight_kg / ((data.height_cm / 100) ** 2)

    # 2. Risk score calculate 
    risk = 0

    # Age risk
    if data.age < 30:    risk += 0
    elif data.age < 45:  risk += 10
    elif data.age < 60:  risk += 25
    else:                risk += 40

    # BMI risk
    if bmi < 18.5:       risk += 10
    elif bmi < 25:       risk += 0
    elif bmi < 30:       risk += 15
    else:                risk += 30

    # Smoker risk
    if data.smoker == Smoker.yes:
        risk += 35

    # Conditions risk
    conditions_risk = {
        Conditions.none: 0,
        Conditions.diabetes: 20,
        Conditions.hypertension: 15,
        Conditions.heart: 30,
        Conditions.multiple: 45
    }
    risk += conditions_risk[data.conditions]

    # Exercise risk 
    exercise_risk = {
        Exercise.daily: -10,
        Exercise.weekly: -5,
        Exercise.rarely: 0,
        Exercise.never: 10
    }
    risk += exercise_risk[data.exercise]

    # Occupation risk
    occupation_risk = {
        OccupationRisk.low: 0,
        OccupationRisk.medium: 10,
        OccupationRisk.high: 25
    }
    risk += occupation_risk[data.occupation_risk]

    risk = max(0, risk)  # negative na ho

    # 3. Risk level determine 
    if risk < 30:       risk_level = "low"
    elif risk < 60:     risk_level = "medium"
    else:               risk_level = "high"

    # 4. Premium calculate 
    base = data.coverage_amount * 0.002
    risk_multiplier = 1 + (risk / 100)
    dep_multiplier = 1 + (data.dependents * 0.12)

    annual_premium = int(base * risk_multiplier * dep_multiplier)
    monthly_premium = int(annual_premium / 12)

    return InsuranceResponse(
        name=data.name,
        bmi=round(bmi, 1),
        risk_score=risk,
        monthly_premium=monthly_premium,
        annual_premium=annual_premium,
        risk_level=risk_level
    )
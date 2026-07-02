from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from backend.database import engine, get_db, Base
from backend.models import PolicyApplication, Claim
from backend.schemas import (
    ApplicationCreate, ApplicationResponse,
    PolicySelect, ClaimCreate, ClaimResponse
)
import uuid

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Insurance System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_available_policies(coverage_type: str, addon_rent_a_car: str):
    policies = []
    if coverage_type == "Full":
        policies = [
            {"id": 1, "name": "Premium Full Cover", "price": 2500, "features": ["Accident cover", "Theft cover", "Fire cover", "Natural disaster"]},
            {"id": 2, "name": "Standard Full Cover", "price": 1800, "features": ["Accident cover", "Theft cover", "Fire cover"]},
        ]
    else:
        policies = [
            {"id": 3, "name": "Basic Third Party", "price": 800, "features": ["Third party liability", "Legal cover"]},
            {"id": 4, "name": "Enhanced Third Party", "price": 1200, "features": ["Third party liability", "Legal cover", "Passenger cover"]},
        ]
    if addon_rent_a_car and addon_rent_a_car.lower() == "yes":
        for p in policies:
            p["features"].append("Rent a car")
            p["price"] += 200
    return policies

@app.post("/applications", response_model=ApplicationResponse)
def create_application(data: ApplicationCreate, db: Session = Depends(get_db)):
    dump = data.model_dump()
    coverage = dump.get("coverage_type", "")
    if "full" in coverage.lower():
        dump["coverage_type"] = "Full"
    else:
        dump["coverage_type"] = "Third Party"
    addon = dump.get("addon_rent_a_car", "no")
    if addon and "yes" in addon.lower():
        dump["addon_rent_a_car"] = "yes"
    else:
        dump["addon_rent_a_car"] = "no"
    application = PolicyApplication(**dump)
    db.add(application)
    db.commit()
    db.refresh(application)
    return application

@app.get("/applications/{app_id}/policies")
def list_policies(app_id: int, db: Session = Depends(get_db)):
    application = db.query(PolicyApplication).filter(PolicyApplication.id == app_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    policies = get_available_policies(application.coverage_type, application.addon_rent_a_car)
    return {"application_id": app_id, "available_policies": policies}

@app.post("/applications/{app_id}/select-policy", response_model=ApplicationResponse)
def select_policy(app_id: int, data: PolicySelect, db: Session = Depends(get_db)):
    application = db.query(PolicyApplication).filter(PolicyApplication.id == app_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    application.selected_policy = data.selected_policy
    db.commit()
    db.refresh(application)
    return application

@app.post("/applications/{app_id}/confirm", response_model=ApplicationResponse)
def confirm_application(app_id: int, db: Session = Depends(get_db)):
    application = db.query(PolicyApplication).filter(PolicyApplication.id == app_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    if not application.selected_policy:
        raise HTTPException(status_code=400, detail="No policy selected yet")
    application.policy_number = "POL-" + str(uuid.uuid4())[:8].upper()
    application.status = "submitted"
    db.commit()
    db.refresh(application)
    return application

@app.post("/claims", response_model=ClaimResponse)
def create_claim(data: ClaimCreate, db: Session = Depends(get_db)):
    application = db.query(PolicyApplication).filter(
        PolicyApplication.policy_number == data.policy_number,
        PolicyApplication.status == "submitted"
    ).first()
    if not application:
        raise HTTPException(status_code=404, detail="Policy number not found or not active")
    claim = Claim(**data.model_dump())
    db.add(claim)
    db.commit()
    db.refresh(claim)
    return claim

@app.post("/claims/{claim_id}/confirm", response_model=ClaimResponse)
def confirm_claim(claim_id: int, db: Session = Depends(get_db)):
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    claim.claim_number = "CLM-" + str(uuid.uuid4())[:8].upper()
    claim.status = "Submitted"
    db.commit()
    db.refresh(claim)
    return claim

@app.get("/claims/by-number/{claim_number}")
def get_claim_by_number(claim_number: str, db: Session = Depends(get_db)):
    claim = db.query(Claim).filter(Claim.claim_number == claim_number).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    return {
        "claim_id": claim.id,
        "claim_number": claim.claim_number,
        "policy_number": claim.policy_number,
        "status": claim.status,
        "accident_location": claim.accident_location,
        "accident_time": claim.accident_time,
        "accident_description": claim.accident_description
    }

@app.get("/claims/{claim_id}/status")
def check_claim_status(claim_id: int, db: Session = Depends(get_db)):
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    return {
        "claim_number": claim.claim_number,
        "status": claim.status
    }
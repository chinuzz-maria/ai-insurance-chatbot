from pydantic import BaseModel
from typing import Optional

# --- Policy Application Schemas ---

class ApplicationCreate(BaseModel):
    customer_name: str
    customer_phone: str
    customer_email: str
    customer_address: str
    vehicle_make: str
    vehicle_model: str
    vehicle_year: int
    vehicle_mileage: float
    vehicle_vin: str
    coverage_type: str  # "Full" or "Third Party"
    addon_rent_a_car: Optional[str] = "no"

class PolicySelect(BaseModel):
    selected_policy: str

class ApplicationResponse(BaseModel):
    id: int
    customer_name: str
    vehicle_make: str
    vehicle_model: str
    coverage_type: str
    selected_policy: Optional[str]
    policy_number: Optional[str]
    status: str

    model_config = {"from_attributes": True}

# --- Claim Schemas ---

class ClaimCreate(BaseModel):
    policy_number: str
    accident_location: str
    accident_time: str
    accident_description: str

class ClaimResponse(BaseModel):
    id: int
    policy_number: str
    accident_location: str
    accident_time: str
    accident_description: str
    claim_number: Optional[str]
    status: str

    model_config = {"from_attributes": True}
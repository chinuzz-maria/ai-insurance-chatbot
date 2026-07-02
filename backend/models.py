from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from backend.database import Base
import uuid

class PolicyApplication(Base):
    __tablename__ = "policy_applications"

    id = Column(Integer, primary_key=True, index=True)
    # Customer details
    customer_name = Column(String)
    customer_phone = Column(String)
    customer_email = Column(String)
    customer_address = Column(String)
    # Vehicle details
    vehicle_make = Column(String)
    vehicle_model = Column(String)
    vehicle_year = Column(Integer)
    vehicle_mileage = Column(Float)
    vehicle_vin = Column(String)
    # Coverage
    coverage_type = Column(String)  # Full or Third Party
    addon_rent_a_car = Column(String, default="no")
    # Policy
    selected_policy = Column(String, nullable=True)
    policy_number = Column(String, nullable=True)
    status = Column(String, default="draft")  # draft, submitted
    created_at = Column(DateTime, server_default=func.now())

class Claim(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)
    policy_number = Column(String)
    accident_location = Column(String)
    accident_time = Column(String)
    accident_description = Column(String)
    claim_number = Column(String, nullable=True)
    status = Column(String, default="Submitted")  # Submitted, Approved, Declined, Completed
    created_at = Column(DateTime, server_default=func.now())
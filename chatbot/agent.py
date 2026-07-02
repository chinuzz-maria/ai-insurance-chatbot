from langchain_mistralai import ChatMistralAI
from langchain.tools import tool
from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv
import requests
import os

load_dotenv()

BACKEND_URL = "http://127.0.0.1:8000"

llm = ChatMistralAI(
    model="mistral-small-latest",
    api_key=os.getenv("MISTRAL_API_KEY")
)

@tool
def create_application(
    customer_name: str, customer_phone: str, customer_email: str,
    customer_address: str, vehicle_make: str, vehicle_model: str,
    vehicle_year: int, vehicle_mileage: float, vehicle_vin: str,
    coverage_type: str, addon_rent_a_car: str = "no"
) -> str:
    """Create a new insurance application with customer and vehicle details."""
    response = requests.post(f"{BACKEND_URL}/applications", json={
        "customer_name": customer_name,
        "customer_phone": customer_phone,
        "customer_email": customer_email,
        "customer_address": customer_address,
        "vehicle_make": vehicle_make,
        "vehicle_model": vehicle_model,
        "vehicle_year": vehicle_year,
        "vehicle_mileage": vehicle_mileage,
        "vehicle_vin": vehicle_vin,
        "coverage_type": coverage_type,
        "addon_rent_a_car": addon_rent_a_car
    })
    return str(response.json())

@tool
def get_available_policies(application_id: int) -> str:
    """Get list of available policies for an application."""
    response = requests.get(f"{BACKEND_URL}/applications/{application_id}/policies")
    return str(response.json())

@tool
def select_policy(application_id: int, selected_policy: str) -> str:
    """Select a policy for an application."""
    response = requests.post(
        f"{BACKEND_URL}/applications/{application_id}/select-policy",
        json={"selected_policy": selected_policy}
    )
    return str(response.json())

@tool
def confirm_application(application_id: int) -> str:
    """Confirm the application and generate a policy number."""
    response = requests.post(f"{BACKEND_URL}/applications/{application_id}/confirm")
    return str(response.json())

@tool
def submit_claim(
    policy_number: str, accident_location: str,
    accident_time: str, accident_description: str
) -> str:
    """Submit a new insurance claim."""
    response = requests.post(f"{BACKEND_URL}/claims", json={
        "policy_number": policy_number,
        "accident_location": accident_location,
        "accident_time": accident_time,
        "accident_description": accident_description
    })
    return str(response.json())

@tool
def confirm_claim(claim_id: int) -> str:
    """Confirm a claim and generate a claim number."""
    response = requests.post(f"{BACKEND_URL}/claims/{claim_id}/confirm")
    return str(response.json())

@tool
def check_claim_status(claim_id: int) -> str:
    """Check the status of a claim by claim ID."""
    response = requests.get(f"{BACKEND_URL}/claims/{claim_id}/status")
    return str(response.json())

tools = [
    create_application,
    get_available_policies,
    select_policy,
    confirm_application,
    submit_claim,
    confirm_claim,
    check_claim_status
]

SYSTEM_PROMPT = """You are a friendly and helpful insurance assistant for an AI vehicle insurance company.
Your job is to help customers:
1. Apply for vehicle insurance policies
2. Submit insurance claims
3. Check claim status

Always be warm, conversational and professional. Guide customers step by step.
When applying for insurance, collect ALL required information before creating the application:
- Customer: name, phone, email, address
- Vehicle: make, model, year, mileage, VIN
- Coverage type: Full or Third Party
- Addon: rent a car (yes/no)

Always confirm details with the customer before submitting anything.
When a policy number or claim number is generated, clearly highlight it to the customer."""

agent = create_react_agent(llm, tools, prompt=SYSTEM_PROMPT)

def chat(message: str, history: list) -> str:
    messages = history + [{"role": "user", "content": message}]
    response = agent.invoke({"messages": messages})
    return response["messages"][-1].content
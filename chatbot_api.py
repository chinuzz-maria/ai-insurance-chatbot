from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from chatbot.agent import chat
from langchain_core.messages import HumanMessage, AIMessage
import re

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    history: list

def extract_widgets(response: str, message: str) -> list:
    widgets = []
    response_lower = response.lower()

    policy_keywords = [
        "premium full cover", "standard full cover",
        "basic third party", "enhanced third party",
        "available policies", "following policies",
        "found two available", "found the following",
        "here are your", "here are the available",
        "two available policies", "available for your"
    ]

    block_keywords = [
        "you've selected", "you have selected",
        "confirmed", "pol-"
    ]

    show_policy_widget = (
        any(keyword in response_lower for keyword in policy_keywords) and
        not any(block in response_lower for block in block_keywords)
    )

    if show_policy_widget:
        app_id_match = re.search(r"(?:application|app)[_\s-]?(?:id)?[:\s#]+(\d+)", response, re.IGNORECASE)
        app_id = int(app_id_match.group(1)) if app_id_match else 1

        policies = []

        if "premium full" in response_lower:
            price = 2700 if "rent a car" in response_lower else 2500
            features = ["Accident cover", "Theft cover", "Fire cover", "Natural disaster"]
            if "rent a car" in response_lower:
                features.append("Rent a car")
            policies.append({
                "name": "Premium Full Cover",
                "price": price,
                "features": features
            })

        if "standard full" in response_lower:
            price = 2000 if "rent a car" in response_lower else 1800
            features = ["Accident cover", "Theft cover", "Fire cover"]
            if "rent a car" in response_lower:
                features.append("Rent a car")
            policies.append({
                "name": "Standard Full Cover",
                "price": price,
                "features": features
            })

        if "basic third" in response_lower:
            price = 1000 if "rent a car" in response_lower else 800
            features = ["Third party liability", "Legal cover"]
            if "rent a car" in response_lower:
                features.append("Rent a car")
            policies.append({
                "name": "Basic Third Party",
                "price": price,
                "features": features
            })

        if "enhanced third" in response_lower:
            price = 1400 if "rent a car" in response_lower else 1200
            features = ["Third party liability", "Legal cover", "Passenger cover"]
            if "rent a car" in response_lower:
                features.append("Rent a car")
            policies.append({
                "name": "Enhanced Third Party",
                "price": price,
                "features": features
            })

        if not policies:
            policies = [
                {"name": "Premium Full Cover", "price": 2500, "features": ["Accident cover", "Theft cover", "Fire cover", "Natural disaster"]},
                {"name": "Standard Full Cover", "price": 1800, "features": ["Accident cover", "Theft cover", "Fire cover"]},
                {"name": "Basic Third Party", "price": 800, "features": ["Third party liability", "Legal cover"]},
                {"name": "Enhanced Third Party", "price": 1200, "features": ["Third party liability", "Legal cover", "Passenger cover"]}
            ]

        widgets.append({
            "widget_type": "POLICY_LIST",
            "application_id": app_id,
            "policies": policies
        })

    if "pol-" in response_lower:
        pol_match = re.search(r"POL-[A-Z0-9]+", response)
        if pol_match:
            widgets.append({
                "widget_type": "POLICY_CONFIRMED",
                "policy_number": pol_match.group(0),
                "customer_name": "",
                "vehicle": "",
                "coverage": "",
                "selected_policy": ""
            })

    if "clm-" in response_lower:
        clm_match = re.search(r"CLM-[A-Z0-9]+", response)
        pol_match = re.search(r"POL-[A-Z0-9]+", response)
        if clm_match:
            widgets.append({
                "widget_type": "CLAIM_CONFIRMED",
                "claim_number": clm_match.group(0),
                "policy_number": pol_match.group(0) if pol_match else "",
                "accident_location": "",
                "accident_time": "",
                "status": "Submitted"
            })

    status_words = ["submitted", "approved", "declined", "completed"]
    if any(s in response_lower for s in status_words) and "claim" in message.lower():
        clm_match = re.search(r"CLM-[A-Z0-9]+", response)
        pol_match = re.search(r"POL-[A-Z0-9]+", response)
        status_match = re.search(r"\b(Submitted|Approved|Declined|Completed)\b", response)
        if clm_match:
            widgets.append({
                "widget_type": "CLAIM_STATUS",
                "claim_number": clm_match.group(0) if clm_match else "",
                "policy_number": pol_match.group(0) if pol_match else "",
                "status": status_match.group(0) if status_match else "Submitted",
                "accident_location": "",
                "accident_time": ""
            })

    return widgets

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    history = []
    for msg in request.history:
        if msg["role"] == "human":
            history.append(HumanMessage(content=msg["content"]))
        else:
            history.append(AIMessage(content=msg["content"]))

    response = chat(request.message, history)
    widgets = extract_widgets(response, request.message)

    print(f"\n--- RESPONSE ---\n{response}")
    print(f"--- WIDGETS ---\n{widgets}\n")

    return {"response": response, "widgets": widgets}

app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
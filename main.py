from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict
import requests
import uuid

# -------------------------------------------------------
# FastAPI Application Initialization
# -------------------------------------------------------
# Defines API metadata visible in Swagger documentation
app = FastAPI(
    title="Coffee Order API",
    description="RESTful coffee shop order management system for Trio Challenge",
    version="1.0.0"
)

# -------------------------------------------------------
# MENU DATA (Static Catalog)
# -------------------------------------------------------
# In a production system this would come from a database.
# For this challenge we use an in-memory structure.

MENU = {
    "Latte": {
        "base_price": 4.0,
        "variations": {
            "Pumpkin Spice": 0.5,
            "Vanilla": 0.3,
            "Hazelnut": 0.4
        }
    },
    "Espresso": {
        "base_price": 2.5,
        "variations": {
            "Single Shot": 0.0,
            "Double Shot": 1.0
        }
    },
    "Macchiato": {
        "base_price": 4.0,
        "variations": {
            "Caramel": 0.5,
            "Vanilla": 0.3
        }
    },
    "Iced Coffee": {
        "base_price": 3.5,
        "variations": {
            "Regular": 0.0,
            "Sweetened": 0.3,
            "Extra Ice": 0.2
        }
    },
    "Donuts": {
        "base_price": 2.0,
        "variations": {
            "Glazed": 0.0,
            "Jelly": 0.3,
            "Boston Cream": 0.5
        }
    }
}

# -------------------------------------------------------
# IN-MEMORY DATABASE
# -------------------------------------------------------
# Stores created orders during runtime.
# NOTE: In production this would be replaced with
# PostgreSQL / MongoDB / Redis etc.

ORDERS_DB: Dict[str, dict] = {}

# -------------------------------------------------------
# REQUEST MODELS (Validation Layer)
# -------------------------------------------------------

# Represents a single ordered item
class OrderItem(BaseModel):
    product: str
    variation: str


# Represents the request body for creating an order
class OrderRequest(BaseModel):
    items: List[OrderItem]


# Represents status update request
class StatusUpdate(BaseModel):
    status: str


# -------------------------------------------------------
# BUSINESS LOGIC
# -------------------------------------------------------

def calculate_total(items: List[OrderItem]) -> float:
    """
    Calculates total order price based on:
    base price + variation price.

    Performs validation to ensure:
    - product exists
    - variation is valid
    """

    total = 0.0

    for item in items:

        # Validate product
        if item.product not in MENU:
            raise HTTPException(status_code=400, detail="Invalid product")

        product_data = MENU[item.product]

        # Validate variation
        if item.variation not in product_data["variations"]:
            raise HTTPException(status_code=400, detail="Invalid variation")

        base_price = product_data["base_price"]
        variation_price = product_data["variations"][item.variation]

        total += base_price + variation_price

    return round(total, 2)


def process_payment(amount: float):
    """
    Calls external payment service required by Trio challenge.
    Order is created ONLY if payment succeeds.
    """

    url = "https://challenge.trio.dev/api/v1/payment"

    response = requests.post(url, json={"value": amount})

    # Required by challenge:
    # print payment response to terminal
    print("Payment Service Response:", response.text)

    if response.status_code != 200:
        raise HTTPException(status_code=400, detail="Payment request failed")

    data = response.json()

    # Validate payment success flag
    if not data.get("success"):
        raise HTTPException(
            status_code=400,
            detail=data.get("error", "Payment declined")
        )

    return data


# -------------------------------------------------------
# API ROUTES
# -------------------------------------------------------

@app.get("/")
def home():
    """
    Health check endpoint.
    Used to confirm API is running.
    """
    return {"message": "API working"}


@app.get("/menu")
def get_menu():
    """
    Returns full product catalog with pricing.
    """
    return MENU


@app.post("/orders")
def create_order(order: OrderRequest):
    """
    Creates a new order.

    Steps:
    1. Validate items
    2. Calculate total price
    3. Process payment
    4. Store order
    """

    # Calculate total price
    total_price = calculate_total(order.items)

    # Process payment (external API)
    payment_response = process_payment(total_price)

    # Generate unique order ID
    order_id = str(uuid.uuid4())

    new_order = {
        "id": order_id,
        "items": order.items,
        "total_price": total_price,
        "status": "created"
    }

    # Store order in memory
    ORDERS_DB[order_id] = new_order

    return {
        "message": "Order created",
        "order_id": order_id,
        "total_price": total_price,
        "payment": payment_response
    }


@app.get("/orders/{order_id}")
def get_order(order_id: str):
    """
    Retrieves order details by ID.
    """

    if order_id not in ORDERS_DB:
        raise HTTPException(status_code=404, detail="Order not found")

    return ORDERS_DB[order_id]


@app.patch("/orders/{order_id}/status")
def update_status(order_id: str, update: StatusUpdate):
    """
    Updates order status.
    In production this would include role-based authorization.
    """

    if order_id not in ORDERS_DB:
        raise HTTPException(status_code=404, detail="Order not found")

    ORDERS_DB[order_id]["status"] = update.status

    return {
        "message": "Order status updated",
        "order": ORDERS_DB[order_id]
    }
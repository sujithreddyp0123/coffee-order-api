# ☕ Coffee Order Management API

A RESTful backend service built for the Trio Technical Challenge.

This application simulates a coffee shop order system where customers can view a menu, place customized orders, process payments through an external service, and manage order status updates.

---

## 🎥 Video Walkthrough

https://drive.google.com/file/d/1FR2nkIkNJ6xxfF7XzLw86x9G-Ol9lsfO/view?usp=sharing

---

## 🚀 Tech Stack

- Python 3
- FastAPI
- Pydantic
- Uvicorn
- Requests

---

## 📋 Features

- View coffee menu
- Create customizable orders
- Automatic price calculation
- External payment integration
- Retrieve orders by ID
- Update order status
- Input validation and error handling
- Swagger API documentation

---

## 🔌 API Endpoints

GET /  
Health check endpoint

GET /menu  
Returns menu with pricing and variations.

POST /orders  
Creates a new order.

Example body:

{
  "items": [
    {
      "product": "Latte",
      "variation": "Vanilla"
    }
  ]
}

GET /orders/{order_id}  
Returns order details.

PATCH /orders/{order_id}/status  
Updates order status.

---

## ▶️ Running Locally

Install dependencies:

pip install fastapi uvicorn requests

Run server:

uvicorn main:app --reload

Open Swagger:

http://127.0.0.1:8000/docs

---

## 🧠 Design Decisions

- In-memory storage used instead of database for simplicity.
- Validation handled using Pydantic models.
- Payment processed before order creation to maintain integrity.

---

## 👤 Author

Sujith Kumar Reddy Ponnaluru
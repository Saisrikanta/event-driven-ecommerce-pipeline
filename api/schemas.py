from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal

class EcommerceEvent(BaseModel):
    event_id: str = Field(..., description="Unique identifier for the event")
    session_id: str = Field(..., description="Unique identifier for the user's session")
    
    # Literal enforces that event_type MUST be one of these exact strings
    event_type: Literal[
        "order_created", 
        "payment_processed", 
        "order_shipped", 
        "order_delivered", 
        "payment_failed", 
        "order_cancelled"
    ]
    event_timestamp: datetime = Field(..., description="ISO 8601 timestamp of the event")
    
    order_id: str
    customer_id: str
    product_id: str
    
    price: float = Field(..., gt=0, description="Price must be greater than zero")
    quantity: int = Field(..., gt=0, description="Quantity must be at least 1")
    payment_type: str

    class Config:
        json_schema_extra = {
            "example": {
                "event_id": "7ef977db-6b99-4260-9230-80e54cf40216",
                "session_id": "sess_06554fff",
                "event_type": "order_created",
                "event_timestamp": "2026-02-24T10:00:00.000000+00:00",
                "order_id": "f66b82b2-8a99-46d6-b54a-63dd2370f95c",
                "customer_id": "10b369b9-736b-4048-928d-f5a5a4b7b58e",
                "product_id": "f1faec53-5904-463e-93f0-cee6cc3f044d",
                "price": 1183.89,
                "quantity": 2,
                "payment_type": "credit_card"
            }
        }
from fastapi import FastAPI, Depends, status
from sqlalchemy.orm import Session
from api.schemas import EcommerceEvent

# Import our new database modules
from database import models, connection, crud

# This line automatically creates the 'events' table in MySQL if it doesn't exist yet!
models.Base.metadata.create_all(bind=connection.engine)

app = FastAPI(
    title="DataFoundation Ingestion API",
    description="API to ingest e-commerce events for the data pipeline",
    version="1.0.0"
)

@app.post("/events", status_code=status.HTTP_201_CREATED)
async def ingest_event(event: EcommerceEvent, db: Session = Depends(connection.get_db)):
    """
    Ingest a single e-commerce event and save it to MySQL.
    """
    print(f"✅ Received and saving: {event.event_type} for Order: {event.order_id}")
    
    # Save the event to MySQL using our CRUD function
    crud.create_event(db=db, event=event)
    
    return {"status": "success", "message": "Event stored in database", "event_id": event.event_id}
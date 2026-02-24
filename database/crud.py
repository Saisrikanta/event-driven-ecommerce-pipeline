from sqlalchemy.orm import Session
from database import models
from api import schemas

def create_event(db: Session, event: schemas.EcommerceEvent):
    # Convert the Pydantic model to a SQLAlchemy model
    # Note: .model_dump() is used in Pydantic v2 (use .dict() if on v1)
    db_event = models.EventRecord(**event.model_dump()) 
    
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event
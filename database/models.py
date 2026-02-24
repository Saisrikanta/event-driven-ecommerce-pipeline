from sqlalchemy import Column, String, Float, DateTime, Integer
from database.connection import Base

class EventRecord(Base):
    # Updated table name to match our pipeline
    __tablename__ = "raw_events"

    # We set index=True on fields we will likely search/filter by later
    event_id = Column(String(50), primary_key=True, index=True)
    session_id = Column(String(50), index=True)  # <-- Added session_id
    event_type = Column(String(50), index=True)
    event_timestamp = Column(DateTime, index=True)
    
    order_id = Column(String(50), index=True)
    customer_id = Column(String(50))
    product_id = Column(String(50))
    
    price = Column(Float)
    quantity = Column(Integer)                   # <-- Added quantity (requires Integer import)
    payment_type = Column(String(50))
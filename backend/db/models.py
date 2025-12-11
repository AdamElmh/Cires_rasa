from sqlalchemy import Column, Integer, String, Text, ForeignKey
from backend.db.session import Base
# The table model
class EndpointConfig(Base):
    __tablename__ = "endpoint_config"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)  # display name
    path = Column(String(200), nullable=False)  # FastAPI route path
    method = Column(String(10), nullable=False)  # GET, POST, etc.
    endpoint_url = Column(String(300), nullable=False)  # actual API endpoint
    payload_template = Column(Text, nullable=True)  # store JSON string
    response_model = Column(String(200), nullable=True)  # optional pydantic model name

class IntentConfig(Base):
    __tablename__ = "intent_config"

    id = Column(Integer, primary_key=True, index=True)
    intent_name = Column(String(100), unique=True, nullable=False)
    endpoint_id = Column(Integer, ForeignKey("endpoint_config.id"), nullable=False)

    path_params = Column(Text, nullable=True)   # store as comma-separated string
    query_params = Column(Text, nullable=True)
    body_params = Column(Text, nullable=True)

    response_template = Column(Text, nullable=True)
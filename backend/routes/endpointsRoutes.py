from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.db.session import SessionLocal
from backend.db.models import EndpointConfig

router = APIRouter(prefix="/endpoints", tags=["Endpoints"])

# dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/list")
def list_endpoints(db: Session = Depends(get_db)):
    endpoints = db.query(EndpointConfig).all()
    return [
        {
            "id": e.id,
            "name": e.name,
            "path": e.path,
            "method": e.method,
            "endpoint_url": e.endpoint_url,
            "payload_template": e.payload_template,
            "response_model": e.response_model,
        }
        for e in endpoints
    ]


@router.get("/{endpoint_id}")
def get_endpoint(endpoint_id: int, db: Session = Depends(get_db)):
    e = db.query(EndpointConfig).filter(EndpointConfig.id == endpoint_id).first()
    if not e:
        raise HTTPException(status_code=404, detail="Endpoint not found")
    return {
        "id": e.id,
        "name": e.name,
        "path": e.path,
        "method": e.method,
        "endpoint_url": e.endpoint_url,
        "payload_template": e.payload_template,
        "response_model": e.response_model,
    }

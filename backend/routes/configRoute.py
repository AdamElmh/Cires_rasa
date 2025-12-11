from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.db.session import SessionLocal
from backend.db.models import EndpointConfig
from backend.outils.fetchers import fetch_data
from fastapi import Request
from typing import List
from backend.pymodels.EndpointConfigSchema import EndpointConfigSchema

router = APIRouter(tags=["Dynamic Config"])

# -------------------- DB dependency --------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -------------------- Dynamic Route Loader --------------------
def reload_dynamic_routes(app, db: Session):
    """
    Removes all /dynamic/... routes and re-adds them from DB configs.
    """
    # Remove old dynamic routes
    app.router.routes = [
        r for r in app.router.routes
        if not (hasattr(r, "path") and str(r.path).startswith("/dynamic"))
    ]

    # Add fresh dynamic routes from DB
    endpoints = db.query(EndpointConfig).all()
    for ep in endpoints:
        async def dynamic_handler(payload: dict = None, ep=ep):
            return await fetch_data(
                method=ep.method,
                endpoint=ep.endpoint_url,
                payload=payload
            )

        app.add_api_route(
            path=ep.path,
            endpoint=dynamic_handler,
            methods=[ep.method]
        )

# -------------------- CRUD --------------------
@router.post("/add-endpoint")
def add_endpoint(config: dict, request: Request, db: Session = Depends(get_db)):
    endpoint = EndpointConfig(**config)
    db.add(endpoint)
    db.commit()
    db.refresh(endpoint)
    reload_dynamic_routes(request.app, db)
    return endpoint


@router.get("/list-endpoints", response_model=List[EndpointConfigSchema])
def list_endpoints(db: Session = Depends(get_db)):
    return db.query(EndpointConfig).all()


@router.put("/update-endpoint/{endpoint_id}")
def update_endpoint(endpoint_id: int, updated_config: dict, request: Request, db: Session = Depends(get_db)):
    endpoint = db.query(EndpointConfig).filter(EndpointConfig.id == endpoint_id).first()
    if not endpoint:
        raise HTTPException(status_code=404, detail="Endpoint not found")

    for key, value in updated_config.items():
        setattr(endpoint, key, value)

    db.commit()
    db.refresh(endpoint)
    reload_dynamic_routes(request.app, db)
    return endpoint


@router.delete("/delete-endpoint/{endpoint_id}")
def delete_endpoint(endpoint_id: int, request: Request, db: Session = Depends(get_db)):
    endpoint = db.query(EndpointConfig).filter(EndpointConfig.id == endpoint_id).first()
    if not endpoint:
        raise HTTPException(status_code=404, detail="Endpoint not found")

    db.delete(endpoint)
    db.commit()
    reload_dynamic_routes(request.app, db)
    return {"message": f"Endpoint {endpoint_id} deleted successfully"}

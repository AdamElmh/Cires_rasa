from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from backend.db.session import SessionLocal
from backend.db.models import IntentConfig, EndpointConfig
from backend.pymodels.intentConfig import (
    IntentConfigCreate,
    IntentConfigUpdate,
    IntentConfigOut
)
from backend.outils import rasa_writer

router = APIRouter(prefix="/intents", tags=["Intents"])


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/add", response_model=IntentConfigOut)
def add_intent(
        payload: IntentConfigCreate,
        background_tasks: BackgroundTasks,
        db: Session = Depends(get_db)  # ✅ add this
):
    endpoint = db.query(EndpointConfig).filter(EndpointConfig.id == payload.endpoint_id).first()
    if not endpoint:
        raise HTTPException(status_code=404, detail="Endpoint not found")

    exists = db.query(IntentConfig).filter(IntentConfig.intent_name == payload.intent_name).first()
    if exists:
        raise HTTPException(status_code=409, detail="Intent already exists")

    intent = IntentConfig(
        intent_name=payload.intent_name,
        endpoint_id=payload.endpoint_id,
        path_params=",".join(payload.path_params) if payload.path_params else "",
        query_params=",".join(payload.query_params) if payload.query_params else "",
        body_params=",".join(payload.body_params) if payload.body_params else "",
        response_template=payload.response_template
    )
    db.add(intent)
    db.commit()
    db.refresh(intent)

    # ✅ Update rasa files synchronously (usually fast)
    rasa_writer.add_intent_to_domain(payload.intent_name)
    rasa_writer.add_intent_to_nlu(payload.intent_name, payload.examples or [])
    rasa_writer.add_intent_to_rules(payload.intent_name)

    # ✅ Defer training to background
    background_tasks.add_task(rasa_writer.retrain_rasa)

    return IntentConfigOut(
        id=intent.id,
        intent_name=intent.intent_name,
        endpoint_id=intent.endpoint_id,
        path_params=intent.path_params.split(",") if intent.path_params else [],
        query_params=intent.query_params.split(",") if intent.query_params else [],
        body_params=intent.body_params.split(",") if intent.body_params else [],
        response_template=intent.response_template,
        path=endpoint.path,
        method=endpoint.method
    )


@router.get("/list", response_model=List[IntentConfigOut])
def list_intents(db: Session = Depends(get_db)):
    intents = db.query(IntentConfig).all()
    results = []
    for i in intents:
        endpoint = db.query(EndpointConfig).filter(EndpointConfig.id == i.endpoint_id).first()
        results.append(
            IntentConfigOut(
                id=i.id,
                intent_name=i.intent_name,
                endpoint_id=i.endpoint_id,
                path_params=i.path_params.split(",") if i.path_params else [],
                query_params=i.query_params.split(",") if i.query_params else [],
                body_params=i.body_params.split(",") if i.body_params else [],
                response_template=i.response_template,
                path=endpoint.path if endpoint else "",
                method=endpoint.method if endpoint else ""
            )
        )
    return results


@router.get("/{intent_name}", response_model=IntentConfigOut)
def get_intent(intent_name: str, db: Session = Depends(get_db)):
    i = db.query(IntentConfig).filter(IntentConfig.intent_name == intent_name).first()
    if not i:
        raise HTTPException(status_code=404, detail="Intent not found")

    endpoint = db.query(EndpointConfig).filter(EndpointConfig.id == i.endpoint_id).first()
    if not endpoint:
        raise HTTPException(status_code=404, detail="Linked endpoint not found")

    return {
        "id": i.id,
        "intent_name": i.intent_name,
        "endpoint_id": i.endpoint_id,
        "path_params": i.path_params.split(",") if i.path_params else [],
        "query_params": i.query_params.split(",") if i.query_params else [],
        "body_params": i.body_params.split(",") if i.body_params else [],
        "response_template": i.response_template,
        "path": endpoint.path,
        "method": endpoint.method
    }


@router.put("/{intent_name}", response_model=IntentConfigOut)
def update_intent(intent_name: str, payload: IntentConfigUpdate, db: Session = Depends(get_db)):
    i = db.query(IntentConfig).filter(IntentConfig.intent_name == intent_name).first()
    if not i:
        raise HTTPException(status_code=404, detail="Intent not found")

    if payload.endpoint_id is not None:
        ep = db.query(EndpointConfig).filter(EndpointConfig.id == payload.endpoint_id).first()
        if not ep:
            raise HTTPException(status_code=404, detail="Endpoint not found")
        i.endpoint_id = payload.endpoint_id

    if payload.path_params is not None:
        i.path_params = ",".join(payload.path_params) if payload.path_params else ""
    if payload.query_params is not None:
        i.query_params = ",".join(payload.query_params) if payload.query_params else ""
    if payload.body_params is not None:
        i.body_params = ",".join(payload.body_params) if payload.body_params else ""
    if payload.response_template is not None:
        i.response_template = payload.response_template

    db.commit()
    db.refresh(i)

    endpoint = db.query(EndpointConfig).filter(EndpointConfig.id == i.endpoint_id).first()

    return IntentConfigOut(
        id=i.id,
        intent_name=i.intent_name,
        endpoint_id=i.endpoint_id,
        path_params=i.path_params.split(",") if i.path_params else [],
        query_params=i.query_params.split(",") if i.query_params else [],
        body_params=i.body_params.split(",") if i.body_params else [],
        response_template=i.response_template,
        path=endpoint.path if endpoint else "",
        method=endpoint.method if endpoint else ""
    )


@router.delete("/{intent_name}")
def delete_intent(intent_name: str, db: Session = Depends(get_db)):
    i = db.query(IntentConfig).filter(IntentConfig.intent_name == intent_name).first()
    if not i:
        raise HTTPException(status_code=404, detail="Intent not found")
    db.delete(i)
    db.commit()
    return {"ok": True}

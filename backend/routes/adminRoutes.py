from fastapi import APIRouter, BackgroundTasks
from backend.outils import rasa_writer  # your file with retrain_rasa()

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.post("/retrain")
def retrain(background_tasks: BackgroundTasks):
    # run training in the background so the HTTP request returns immediately
    background_tasks.add_task(rasa_writer.retrain_rasa)
    return {"ok": True, "status": "started"}

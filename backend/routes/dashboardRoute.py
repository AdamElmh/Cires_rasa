from backend.outils.fetchers import fetch_data
from backend.pymodels.kpis import DashboardStats
from fastapi import APIRouter

router = APIRouter()


@router.get("/get-kpis", response_model=DashboardStats)
async def get_kpis():
    return await fetch_data(
        method = "POST",
        endpoint = "kpis",
        payload={"startDate":"2025-07-06T23:00:00.000Z","endDate":"2025-07-07T22:59:59.999Z","groupsUrns":None},
        model = DashboardStats
    )

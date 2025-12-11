from fastapi import APIRouter
from backend.pymodels.buildings import BuildingPage
from backend.outils.fetchers import fetch_data

router = APIRouter()

@router.get("/", response_model=BuildingPage)
async def list_buildings(pageNumber: int = 0, pageSize: int = 10):
    return await fetch_data(
        "POST",
        f"buildings/filter?pageNumber={pageNumber}&pageSize={pageSize}&sortBy=createdAt&dir=DESC",
        payload={},
        model=BuildingPage
    )

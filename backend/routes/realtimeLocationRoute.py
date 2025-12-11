from fastapi import APIRouter
from backend.pymodels.realtimeLocations import RealTimeLocations, Location
from backend.outils.fetchers import fetch_realTimeLocation, fetch_lastLocation

router = APIRouter()


@router.get("/get-realtimeLocation", response_model=list[RealTimeLocations])
async def get_realtimeLocation():
    return await fetch_realTimeLocation()


@router.get("/get-lastLocation", response_model=Location)
async def get_lastLocation():
    return await fetch_lastLocation()

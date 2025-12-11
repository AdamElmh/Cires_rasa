from fastapi import APIRouter, HTTPException
from backend.pymodels.patrols import PatrolPage
from backend.pymodels.agents import AgentPage
from backend.outils.fetchers import fetch_data, delete_resource_by_urn

router = APIRouter()

# Active patrols
@router.get("/active", response_model=PatrolPage)
async def get_active_patrols(pageNumber: int = 0, pageSize: int = 20):
    return await fetch_data(
        method="POST",
        endpoint=f"patrols/active/filter?pageNumber={pageNumber}&pageSize={pageSize}&sortBy=startTimes,profile.name&dir=DESC",
        payload={},
        model=PatrolPage
    )

# Canceled patrols
@router.get("/canceled", response_model=PatrolPage)
async def get_canceled_patrols(pageNumber: int = 0, pageSize: int = 10):
    return await fetch_data(
        method="POST",
        endpoint=f"patrols/canceled/filter?pageNumber={pageNumber}&pageSize={pageSize}&sortBy=startTimes,profile.name&dir=DESC",
        payload={},
        model=PatrolPage
    )

# Agents assigned to a patrol by URN
@router.get("/{patrol_urn}/agents", response_model=AgentPage)
async def get_agents_for_patrol(patrol_urn: str):
    data = await fetch_data(
        method="GET",
        endpoint=f"patrols/{patrol_urn}/agents",
        model=AgentPage
    )
    if not data or not getattr(data, "content", []):
        raise HTTPException(status_code=404, detail="Patrol or agents not found.")
    return data

# Delete patrol by URN
@router.delete("/{urn}")
async def delete_patrol_by_urn(urn: str):
    return await delete_resource_by_urn("patrols", urn)

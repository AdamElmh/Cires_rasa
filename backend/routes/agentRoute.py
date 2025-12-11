from backend.pymodels.agents import AgentPage, Agent
from backend.outils.fetchers import fetch_active_agents, fetch_inactive_agents, fetch_agent, delete_resource_by_urn, update_resource_status
from fastapi import APIRouter, HTTPException, Query
from backend.outils.fetchers import fetch_data

router = APIRouter()


#Get active and inactive agents
@router.get("/active-agents", response_model=AgentPage)
async def get_active_fetch():
    payload = {
        "enabled": True,
        "groupsUrns": None,
        "categoriesUrns": None,
        "query": None
    }
    return await fetch_data(
        "POST",
        "agents/filtered-agents?pageNumber=0&pageSize=10",
        payload=payload,
        model=AgentPage
    )
@router.get("/inactive-agents", response_model=AgentPage)
async def get_inactive_agents():
    payload = {
        "enabled": False,
        "groupsUrns": None,
        "categoriesUrns": None,
        "query": None
    }
    return await fetch_data(
        "POST",
        endpoint="agents/filtered-agents?pageNumber=0&pageSize=10",
        payload = payload,
        model = AgentPage
    )
# Get agent by urn
@router.get("/{agent_urn}", response_model=Agent)
async def get_agent(agent_urn: str):
    return await fetch_data(
        "GET",
        f"agents/{agent_urn}",
        model=Agent
    )



@router.delete("/{urn}")
async def delete_agent_by_urn(urn: str):
    return await delete_resource_by_urn("agents", urn)

@router.put("/agents/{urn}/{action}")
async def update_agent_status(urn: str, action: str):
    return await update_resource_status("agents", urn, action)


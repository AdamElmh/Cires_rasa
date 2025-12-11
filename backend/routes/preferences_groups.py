from fastapi import APIRouter
from typing import List
from backend.pymodels.group_preferences import Group, Preference
from backend.outils.fetchers import fetch_data

router = APIRouter()

# GET /preferences
@router.get("/preferences", response_model=List[Preference])
async def get_preferences():
    return await fetch_data(
        method="GET",
        endpoint="preferences",
        model=Preference
    )

# GET /groups
@router.get("/groups", response_model=List[Group])
async def get_groups():
    return await fetch_data(
        method="GET",
        endpoint="groups/my",
        model=Group
    )

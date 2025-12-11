from fastapi import APIRouter
from backend.outils.fetchers import fetch_data
from backend.pymodels.checkpoints import CheckPointPage

router = APIRouter()


@router.get("/active", response_model=CheckPointPage)
async def get_active_checkpoints():
    return await fetch_data(
        method="POST",
        endpoint = "control-points/filter?pageNumber=0&pageSize=10&sortBy=createdAt&dir=DESC",
        payload={"deleted": False, "message": False, "isPassenger": False,
                 "groupsUrns": False, "startDate": False, "endDate": False},
        model=CheckPointPage
    )

@router.get("/inactive", response_model=CheckPointPage)
async def get_inactive_checkpoints():
    return await fetch_data(
        method="POST",
        endpoint = "control-points/filter?pageNumber=0&pageSize=10&sortBy=createdAt&dir=DESC",
        payload={"deleted": False, "message": False, "isPassenger": False,
                 "groupsUrns": False, "startDate": False, "endDate": False},
        model=CheckPointPage
    )

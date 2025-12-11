import httpx
from pydantic import BaseModel
from collections import Counter
from backend.pymodels.agents import AgentPage, Agent
from backend.pymodels.patrols import PatrolPage, Patrol
from backend.pymodels.checkpoints import CheckPointPage
from backend.pymodels.buildings import BuildingPage
from backend.pymodels.kpis import DashboardStats
from backend.pymodels.group_preferences import Preference, Group
from backend.pymodels.realtimeLocations import Location, RealTimeLocations
from typing import List, Union, TypeVar, Optional, Type, Any, Literal, Dict

MOCK_API_BASE = "https://51aa55af-b045-46dc-abec-b83ea66903ff.mock.pstmn.io"

DEFAULT_TIMEOUT = httpx.Timeout(5.0, read=10.0)
RETRIES = 2
T = TypeVar("T", bound=BaseModel)


# Tiny Helpers
async def request(method, url, *, headers=None, params=None, json=None):
    last_exc = None  # typo fixed: was last_exec
    for _ in range(RETRIES + 1):
        try:
            async with httpx.AsyncClient(timeout=DEFAULT_TIMEOUT) as client:
                res = await client.request(method, url, headers=headers, params=params, json=json)
            res.raise_for_status()
            return res.json()
        except (httpx.TimeoutException, httpx.TransportError, httpx.HTTPStatusError) as e:
            last_exc = e
            # loop will retry unless we've exhausted attempts
    # only raise once we've tried everything
    raise last_exc


def _ensure_list_items(data: Any, inside_content: bool) -> List[Any]:
    """Return a list of items, optionally drilling into 'content'."""
    if inside_content and isinstance(data, dict) and "content" in data:
        data = data["content"]
    if data is None:
        return []
    return data if isinstance(data, list) else [data]


def _get_field_value(item: Any, field: str) -> Any:
    """Uniformly fetch a field from dict or Pydantic model instance."""
    if isinstance(item, BaseModel):
        return getattr(item, field, None)
    if isinstance(item, dict):
        return item.get(field)
    # fallback for objects
    return getattr(item, field, None)


# --------------------------- Generic---------------------------------


# Generic POST

async def fetch_data(
        method: Literal["POST", "GET"],
        endpoint: str,
        payload: Optional[dict] = None,
        model: Optional[Type[T]] = None
) -> Union[T, List[T], Dict[str, Any], List[Any]]:
    url = f"{MOCK_API_BASE}/{endpoint}"
    if method == "POST":
        data = await request("POST", url, json=payload)
    else:
        data = await request("GET", url, params=payload)

    if model:
        # If the API returns a list, return List[T], else T
        if isinstance(data, list):
            return [model.model_validate(item) for item in data]
        return model.model_validate(data)
    return data


async def fetch_by_field(
    method: Literal["POST", "GET"],
    endpoint: str,
    field: str,
    payload: Optional[dict] = None,
    model: Optional[Type[T]] = None,
    inside_content: bool = True
) -> List[Any]:
    url = f"{MOCK_API_BASE}/{endpoint}"
    if method == "POST":
        data= await request("POST", url, json=payload)
    else:
        data= await request("GET", url, params=payload)

    items = _ensure_list_items(data, inside_content)

    if model:
        items = [model.model_validate(item) for item in items]

    return [_get_field_value(item, field) for item in items]


async def fetch_by_field_and_value(
    method: Literal["POST", "GET"],
    endpoint: str,
    field: str,
    value: Any,
    payload: Optional[dict] = None,
    model: Optional[Type[T]] = None,
    inside_content: bool = True
) -> List[Any]:
    url = f"{MOCK_API_BASE}/{endpoint}"
    if method == "POST":
        data = await request("POST", url, json=payload)
    else:
        data = await request("GET", url, params=payload)

    items = _ensure_list_items(data, inside_content)

    if model:
        items = [model.model_validate(item) for item in items]

    matches: List[Any] = []
    for item in items:
        if _get_field_value(item, field) == value:
            matches.append(item)
    return matches



async def count_by_field(
    method: Literal["POST", "GET"],
    endpoint: str,
    field: str,
    payload: Optional[dict] = None,
    model: Optional[Type[T]] = None,
    inside_content: bool = True
) -> Dict[Any, int]:
    url = f"{MOCK_API_BASE}/{endpoint}"
    if method == "POST":
        data = await request("POST", url, json=payload)
    else:
        data = await request("GET", url, params=payload)

    items = _ensure_list_items(data, inside_content)

    if model:
        items = [model.model_validate(item) for item in items]

    values = [_get_field_value(item, field) for item in items]
    return dict(Counter(values))



# EXISTENCE CHECK

async def existence_by_field_and_value(
    method: Literal["POST", "GET"],
    endpoint: str,
    field: str,
    value: Any,
    payload: Optional[dict] = None,
    model: Optional[Type[T]] = None,
    inside_content: bool = True
) -> bool:
    url = f"{MOCK_API_BASE}/{endpoint}"
    if method == "POST":
        data = await request("POST", url, json=payload)
    else:
        data = await request("GET", url, params=payload)

    items = _ensure_list_items(data, inside_content)

    if model:
        items = [model.model_validate(item) for item in items]

    for item in items:
        if _get_field_value(item, field) == value:
            return True
    return False



# -------------------------- Generic resource management---------------
async def delete_resource_by_urn(endpoint: str, urn: str) -> Any:
    url = f"{MOCK_API_BASE}/{endpoint}/{urn}"
    data, _, _ = await request("DELETE", url)
    return data if data is not None else True

async def update_resource_status(endpoint: str, urn: str, action: str) -> Any:
    url = f"{MOCK_API_BASE}/{endpoint}/{urn}/{action}"
    data = await request("PUT", url)
    return data if data is not None else True

async def add_resource(endpoint: str, data: dict) -> Any:
    url = f"{MOCK_API_BASE}/{endpoint}"
    out = await request("POST", url, json=data)
    return out if out is not None else True



# ----------------------------- AGENTS -----------------------------


async def fetch_active_agents() -> AgentPage:
    payload = {"enabled": True, "groupsUrns": None,
               "categoriesUrns": None, "query": None}

    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/agents/filtered-agents", json=payload)
        res.raise_for_status()
        data = res.json()
        return AgentPage.model_validate(data)


async def fetch_inactive_agents() -> AgentPage:
    payload = {"enabled": False, "groupsUrns": None,
               "categoriesUrns": None, "query": None}

    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/agents/filtered-agents", json=payload)
        res.raise_for_status()
        data = res.json()
        return AgentPage.model_validate(data)


async def fetch_agent(name: str = None, uid: str = None) -> Union[Agent, None]:
    # Fetch both active and inactive agents
    agent_pages = [await fetch_active_agents(), await fetch_inactive_agents()]
    # Combine all agents
    agents = []
    for page in agent_pages:
        agents.extend(getattr(page, "content", []))
    # Do case-insensitive, trimmed matching
    name = name.strip().lower() if name else None
    uid = uid.strip().lower() if uid else None

    for agent in agents:
        # Use attribute access (for Pydantic models)
        if name and getattr(agent, "fullName", "").strip().lower() == name:
            return agent
        if uid and getattr(agent, "uid", "").strip().lower() == uid:
            return agent
    return None


async def fetch_active_agents_fullname_to_urn():
    agents_data = await fetch_active_agents()  # This is an AgentPage model
    agents = getattr(agents_data, "content", [])
    mapping = {}
    for a in agents:
        # Use attribute access, not .get()
        full_name = (a.fullName or "").strip().lower()
        urn = a.urn
        if full_name and urn:
            mapping[full_name] = urn
    print("Agent name->urn mapping:", mapping)
    return mapping


# ---------------------------- Locations ------------------------

async def fetch_lastLocation(urn: str = None) -> Location:
    async with httpx.AsyncClient() as client:
        res = await client.get(f"{MOCK_API_BASE}/devices/lastLocation")
        res.raise_for_status()
        data = res.json()
        return Location.model_validate(data)


# Fetcher returns a list of realTimeLocation models
async def fetch_realTimeLocation():
    async with httpx.AsyncClient() as client:
        res = await client.get(f"{MOCK_API_BASE}/devices/realTimeLocation")
        res.raise_for_status()
        data = res.json()
        flat_data = []
        for entry in data:
            flat_entry = entry.copy()
            location = flat_entry.pop("location", None)
            if location:
                # Move keys from location dict to top level
                flat_entry.update(location)
            flat_data.append(flat_entry)
        return [RealTimeLocations.model_validate(item) for item in flat_data]


async def get_agent_location(agent_full_name: str):
    agent_full_name = agent_full_name.strip().lower()
    name_to_urn = await fetch_active_agents_fullname_to_urn()
    agent_urn = name_to_urn.get(agent_full_name)
    if not agent_urn:
        return None

    data = await fetch_realTimeLocation()  # Should be a list!
    for entry in data:
        user = entry.user or {}
        urn = getattr(user, 'urn', None)
        if urn == agent_urn:
            loc = entry
            return {
                "agent": getattr(user, 'fullName',
                                 f"{getattr(user, 'firstName', '')} {getattr(user, 'lastName', '')}").title(),
                "latitude": loc.location.latitude,
                "longitude": loc.location.longitude,
                "time": loc.location.time,
                "battery": loc.location.metas.get("battery") if loc.location.metas else None,
                "signal": loc.location.metas.get("signalStrength") if loc.location.metas else None,
                "vehicle": entry.vehicle.dict() if entry.vehicle else {}
            }
    return None


# ---------------------------- PATROLS -------------------------------------------------------------

async def fetch_active_patrols() -> PatrolPage:
    payload = {}

    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/patrols/active/filter", json=payload)
        res.raise_for_status()
        data = res.json()

        return PatrolPage.model_validate(data)


async def fetch_inactive_patrols() -> PatrolPage:
    payload = {}

    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/patrols/canceled/filter", json=payload)
        data = res.json()

        return PatrolPage.model_validate(data)


# agents in a patrol (through agents assigned to a group attached to a patrol)
async def fetch_patrol_by_name(name: str) -> Union[Patrol, None]:
    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/patrols/active/filter", json={})
        res.raise_for_status()
        data = res.json()
        for p in data.get("content", []):
            if p.get("name", "").lower() == name.lower():
                return p
        return None


async def fetch_agents_by_group_urns(group_urns: List[str]) -> List[dict]:
    payload = {"groupsUrns": group_urns, "enabled": None,
               "categoriesUrns": None, "query": None}
    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/agents/filtered-agents", json=payload)
        res.raise_for_status()
        return res.json().get("content", [])


async def agents_for_patrol(patrol_name: str) -> List[dict]:
    patrol = await fetch_patrol_by_name(patrol_name)
    if not patrol:
        return []

    group_urns = [g["urn"] for g in patrol.groupsUrns]
    if not group_urns:
        return []

    agents = await fetch_agents_by_group_urns(group_urns)
    # Return only what you need
    return [{"urn": a["urn"], "fullName": a["fullName"]} for a in agents]


async def fetch_active_checkpoints() -> CheckPointPage:
    payload = {"deleted": False, "message": False, "isPassenger": False,
               "groupsUrns": False, "startDate": False, "endDate": False}

    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/control-points/filter", json=payload)
        data = res.json()

        return CheckPointPage.model_validate(data)


async def fetch_inactive_checkpoints() -> CheckPointPage:
    payload = {"deleted": True, "message": False, "isPassenger": False,
               "groupsUrns": False, "startDate": False, "endDate": False}

    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/control-points/filter", json=payload)
        data = res.json()

        return CheckPointPage.model_validate(data)


async def fetch_buildings() -> BuildingPage:
    payload = {}
    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/buildings/filter", json=payload)
        data = res.json()

        return BuildingPage.model_validate(data)


async def fetch_kpis() -> DashboardStats:
    payload = {}
    async with httpx.AsyncClient() as client:
        res = await client.post(f"{MOCK_API_BASE}/kpis", json=payload)
        data = res.json()

        return DashboardStats.model_validate(data)


async def fetch_preferences() -> List[Preference]:
    async with httpx.AsyncClient() as client:
        res = await client.get(f"{MOCK_API_BASE}/preferences")
        data = res.json()

        return [Preference.model_validate(item) for item in data]


async def fetch_groups() -> List[Group]:
    async with httpx.AsyncClient() as client:
        res = await client.get(f"{MOCK_API_BASE}/groups/my")
        data = res.json()

        return [Group.model_validate(item) for item in data]

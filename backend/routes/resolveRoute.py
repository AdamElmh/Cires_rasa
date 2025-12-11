# this resolves the intent to entity
# backend/routes/resolveRoute.py
from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any
from backend.outils import fetchers  # use your existing API fetch layer

router = APIRouter(prefix="/resolve", tags=["Resolve"])

@router.get("")
def resolve_entity(
    type: str = Query(..., regex="^(agent|building|patrol|product|group)$"),
    q: str = Query(...),
    strategy: str = "by_name"
) -> List[Dict[str, Any]]:
    if type == "agent":
        items = fetchers.search_agents(q=q, strategy=strategy)
    elif type == "building":
        items = fetchers.search_buildings(q=q, strategy=strategy)
    elif type == "patrol":
        items = fetchers.search_patrols(q=q, strategy=strategy)
    elif type == "product":
        items = fetchers.search_products(q=q, strategy=strategy)
    elif type == "group":
        items = fetchers.search_groups(q=q, strategy=strategy)
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported type: {type}")

    out = []
    for it in items or []:
        urn = getattr(it, "urn", None) or it.get("urn") or it.get("id")
        name = getattr(it, "name", None) or it.get("name") or getattr(it, "label", None) or it.get("label")
        if urn:
            out.append({"urn": urn, "name": name})
    return out

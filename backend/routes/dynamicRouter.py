from fastapi import APIRouter, Request, HTTPException
from backend.outils.helpers import get_config_for_key
from backend.outils import fetchers

router = APIRouter()

@router.post("/dynamic_endpoint")
async def dynamic_endpoint(request: Request):
    req_data = await request.json()
    endpoint_key = req_data.get("endpoint_key")
    params = req_data.get("params", {})
    config = get_config_for_key(endpoint_key)
    if not config:
        raise HTTPException(status_code=400, detail=f"No config found for {endpoint_key}")

    fetcher_name = config.get("fetcher", "fetch_data")
    fetcher = getattr(fetchers, fetcher_name, None)
    if not fetcher:
        raise HTTPException(status_code=400, detail=f"Unknown fetcher: {fetcher_name}")

    # Build arguments for the fetcher
    kwargs = {}
    # Common arguments
    if "method" in config:
        kwargs["method"] = config["method"]
    if "endpoint" in config:
        try:
            kwargs["endpoint"] = config["endpoint"].format(**params)
        except KeyError as e:
            raise HTTPException(status_code=400, detail=f"Missing path parameter: {e}")

    # Fetcher-specific arguments
    if fetcher_name == "fetch_by_field_and_value":
        kwargs["field"] = config["field"]
        kwargs["value"] = params.get(config["value_param"])
    elif fetcher_name == "fetch_by_field":
        kwargs["field"] = config["field"]
    elif fetcher_name == "count_by_field":
        kwargs["field"] = config["field"]
    elif fetcher_name == "existence_by_field_and_value":
        kwargs["field"] = config["field"]
        kwargs["value"] = params.get(config["value_param"])
    elif fetcher_name == "delete_resource_by_urn":
        kwargs["urn"] = params.get(config["urn_param"])
    elif fetcher_name == "update_resource_status":
        kwargs["urn"] = params.get(config["urn_param"])
        kwargs["action"] = params.get(config["action_param"])
    elif fetcher_name == "add_resource":
        kwargs["data"] = params

    #....

    try:
        data = await fetcher(**kwargs)
        return data
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

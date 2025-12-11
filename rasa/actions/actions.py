# actions/actions.py
from __future__ import annotations

from typing import Any, Dict, List, Text, Optional, Iterable
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
import httpx, time, os, json, re

# ---------- Config ----------
FASTAPI_BASE = os.getenv("FASTAPI_BASE", "http://localhost:8000")
INTENT_CACHE_TTL = int(os.getenv("INTENT_CACHE_TTL", "15"))  # seconds; set 0 during dev

# ---------- Caching ----------
_intent_cache: Dict[str, Dict[str, Any]] = {}
_cache_time: Dict[str, float] = {}

# ---------- Helpers ----------
import httpx, time, os, json, re

def _resolve_param(key: str, user_data: dict, base: str):
    if user_data.get(key):
        return user_data[key]
    if "_" in key:
        typ, want = key.rsplit("_", 1)
        if want in ("urn", "id"):
            raw = user_data.get(typ)
            if raw:
                try:
                    with httpx.Client(timeout=5.0) as client:
                        r = client.get(f"{base}/resolve", params={"type": typ, "q": raw})
                        r.raise_for_status()
                        cands = r.json() or []
                        if cands:
                            return cands[0].get(want)
                except Exception as e:
                    print(f"Resolve failed for {typ}={raw}: {e}")
    return None


def _to_list(v: Optional[Any]) -> List[str]:
    """
    Accepts: list | csv string | json list string | None
    Returns: list[str]
    """
    if v is None:
        return []
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x).strip()]
    if isinstance(v, str):
        s = v.strip()
        if not s:
            return []
        # try JSON list
        try:
            j = json.loads(s)
            if isinstance(j, list):
                return [str(x).strip() for x in j if str(x).strip()]
        except Exception:
            pass
        # fallback: CSV
        return [p.strip() for p in s.split(",") if p.strip()]
    # last resort
    return [str(v)]

def _entities_and_slots(tracker: Tracker) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for e in tracker.latest_message.get("entities", []) or []:
        k = e.get("entity")
        v = e.get("value")
        if k and v is not None:
            out[k] = v
    for k, v in (tracker.slots or {}).items():
        if v is not None:
            out.setdefault(k, v)
    return out

def _get_intent_config(intent: str) -> Dict[str, Any]:
    now = time.time()
    if intent in _intent_cache and (now - _cache_time.get(intent, 0) < INTENT_CACHE_TTL):
        return _intent_cache[intent]
    with httpx.Client(timeout=10.0) as client:
        r = client.get(f"{FASTAPI_BASE}/intents/{intent}")
    r.raise_for_status()
    data = r.json()

    # Normalize param lists (allow csv/JSON strings coming from DB)
    data["path_params"] = _to_list(data.get("path_params"))
    data["query_params"] = _to_list(data.get("query_params"))
    data["body_params"]  = _to_list(data.get("body_params"))

    _intent_cache[intent] = data
    _cache_time[intent] = now
    return data

# ---------- Pretty formatting ----------
def _display_value(v: Any) -> str:
    if isinstance(v, bool):
        return "yes" if v else "no"
    return str(v)

def _display_head(d: Dict[str, Any]) -> str:
    for k in ("name", "title", "label", "fullName", "id", "urn"):
        if k in d and d[k]:
            return str(d[k])
    # fallback to first non-nested scalar
    for k, v in d.items():
        if isinstance(v, (str, int, float, bool)):
            return str(v)
    return json.dumps(d, ensure_ascii=False)

def _infer_items(payload: Any) -> Optional[List[Any]]:
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict) and isinstance(payload.get("content"), list):
        return payload["content"]
    return None

def _format_items_markdown(items: List[Any], intent_hint: Optional[str]=None, max_items: int=10) -> str:
    if not items:
        return "_No results found._"

    # intent-specific field preferences (optional)
    preferred_orders = {
        "get_product": ["name", "price", "currency", "in_stock", "category", "id"],
        "get_products": ["name", "price", "currency", "in_stock", "category", "id"],
        "get_groups": ["name", "id", "urn"],
        "get_active_patrols": ["name", "status", "id"],
        "get_canceled_patrols": ["name", "status", "id"],
        "buildings": ["name", "code", "id"],
    }
    fields = preferred_orders.get(intent_hint)

    lines: List[str] = []
    truncated = False

    for i, it in enumerate(items):
        if i >= max_items:
            truncated = True
            break

        if isinstance(it, dict):
            head = _display_head(it)
            if fields:
                picked = [k for k in fields if k in it]
            else:
                # infer up to 3 friendly fields
                candidates = ["name", "title", "label", "status", "price", "currency", "category", "id"]
                picked = [k for k in candidates if k in it]
                if not picked:
                    picked = list(it.keys())[:3]

            extras: List[str] = []
            for k in picked:
                if k in ("name", "title", "label"):
                    continue
                val = _display_value(it[k])
                if k == "price" and "currency" in it:
                    val = f"{val} {it['currency']}"
                extras.append(f"**{k.replace('_',' ')}**: {val}")

            line = f"- **{head}**"
            if extras:
                line += " — " + ", ".join(extras)
            lines.append(line)
        else:
            lines.append(f"- **{_display_value(it)}**")

    body = "\n".join(lines)
    if truncated:
        remaining = max(0, len(items) - max_items)
        body += f"\n\n_…and {remaining} more_"

    return body

def _title_for_intent(intent_name: str) -> str:
    mapping = {
        "get_product": "Products",
        "get_products": "Products",
        "get_groups": "Groups",
        "get_active_patrols": "Active patrols",
        "get_canceled_patrols": "Canceled patrols",
        "buildings": "Buildings",
    }
    return mapping.get(intent_name, "Results")

def _build_context_and_pretty(intent_name: str, payload: Any) -> Dict[str, Any]:
    """
    Returns a context dict with:
      - pretty: Markdown block fit for direct display
      - items: "A, B, C" (if list-like payload)
      - friendly aliases (products, product, groups, agents, patrols, buildings)
      - paged metadata if present
    """
    ctx: Dict[str, Any] = {}
    items = _infer_items(payload)

    # Pretty block
    title = _title_for_intent(intent_name)
    if items is not None:
        pretty_list = _format_items_markdown(items, intent_hint=intent_name)
        ctx["pretty"] = f"### {title} ({len(items)})\n{pretty_list}"
        # Build 'items' = comma-joined names/ids for simple templates
        names: List[str] = []
        for it in items:
            if isinstance(it, dict):
                names.append(_display_head(it))
            else:
                names.append(str(it))
        joined = ", ".join(names)
        ctx["items"] = joined
        # aliases so admins can write {product}, {products}, {groups}, etc.
        for alias in ("product", "products", "groups", "agents", "patrols", "buildings"):
            ctx.setdefault(alias, joined)
    else:
        # Non-list payload → summarize scalars
        if isinstance(payload, dict):
            facts = [f"- **{k}**: {_display_value(v)}"
                     for k, v in payload.items()
                     if isinstance(v, (str, int, float, bool))]
            body = "\n".join(facts) if facts else f"`{json.dumps(payload, ensure_ascii=False)}`"
        else:
            body = f"`{_display_value(payload)}`"
        ctx["pretty"] = f"### {title}\n{body}"

    # carry through common paged metadata
    if isinstance(payload, dict):
        for k in ("totalElements", "totalPages", "size", "number", "numberOfElements"):
            if k in payload:
                ctx[k] = payload[k]

    return ctx

def _safe_format(template: str, ctx: Dict[str, Any], fallback: str) -> str:
    """
    Try to format with ctx; if missing keys, gracefully fall back to pretty.
    Also supports {pretty} out-of-the-box.
    """
    if not template:
        return fallback

    # If admin explicitly uses {pretty}, just format that
    if "{pretty}" in template:
        try:
            return template.format_map(ctx)
        except Exception:
            return fallback

    # Otherwise try normal format; on missing placeholders, fallback
    try:
        return template.format_map(ctx)
    except KeyError:
        return fallback
    except Exception:
        return fallback

# ---------- Action ----------
class ActionCallDynamicEndpoint(Action):
    def name(self) -> Text:
        return "action_call_dynamic_endpoint"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:

        intent = tracker.latest_message.get("intent", {}).get("name")
        if not intent:
            dispatcher.utter_message(text="I couldn’t detect your intent.")
            return []

        # Fetch dynamic mapping
        try:
            cfg = _get_intent_config(intent)
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                dispatcher.utter_message(text=f"I don’t have a mapping for '{intent}' yet.")
                return []
            dispatcher.utter_message(text=f"Config fetch failed: HTTP {e.response.status_code}")
            return []
        except Exception as e:
            dispatcher.utter_message(text=f"Config fetch failed: {e}")
            return []

        # Collect user-provided data
        # Collect user-provided data
        user_data = _entities_and_slots(tracker)

        # --- NEW with resolver ---
        try:
            path_params = {k: _resolve_param(k, user_data, FASTAPI_BASE)
                           for k in _to_list(cfg.get("path_params"))}
            url = f"{FASTAPI_BASE}{cfg['path']}".format(**path_params)
        except KeyError as missing:
            dispatcher.utter_message(text=f"Missing required parameter: {missing}")
            return []
        except Exception as e:
            dispatcher.utter_message(text=f"URL build failed: {e}")
            return []

        query = {k: _resolve_param(k, user_data, FASTAPI_BASE)
                 for k in _to_list(cfg.get("query_params")) if _resolve_param(k, user_data, FASTAPI_BASE) is not None}
        body = {k: _resolve_param(k, user_data, FASTAPI_BASE)
                for k in _to_list(cfg.get("body_params")) if _resolve_param(k, user_data, FASTAPI_BASE) is not None}
        # Call endpoint
        try:
            method = (cfg.get("method") or "GET").upper()
            with httpx.Client(timeout=20.0) as client:
                if method == "GET":
                    resp = client.get(url, params=query)
                elif method == "POST":
                    resp = client.post(url, params=query, json=body)
                elif method == "PUT":
                    resp = client.put(url, params=query, json=body)
                elif method == "DELETE":
                    resp = client.delete(url, params=query)
                else:
                    dispatcher.utter_message(text=f"Unsupported HTTP method: {cfg.get('method')}")
                    return []
            resp.raise_for_status()
            payload = resp.json()
        except Exception as e:
            dispatcher.utter_message(text=f"Request failed: {e}")
            return []

        # Build pretty + context, then format with template (or fallback)
        ctx = _build_context_and_pretty(intent, payload)
        # Also merge user data into formatting context (so templates can use slots/entities)
        ctx.update({k: v for k, v in (user_data or {}).items() if isinstance(v, (str, int, float, bool))})

        response_template = (cfg.get("response_template") or "").strip()
        text = _safe_format(response_template, ctx, fallback=ctx["pretty"])

        dispatcher.utter_message(text=text)
        return []

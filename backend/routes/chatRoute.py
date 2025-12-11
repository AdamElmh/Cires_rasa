from fastapi import APIRouter
from pydantic import BaseModel
import requests

# Import all your fetch functions here:
from backend.outils.fetchers import (
    fetch_active_agents,
    fetch_inactive_agents,
    fetch_agent,
    fetch_buildings,
    fetch_active_patrols,
    fetch_inactive_patrols,
    agents_for_patrol,
    fetch_active_checkpoints,
    fetch_inactive_checkpoints,
    fetch_kpis,
    fetch_groups,
    fetch_preferences,
    get_agent_location
)


class ChatRequest(BaseModel):
    message: str


router = APIRouter()


@router.post("/chat")
async def chat(req: ChatRequest):
    message = req.message

    # 1. Send to Rasa NLU
    try:
        rasa_res = requests.post(
            "http://localhost:5005/model/parse",
            json={"text": message}
        )
        rasa_data = rasa_res.json()
    except Exception as e:
        return {"message": f"Error contacting NLU: {e}"}

    intent = rasa_data.get("intent", {}).get("name")
    entities = rasa_data.get("entities", [])

    # Helper functions to extract entities
    def get_entity(entities, name):
        for ent in entities:
            if ent.get("entity") == name:
                return ent.get("value")
        return None

    # Intent to async function dispatcher
    if intent == "get_active_agents":
        return await fetch_active_agents()
    elif intent == "get_inactive_agents":
        return await fetch_inactive_agents()
    elif intent == "get_agent_info":
        agent_name = get_entity(entities, "agent_name")
        if not agent_name:
            return {"message": "Please specify the agent name."}
        agent = await fetch_agent(name=agent_name)
        return agent if agent else {"message": f"No agent found with name {agent_name}."}

    elif intent == "get_agent_location":
        agent_name = get_entity(entities, "agent_name")
        if agent_name:
            result = await get_agent_location(agent_name)
            if result:
                return result
            return {"message": f"Could not find real-time location for {agent_name}."}
        return {"message": "Please specify which agent."}

    elif intent == "get_buildings":
        return await fetch_buildings()
    elif intent == "get_active_patrols":
        return await fetch_active_patrols()
    elif intent == "get_disabled_patrols":
        return await fetch_inactive_patrols()
    elif intent == "get_agents_for_patrol":
        patrol_name = get_entity(entities, "patrol_name")
        if not patrol_name:
            return {"message": "Please specify the patrol name."}
        agents = await agents_for_patrol(patrol_name)
        return agents if agents else {"message": f"No agents found for patrol {patrol_name}."}
    elif intent == "get_active_checkpoints":
        return await fetch_active_checkpoints()
    elif intent == "get_disabled_checkpoints":
        return await fetch_inactive_checkpoints()
    elif intent == "get_kpis" or intent == "get_dashboard":
        return await fetch_kpis()
    elif intent == "get_groups":
        return await fetch_groups()
    elif intent == "get_preferences":
        return await fetch_preferences()
    elif intent == "nlu_fallback":
        return {"message": "Sorry, I didn't understand that. Try rephrasing your question."}
    else:
        return {"message": f"No handler for intent '{intent}'."}

import json
from pathlib import Path
import requests
from fastapi import Request

CONFIG_PATH = Path(__file__).parent.parent / "configs" / "intent_config.json"


def get_config_for_key(key: str):
    with open(CONFIG_PATH, encoding="utf-8") as f:
        config = json.load(f)
    return config.get(key)


async def enrich_examples(request: Request):
    data = await request.json()
    intent_name = data.get("intent_name")
    examples = data.get("examples", [])

    #prompt for phi3

    prompt = f"""" You are an assistant for a Rasa framework chatbot designer.
    the intent is {intent_name}.
    here are a few examples of utterances:
    {chr(10).join(examples)} 
    please generate 12 different variation of user utterances for this intent. They need to be direct and short
    and stick to the intent name and the examples dont go too far. Just different little variations"""

    #calling ollama
    ollama_resp = requests.post(
        "http://localhost11434/api/generate",
        json={
            "model": "phi3",
            "prompt": prompt,
            "stream": False
        }
    )
    if not ollama_resp.ok:
        return {"enriched_examples": [], "error": "Failed to reach Ollama"}
    output = ollama_resp.json().get("response", "")

    #parse examples (assuming phi3 gives a numbered list)
    ai_examples = []
    for line in output.split("\n"):
        line = line.strip()
        if line and line[0].isdigit():
            ai_examples.append(line.split(".",1)[-1].strip())
    return {"enriched_examples": ai_examples}
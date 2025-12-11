from fastapi import APIRouter, Request
import requests

router = APIRouter()

@router.post("/enrich_examples")
async def enrich_examples(request: Request):
    data = await request.json()
    intent_name = data.get("intent_name")
    examples = data.get("examples", [])

    # Prepare prompt for Phi-3
    prompt = f"""You are an assistant for a Rasa chatbot designer.
The intent is "{intent_name}".
Here are a few user example utterances:
{chr(10).join(examples)}

Please generate 7 new, diverse, natural user utterances for this intent.
Return ONLY a numbered list, one example per line, no extra text."""

    # Call Ollama
    ollama_resp = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "phi3",  # change if you use a different Ollama model
            "prompt": prompt,
            "stream": False
        }
    )
    if not ollama_resp.ok:
        return {"enriched_examples": [], "error": "Failed to reach Ollama."}

    output = ollama_resp.json().get("response", "")
    # Parse examples (assuming Phi-3 gives a numbered list)
    ai_examples = []
    for line in output.split("\n"):
        line = line.strip()
        if line and line[0].isdigit():
            # Remove leading "1. " or similar
            ai_examples.append(line.split(".", 1)[-1].strip())
    return {"enriched_examples": ai_examples}

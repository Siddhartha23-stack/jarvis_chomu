"""Cloud adapters. Credentials stay on the backend."""
import json
from urllib.request import Request, urlopen
from urllib.parse import quote

def post(url, headers, payload):
    request = Request(url, json.dumps(payload).encode(),
                      {"Content-Type": "application/json", **headers}, method="POST")
    with urlopen(request, timeout=30) as response:
        return response.read(10_000_001)

def answer(settings, text, history=None):
    history = [] if history is None else history
    if not isinstance(history, list) or len(history) > 8:
        raise ValueError("Invalid context")
    for turn in history:
        if (not isinstance(turn, dict) or set(turn) != {"role", "content"} or
            turn["role"] not in ("user", "assistant") or not isinstance(turn["content"], str) or
            len(turn["content"]) > 4000):
            raise ValueError("Invalid context")
    if not settings.openai_key or not settings.model:
        raise ValueError("Model provider is not configured")
    data = json.loads(post("https://api.openai.com/v1/responses",
        {"Authorization": "Bearer " + settings.openai_key},
        {"model": settings.model, "input": [*history, {"role": "user", "content": text}], "store": False,
         "instructions": "You are JARVIS. Answer concisely. Do not claim to have executed actions."}))
    parts = [c["text"] for item in data.get("output", [])
             if item.get("type") == "message" for c in item.get("content", [])
             if c.get("type") == "output_text"]
    if not parts:
        raise ValueError("Provider returned no text")
    return "".join(parts), data.get("usage", {})

def synthesize(settings, text):
    if not settings.eleven_key or not settings.voice_id:
        raise ValueError("ElevenLabs is not configured")
    return post("https://api.elevenlabs.io/v1/text-to-speech/" + quote(settings.voice_id, safe=""),
        {"xi-api-key": settings.eleven_key, "Accept": "audio/mpeg"},
        {"text": text, "model_id": "eleven_multilingual_v2"})

def plan(settings, objective):
    """Return one validated read-only tool proposal for user review."""
    if not settings.openai_key or not settings.model:
        raise ValueError("Model provider is not configured")
    from packages.contracts.capabilities import SCHEMAS, validate
    schema = {"type": "object", "properties": {
        "tool": {"type": "string", "enum": list(SCHEMAS)},
        "path": {"type": ["string", "null"]},
        "url": {"type": ["string", "null"]},
        "name": {"type": ["string", "null"]}},
        "required": ["tool", "path", "url", "name"], "additionalProperties": False}
    data = json.loads(post("https://api.openai.com/v1/responses",
        {"Authorization": "Bearer " + settings.openai_key},
        {"model": settings.model, "input": objective, "store": False,
         "instructions": "Propose one read-only JARVIS tool. Paths are relative to the configured workspace. Do not invent paths or URLs.",
         "text": {"format": {"type": "json_schema", "name": "tool_proposal",
                             "strict": True, "schema": schema}}}))
    parts = [c["text"] for item in data.get("output", []) if item.get("type") == "message"
             for c in item.get("content", []) if c.get("type") == "output_text"]
    if not parts:
        raise ValueError("No proposal returned")
    proposal = json.loads("".join(parts))
    tool = proposal["tool"]
    arguments = {key: value for key, value in proposal.items() if key != "tool" and value is not None}
    return validate(tool, arguments), data.get("usage", {})

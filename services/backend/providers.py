"""Cloud adapters. Credentials stay on the backend."""
import json
from urllib.request import Request, urlopen
from urllib.parse import quote

def post(url, headers, payload):
    request = Request(url, json.dumps(payload).encode(),
                      {"Content-Type": "application/json", **headers}, method="POST")
    with urlopen(request, timeout=30) as response:
        return response.read(10_000_001)

def answer(settings, text):
    if not settings.openai_key or not settings.model:
        raise ValueError("Model provider is not configured")
    data = json.loads(post("https://api.openai.com/v1/responses",
        {"Authorization": "Bearer " + settings.openai_key},
        {"model": settings.model, "input": text, "store": False,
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

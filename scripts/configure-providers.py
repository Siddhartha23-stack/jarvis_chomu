"""Interactive Windows provider setup. Keys are entered without echo."""
import getpass
import json
from pathlib import Path
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from packages.security.provider_store import location, save

def fetch(url, headers):
    with urlopen(Request(url, headers=headers), timeout=20) as response:
        return json.load(response)

def main():
    if location().exists() and input("Replace existing protected settings? [y/N] ").lower() != "y":
        return
    openai = getpass.getpass("OpenAI API key: ").strip()
    if not openai:
        raise SystemExit("OpenAI key required.")
    model = input("OpenAI model [gpt-4.1-mini]: ").strip() or "gpt-4.1-mini"
    try:
        fetch("https://api.openai.com/v1/models/" + quote(model, safe=""),
              {"Authorization": "Bearer " + openai})
    except (HTTPError, URLError, OSError, ValueError):
        raise SystemExit("OpenAI model verification failed. Check the key and model.")
    eleven = getpass.getpass("ElevenLabs API key: ").strip()
    if not eleven:
        raise SystemExit("ElevenLabs key required.")
    voices = []
    token = None
    try:
        for _ in range(5):
            query = {"gender": "female", "language": "en", "page_size": 100}
            if token:
                query["next_page_token"] = token
            page = fetch("https://api.elevenlabs.io/v2/voices?" + urlencode(query),
                         {"xi-api-key": eleven})
            voices.extend(page.get("voices", []))
            token = page.get("next_page_token")
            if not page.get("has_more") or not token:
                break
    except (HTTPError, URLError, OSError, ValueError):
        raise SystemExit("ElevenLabs voice lookup failed. Check the key and permissions.")
    if not voices:
        raise SystemExit("No matching voices available on this account.")
    for index, voice in enumerate(voices, 1):
        print(f"{index}. {voice.get('name', 'Unnamed')} ({voice.get('voice_id', '')})")
    try:
        selection = int(input("Select a female voice number: "))
        if not 1 <= selection <= len(voices):
            raise ValueError
        voice_id = voices[selection - 1]["voice_id"]
        if not voice_id:
            raise ValueError
    except (ValueError, KeyError):
        raise SystemExit("Invalid voice selection.")
    save({"OPENAI_API_KEY": openai, "JARVIS_MODEL": model,
          "ELEVENLABS_API_KEY": eleven, "ELEVENLABS_VOICE_ID": voice_id})
    print("Settings saved with Windows current-user protection.")

if __name__ == "__main__":
    main()

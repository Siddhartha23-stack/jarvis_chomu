"""JARVIS desktop development client."""
import ctypes
import json
import os
import subprocess
from pathlib import Path
import tempfile
import threading
import time
import tkinter as tk
from tkinter import ttk
from urllib.request import Request, urlopen

def request(path, text):
    token = os.environ.get("JARVIS_DEV_TOKEN", "")
    if not token:
        raise ValueError("Set JARVIS_DEV_TOKEN in the desktop environment.")
    req = Request("http://127.0.0.1:8000" + path,
                  json.dumps(text if isinstance(text, dict) else {"text": text}).encode(),
                  {"Content-Type": "application/json", "Authorization": "Bearer " + token})
    with urlopen(req, timeout=40) as response:
        return response.read()

def play_audio(data, stop):
    if os.name != "nt":
        return
    api = ctypes.windll.winmm.mciSendStringW
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as file:
        file.write(data)
        path = file.name
    alias = "jarvis_audio"
    try:
        if api(f'open "{path}" type mpegvideo alias {alias}', None, 0, None):
            return
        api(f"play {alias}", None, 0, None)
        status = ctypes.create_unicode_buffer(64)
        while not stop.wait(0.1):
            if api(f"status {alias} mode", status, 64, None) or status.value != "playing":
                break
    finally:
        api(f"close {alias}", None, 0, None)
        os.unlink(path)

def main():
    root = tk.Tk()
    root.title("JARVIS")
    root.geometry("760x650")
    root.configure(background="#090909")
    image = tk.PhotoImage(file=str(Path(__file__).parent / "assets/sn-monogram.png"))
    image = image.subsample(max(1, (image.width() + 599) // 600))
    tk.Label(root, image=image, background="#090909").pack(pady=8)
    tk.Label(root, text="JARVIS", foreground="white", background="#090909",
             font=("Segoe UI", 20)).pack()
    status = tk.StringVar(value="Ready")
    tk.Label(root, textvariable=status, foreground="white", background="#090909").pack()
    history = tk.Text(root, height=12, state="disabled", wrap="word")
    history.pack(fill="both", expand=True, padx=16, pady=8)
    entry = ttk.Entry(root)
    entry.pack(fill="x", padx=16, pady=4)
    voice = tk.BooleanVar(value=False)
    ttk.Checkbutton(root, text="Speak replies with ElevenLabs", variable=voice).pack()
    generation = [0]
    stop = threading.Event()
    def append(message):
        history.configure(state="normal")
        history.insert("end", message + "\n")
        history.see("end")
        history.configure(state="disabled")
    def send():
        nonlocal stop
        text = entry.get().strip()
        if not text or len(text) > 4000:
            return
        entry.delete(0, "end")
        generation[0] += 1
        current = generation[0]
        stop.set()
        signal = threading.Event()
        stop = signal
        speak = voice.get()
        append("You: " + text)
        status.set("Thinking")
        def finish(reply, error=False):
            if current != generation[0]:
                return
            append(("Error: " if error else "JARVIS: ") + reply)
            status.set("Error" if error else "Ready")
        def work():
            try:
                reply = json.loads(request("/chat", text))["text"]
                root.after(0, finish, reply)
                if speak and not signal.is_set():
                    audio = request("/speech", reply[:4000])
                    if not signal.is_set():
                        play_audio(audio, signal)
            except Exception:
                root.after(0, finish, "Check backend, token and provider configuration.", True)
        threading.Thread(target=work, daemon=True).start()
    def cancel():
        generation[0] += 1
        stop.set()
        wake.set(False)
        status.set("Stopped locally")
    wake = tk.BooleanVar(value=False)
    def listen(mode):
        nonlocal stop
        stop.set()
        signal = threading.Event()
        stop = signal
        status.set("Listening for Jarvis" if mode == "wake" else "Listening")
        def received(text, code):
            if signal.is_set():
                return
            if text:
                entry.delete(0, "end")
                entry.insert(0, text)
                send()
                if wake.get():
                    root.after(1000, lambda: listen("wake") if wake.get() else None)
            elif mode == "wake" and wake.get() and code == 2:
                listen("wake")
            else:
                wake.set(False)
                status.set("Speech recognition unavailable" if code != 2 else "No speech detected")
        def work():
            script = Path(__file__).parent / "speech_input.ps1"
            try:
                proc = subprocess.Popen(["powershell.exe", "-NoProfile", "-File", str(script),
                    "-Mode", mode], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    creationflags=subprocess.CREATE_NO_WINDOW)
                while proc.poll() is None:
                    if signal.wait(0.1):
                        proc.terminate()
                        proc.communicate()
                        return
                output, _ = proc.communicate()
                root.after(0, received, output.decode("utf-8", errors="replace").strip(), proc.returncode)
            except OSError:
                root.after(0, received, "", 1)
        threading.Thread(target=work, daemon=True).start()
    def toggle_wake():
        if wake.get():
            listen("wake")
        else:
            stop.set()
            status.set("Ready")
    def system_info():
        generation[0] += 1
        current = generation[0]
        status.set("Waiting for Windows agent")
        def work():
            try:
                job = json.loads(request("/jobs/create", {}))["job"]
                for _ in range(30):
                    if current != generation[0]:
                        try:
                            request("/jobs/cancel", {"id": job["id"]})
                        except Exception:
                            pass
                        return
                    time.sleep(1)
                    job = json.loads(request("/jobs/status", {"id": job["id"]}))["job"]
                    if job["state"] == "completed":
                        root.after(0, lambda: append("System: " + json.dumps(job["evidence"])))
                        root.after(0, lambda: status.set("Ready"))
                        return
                root.after(0, lambda: status.set("Agent unavailable"))
            except Exception:
                root.after(0, lambda: status.set("Agent request failed"))
        threading.Thread(target=work, daemon=True).start()
    def dashboard():
        def work():
            try:
                metrics = json.loads(request("/dashboard", {}))
                root.after(0, lambda: append("Usage: " + json.dumps(metrics)))
            except Exception:
                root.after(0, lambda: status.set("Dashboard unavailable"))
        threading.Thread(target=work, daemon=True).start()
    entry.bind("<Return>", lambda event: send())
    buttons = ttk.Frame(root)
    buttons.pack(pady=8)
    ttk.Button(buttons, text="Send", command=send).pack(side="left", padx=5)
    ttk.Button(buttons, text="Stop", command=cancel).pack(side="left", padx=5)
    ttk.Button(buttons, text="Push to talk", command=lambda: listen("ptt")).pack(side="left", padx=5)
    ttk.Checkbutton(buttons, text="Wake word", variable=wake, command=toggle_wake).pack(side="left")
    ttk.Button(buttons, text="System info", command=system_info).pack(side="left", padx=5)
    ttk.Button(buttons, text="Usage", command=dashboard).pack(side="left", padx=5)
    root.mainloop()

if __name__ == "__main__":
    main()

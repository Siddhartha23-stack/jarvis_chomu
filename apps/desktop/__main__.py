"""Desktop foundation. Run from the repository root with python -m apps.desktop."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk


def main() -> None:
    root = tk.Tk()
    root.title("JARVIS")
    root.geometry("760x540")
    root.configure(background="#090909")
    asset = Path(__file__).parent / "assets" / "sn-monogram.png"
    image = tk.PhotoImage(file=str(asset))
    scale = max(1, (image.width() + 599) // 600)
    image = image.subsample(scale)
    tk.Label(root, image=image, background="#090909").pack(pady=16)
    tk.Label(root, text="JARVIS", foreground="white", background="#090909",
             font=("Segoe UI", 24)).pack()
    status = tk.StringVar(value="Ready · Foundation mode")
    tk.Label(root, textvariable=status, foreground="#cccccc", background="#090909").pack(pady=8)
    entry = ttk.Entry(root, width=65, state="disabled")
    entry.pack(pady=12)
    ttk.Label(root, text="Text and voice sessions are not connected yet.").pack()
    ttk.Button(root, text="Stop", command=lambda: status.set("Stopped")).pack(pady=12)
    root.mainloop()


if __name__ == "__main__":
    main()

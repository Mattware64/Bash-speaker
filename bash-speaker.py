#!/usr/bin/env python3
import os
import shutil
import subprocess
import sys
import tempfile
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

VOICE_DIR = os.path.expanduser("~/.local/share/piper-voices")

VOICES = {
    "Amy - Female (Natural US)": ("piper", os.path.join(VOICE_DIR, "en_US-amy-medium.onnx")),
    "Lessac - Female (Clear US)": ("piper", os.path.join(VOICE_DIR, "en_US-lessac-medium.onnx")),
    "Ryan - Male (Natural US)": ("piper", os.path.join(VOICE_DIR, "en_US-ryan-medium.onnx")),
    "Joe - Male (Clear US)": ("piper", os.path.join(VOICE_DIR, "en_US-joe-medium.onnx")),
    "Kid Girl (eSpeak High Pitch)": ("espeak", "en-us+f5"),
    "Kid Boy (eSpeak High Pitch)": ("espeak", "en-us+m5"),
    "Classic Female 1 (eSpeak +f1)": ("espeak", "en-us+f1"),
    "Classic Female 2 (eSpeak +f2)": ("espeak", "en-us+f2"),
    "Classic Female 3 (eSpeak +f3)": ("espeak", "en-us+f3"),
    "Classic UK Female (eSpeak en-gb+f3)": ("espeak", "en-gb+f3"),
    "Classic Male 1 (eSpeak +m1)": ("espeak", "en-us+m1"),
    "Classic Male 2 (eSpeak +m2)": ("espeak", "en-us+m2"),
    "Classic Male 3 (eSpeak +m3)": ("espeak", "en-us+m3"),
    "Classic UK Male (eSpeak en-gb+m3)": ("espeak", "en-gb+m3"),
}

def get_piper_cmd():
    if shutil.which("piper"):
        return ["piper"]
    local_bin = os.path.expanduser("~/.local/bin/piper")
    if os.path.exists(local_bin):
        return [local_bin]
    return [sys.executable, "-m", "piper"]

def synthesize_to_wav(text, out_wav):
    engine, model_or_voice = VOICES.get(voice_var.get(), ("espeak", "en-us+f3"))
    speed_val = int(speed_var.get())
    volume_val = int(volume_var.get())
    pitch_val = int(pitch_var.get())

    if engine == "piper" and os.path.exists(model_or_voice):
        length_scale = round(175.0 / max(speed_val, 60), 2)
        cmd = get_piper_cmd() + ["--model", model_or_voice, "--length_scale", str(length_scale), "--output_file", out_wav]
        subprocess.run(cmd, input=text.encode("utf-8"), check=True)
    else:
        subprocess.run(
            ["espeak-ng", "-a", str(volume_val), "-v", model_or_voice, "-s", str(speed_val), "-p", str(pitch_val), "-w", out_wav, text],
            check=True
        )

def speak(event=None):
    text = text_entry.get().strip()
    if not text:
        return
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = tmp.name
        synthesize_to_wav(text, tmp_path)
        subprocess.run(["aplay", "-q", tmp_path], check=True)
    except Exception as e:
        messagebox.showerror("Audio Error", str(e))
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)

def save_wav():
    text = text_entry.get().strip()
    if not text:
        messagebox.showwarning("Empty Text", "Type something first before saving.")
        return
    file_path = filedialog.asksaveasfilename(
        defaultextension=".wav",
        filetypes=[("WAV Audio", "*.wav")],
        initialfile="bash-speaker.wav",
        title="Save Speech as WAV"
    )
    if file_path:
        try:
            synthesize_to_wav(text, file_path)
            status_var.set(f"Saved: {os.path.basename(file_path)}")
        except Exception as e:
            messagebox.showerror("Save Error", str(e))

BG = "#161922"
CARD = "#1f2430"
FG = "#f3f4f6"
MUTED = "#9ca3af"
ACCENT = "#22c55e"
BTN_BG = "#2b3142"

root = tk.Tk()
root.title("Bash Speaker")
root.geometry("450x350")
root.resizable(False, False)
root.configure(bg=BG)

style = ttk.Style()
style.theme_use("clam")
style.configure("TFrame", background=BG)
style.configure("TLabel", background=BG, foreground=FG, font=("Sans", 10))
style.configure("Muted.TLabel", background=BG, foreground=MUTED, font=("Sans", 9))
style.configure("TEntry", fieldbackground=CARD, foreground=FG, insertcolor=FG, borderwidth=1)
style.configure("TCombobox", fieldbackground=CARD, background=BTN_BG, foreground=FG, arrowcolor=FG)
style.map("TCombobox", fieldbackground=[("readonly", CARD)], selectbackground=[("readonly", CARD)], selectforeground=[("readonly", FG)])
style.configure("Horizontal.TScale", background=BG, troughcolor=CARD)

frame = ttk.Frame(root, padding=18)
frame.pack(fill="both", expand=True)

ttk.Label(frame, text="Text to speak:").pack(anchor="w")
text_entry = ttk.Entry(frame, font=("Sans", 11))
text_entry.insert(0, "Hello World")
text_entry.pack(fill="x", pady=(5, 12), ipady=4)
text_entry.focus()
text_entry.bind("<Return>", speak)

voice_row = ttk.Frame(frame)
voice_row.pack(fill="x", pady=4)
ttk.Label(voice_row, text="Voice:", width=16).pack(side="left")
voice_names = list(VOICES.keys())
voice_var = tk.StringVar(value=voice_names[0])
ttk.Combobox(voice_row, textvariable=voice_var, values=voice_names, state="readonly", width=30).pack(side="right")

vol_row = ttk.Frame(frame)
vol_row.pack(fill="x", pady=4)
volume_var = tk.IntVar(value=200)
vol_lbl = ttk.Label(vol_row, text="Volume (200%):", width=16)
vol_lbl.pack(side="left")
ttk.Scale(
    vol_row, from_=20, to=200, variable=volume_var, orient="horizontal",
    command=lambda v: vol_lbl.config(text=f"Volume ({int(float(v))}%):")
).pack(side="right", fill="x", expand=True)

speed_row = ttk.Frame(frame)
speed_row.pack(fill="x", pady=4)
speed_var = tk.IntVar(value=175)
speed_lbl = ttk.Label(speed_row, text="Speed (175):", width=16)
speed_lbl.pack(side="left")
ttk.Scale(
    speed_row, from_=80, to=300, variable=speed_var, orient="horizontal",
    command=lambda v: speed_lbl.config(text=f"Speed ({int(float(v))}):")
).pack(side="right", fill="x", expand=True)

pitch_row = ttk.Frame(frame)
pitch_row.pack(fill="x", pady=4)
pitch_var = tk.IntVar(value=50)
pitch_lbl = ttk.Label(pitch_row, text="Pitch (50):", width=16)
pitch_lbl.pack(side="left")
ttk.Scale(
    pitch_row, from_=0, to=99, variable=pitch_var, orient="horizontal",
    command=lambda v: pitch_lbl.config(text=f"Pitch ({int(float(v))}):")
).pack(side="right", fill="x", expand=True)

btn_row = ttk.Frame(frame)
btn_row.pack(fill="x", pady=(14, 6))

tk.Button(btn_row, text="Speak", command=speak, bg=ACCENT, fg="#0f1115", font=("Sans", 10, "bold"), relief="flat", padx=12, pady=6, cursor="hand2").pack(side="left", expand=True, fill="x", padx=(0, 5))
tk.Button(btn_row, text="Save .WAV", command=save_wav, bg=BTN_BG, fg=FG, font=("Sans", 10), relief="flat", padx=12, pady=6, cursor="hand2").pack(side="left", expand=True, fill="x", padx=5)
tk.Button(btn_row, text="Exit", command=root.destroy, bg="#3b262b", fg="#fca5a5", font=("Sans", 10), relief="flat", padx=12, pady=6, cursor="hand2").pack(side="right", expand=True, fill="x", padx=(5, 0))

status_var = tk.StringVar(value="Default: Amy - Female (Natural US)")
ttk.Label(frame, textvariable=status_var, style="Muted.TLabel").pack(anchor="w", pady=(6, 0))

root.mainloop()

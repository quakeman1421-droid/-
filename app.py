"""
NEON VOICE PRO — real-time voice effects for Windows
A lightweight desktop voice processor with virtual-microphone routing.
"""
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import numpy as np
import sounddevice as sd
from scipy.signal import resample_poly

BG = "#090d19"
PANEL = "#111a2c"
PANEL2 = "#17233a"
TEXT = "#eef2ff"
MUTED = "#91a0bb"
PURPLE = "#a78bfa"
GREEN = "#86efac"
RED = "#fb7185"

PRESETS = {
    "Rick-style Scientist": (0.84, 1.65, 1.30, 0.10),
    "Anime Hero":           (1.10, 1.12, 1.40, 0.00),
    "Anime Villain":        (0.89, 1.22, 0.88, 0.00),
    "Cartoon Squeak":       (1.27, 1.12, 1.55, 0.00),
    "Deep Narrator":        (0.78, 1.05, 0.82, 0.00),
    "Retro Robot":          (1.00, 1.20, 1.05, 0.72),
    "Radio Announcer":      (0.96, 1.38, 0.90, 0.05),
    "Clean Voice":          (1.00, 1.00, 1.00, 0.00),
}

class NeonVoice:
    def __init__(self, root):
        self.root = root
        self.root.title("NEON VOICE PRO")
        self.root.geometry("1020x720")
        self.root.minsize(900, 650)
        self.root.configure(bg=BG)
        self.stream = None
        self.running = False
        self.audio_lock = threading.Lock()
        self.params = {"pitch": 0.84, "drive": 1.65, "bright": 1.30, "robot": 0.10,
                       "gain": 1.0, "noise_gate": 0.0}
        self.meter_peak = 0.0
        self.last_error = ""
        self.build()
        self.refresh_devices()
        self.root.after(80, self.update_meter)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def txt(self, parent, text, size=10, color=TEXT, bold=False, **kw):
        return tk.Label(parent, text=text, bg=parent.cget("bg"), fg=color,
                        font=("Segoe UI", size, "bold" if bold else "normal"), **kw)

    def build(self):
        top = tk.Frame(self.root, bg=BG)
        top.pack(fill="x", padx=28, pady=(22, 14))
        self.txt(top, "NEON", 28, PURPLE, True).pack(side="left")
        self.txt(top, "VOICE", 28, TEXT, True).pack(side="left", padx=(7, 0))
        self.txt(top, "PRO  /  REAL-TIME AUDIO STUDIO", 9, MUTED, True).pack(side="right", pady=17)

        self.status = tk.Label(self.root, text="●  STANDBY  —  select your devices",
                               bg="#142039", fg=GREEN, anchor="w", padx=16, pady=12,
                               font=("Segoe UI", 10, "bold"))
        self.status.pack(fill="x", padx=28, pady=(0, 18))

        content = tk.Frame(self.root, bg=BG)
        content.pack(fill="both", expand=True, padx=28)
        left = tk.Frame(content, bg=PANEL, padx=20, pady=20)
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        right = tk.Frame(content, bg=PANEL, padx=20, pady=20, width=340)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)

        self.txt(left, "VOICE LIBRARY", 11, PURPLE, True).pack(anchor="w")
        self.preset = tk.StringVar(value="Rick-style Scientist")
        self.preset_box = ttk.Combobox(left, textvariable=self.preset,
                    values=list(PRESETS), state="readonly", font=("Segoe UI", 11))
        self.preset_box.pack(fill="x", pady=(9, 20))
        self.preset_box.bind("<<ComboboxSelected>>", self.load_preset)

        self.txt(left, "INPUT  /  MICROPHONE", 9, MUTED, True).pack(anchor="w")
        self.input_var = tk.StringVar()
        self.input_box = ttk.Combobox(left, textvariable=self.input_var, state="readonly")
        self.input_box.pack(fill="x", pady=(7, 15))
        self.txt(left, "OUTPUT  /  VIRTUAL CABLE OR HEADPHONES", 9, MUTED, True).pack(anchor="w")
        self.output_var = tk.StringVar()
        self.output_box = ttk.Combobox(left, textvariable=self.output_var, state="readonly")
        self.output_box.pack(fill="x", pady=(7, 10))
        tk.Button(left, text="↻  SCAN AUDIO DEVICES", command=self.refresh_devices,
                  bg=PANEL2, fg=TEXT, activebackground="#263a5e", relief="flat",
                  padx=12, pady=9, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 20))

        self.txt(left, "QUICK ROUTING GUIDE", 10, PURPLE, True).pack(anchor="w")
        guide = (
            "1   Choose your physical microphone as INPUT.\n"
            "2   Install VB-CABLE, then choose 'CABLE Input' as OUTPUT.\n"
            "3   In Discord / your game, select 'CABLE Output' as microphone.\n"
            "4   Press START PROCESSING and check the app's mic test."
        )
        self.txt(left, guide, 9, TEXT, justify="left", line spacing=7).pack(anchor="w", pady=(9, 16))
        self.txt(left, "TIP", 9, GREEN, True).pack(anchor="w")
        self.txt(left, "Use headphones to prevent speaker audio feeding back into the mic.",
                 9, MUTED, wraplength=500, justify="left").pack(anchor="w", pady=(4, 0))

        self.txt(right, "VOICE ENGINE", 11, PURPLE, True).pack(anchor="w", pady=(0, 14))
        self.vars = {
            "pitch": tk.DoubleVar(value=self.params["pitch"]),
            "drive": tk.DoubleVar(value=self.params["drive"]),
            "bright": tk.DoubleVar(value=self.params["bright"]),
            "robot": tk.DoubleVar(value=self.params["robot"]),
            "gain": tk.DoubleVar(value=self.params["gain"]),
            "noise_gate": tk.DoubleVar(value=self.params["noise_gate"]),
        }
        self.add_slider(right, "PITCH CHARACTER", "pitch", 0.70, 1.35, "{:.2f}×")
        self.add_slider(right, "SATURATION", "drive", 1.0, 2.5, "{:.2f}")
        self.add_slider(right, "BRIGHTNESS", "bright", 0.5, 1.8, "{:.2f}")
        self.add_slider(right, "ROBOT MODULATION", "robot", 0.0, 1.0, "{:.2f}")
        self.add_slider(right, "OUTPUT GAIN", "gain", 0.3, 1.8, "{:.2f}×")
        self.add_slider(right, "NOISE GATE", "noise_gate", 0.0, 0.08, "{:.3f}")

        self.start_button = tk.Button(right, text="▶   START PROCESSING", command=self.toggle,
                    bg="#8b5cf6", fg="white", activebackground="#7c3aed", relief="flat",
                    pady=14, font=("Segoe UI", 11, "bold"))
        self.start_button.pack(fill="x", pady=(20, 8))
        tk.Button(right, text="RESET CURRENT PRESET", command=self.load_preset,
                  bg=PANEL2, fg=TEXT, activebackground="#263a5e", relief="flat",
                  pady=10, font=("Segoe UI", 9, "bold")).pack(fill="x")
        self.meter = self.txt(right, "INPUT  ▱ ▱ ▱ ▱ ▱ ▱ ▱ ▱ ▱ ▱", 9, GREEN, True)
        self.meter.pack(anchor="w", pady=(22, 0))

        footer = tk.Frame(self.root, bg=BG)
        footer.pack(fill="x", padx=28, pady=14)
        self.txt(footer, "NEON VOICE PRO  •  Local audio processing  •  No audio uploaded",
                 8, MUTED).pack(side="left")
        self.txt(footer, "Character-inspired presets; not exact voice replicas",
                 8, MUTED).pack(side="right")

    def add_slider(self, parent, label, key, low, high, fmt):
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill="x", pady=6)
        head = tk.Frame(row, bg=PANEL)
        head.pack(fill="x")
        self.txt(head, label, 8, TEXT, True).pack(side="left")
        value_label = self.txt(head, fmt.format(self.vars[key].get()), 8, PURPLE, True)
        value_label.pack(side="right")
        scale = ttk.Scale(row, from_=low, to=high, variable=self.vars[key],
                          orient="horizontal", command=lambda _v, k=key, l=value_label, f=fmt:
                          self.slider_changed(k, l, f))
        scale.pack(fill="x", pady=(5, 0))
        self.vars[key].trace_add("write", lambda *_args, k=key, l=value_label, f=fmt:
                                 self.slider_changed(k, l, f))

    def slider_changed(self, key, label, fmt):
        value = float(self.vars[key].get())
        label.config(text=fmt.format(value))
        with self.audio_lock:
            self.params[key] = value

    def refresh_devices(self):
        try:
            devs = sd.query_devices()
            inputs, outputs = [], []
            for i, d in enumerate(devs):
                label = f"{i} | {d['name']}"
                if d["max_input_channels"] > 0:
                    inputs.append(label)
                if d["max_output_channels"] > 0:
                    outputs.append(label)
            old_in, old_out = self.input_var.get(), self.output_var.get()
            self.input_box["values"] = inputs
            self.output_box["values"] = outputs
            self.input_var.set(old_in if old_in in inputs else (inputs[0] if inputs else ""))
            self.output_var.set(old_out if old_out in outputs else (outputs[0] if outputs else ""))
            self.status.config(text=f"●  {len(inputs)} INPUTS FOUND  /  {len(outputs)} OUTPUTS FOUND",
                               fg=GREEN)
        except Exception as exc:
            messagebox.showerror("Device scan failed", str(exc))

    def load_preset(self, _event=None):
        p = PRESETS.get(self.preset.get(), PRESETS["Clean Voice"])
        for key, value in zip(("pitch", "drive", "bright", "robot"), p):
            self.vars[key].set(value)

    @staticmethod
    def device_index(value):
        return int(value.split("|", 1)[0].strip())

    def start(self):
        if not self.input_var.get() or not self.output_var.get():
            raise RuntimeError("Choose both an input microphone and an output device.")
        in_id, out_id = self.device_index(self.input_var.get()), self.device_index(self.output_var.get())
        in_dev, out_dev = sd.query_devices(in_id), sd.query_devices(out_id)
        channels = 1 if min(in_dev["max_input_channels"], out_dev["max_output_channels"]) == 1 else 2
        # Pick a common rate supported by the selected endpoints.
        candidates = [48000, 44100, int(out_dev["default_samplerate"]), int(in_dev["default_samplerate"])]
        samplerate = None
        for rate in dict.fromkeys(candidates):
            try:
                sd.check_input_settings(device=in_id, channels=channels, samplerate=rate)
                sd.check_output_settings(device=out_id, channels=channels, samplerate=rate)
                samplerate = rate
                break
            except Exception:
                continue
        if samplerate is None:
            raise RuntimeError("No common sample rate found for these devices. Try another output device.")
        self.stream = sd.Stream(device=(in_id, out_id), samplerate=samplerate,
            channels=(channels, channels), dtype="float32", blocksize=1024,
            latency="low", callback=self.audio_callback)
        self.stream.start()
        self.running = True
        self.start_button.config(text="■   STOP PROCESSING", bg="#e34d70")
        self.status.config(text=f"●  LIVE  —  {samplerate} Hz  /  {channels} channel(s)",
                           fg=GREEN)

    def audio_callback(self, indata, outdata, frames, time_info, status):
        if status:
            self.last_error = str(status)
        with self.audio_lock:
            p = self.params.copy()
        x = indata.astype(np.float32, copy=False)
        # Optional soft noise gate.
        if p["noise_gate"] > 0:
            level = np.sqrt(np.mean(x*x) + 1e-12)
            if level < p["noise_gate"]:
                x = x * 0.0
        y = x.copy()
        # Pitch-character control via resampling. This is intentionally lightweight;
        # it shifts pitch and also changes some formant/timing characteristics.
        ratio = max(0.70, min(1.35, p["pitch"]))
        if abs(ratio - 1.0) > 0.012:
            up = max(1, int(round(ratio * 100)))
            z = resample_poly(y, up, 100, axis=0)
            if len(z) >= frames:
                y = z[:frames]
            else:
                y = np.pad(z, ((0, frames-len(z)), (0, 0)))
        if abs(p["bright"] - 1.0) > 0.01:
            # One-pole low-pass split, then adjust high-frequency component.
            alpha = 0.10
            low = np.empty_like(y)
            prev = np.zeros(y.shape[1], dtype=np.float32)
            for n in range(len(y)):
                prev += alpha * (y[n] - prev)
                low[n] = prev
            y = low + (y - low) * p["bright"]
        if p["robot"] > 0.001:
            # Smooth amplitude modulation; phase remains continuous by using stream time.
            t = np.arange(frames, dtype=np.float32) / max(1, self.stream.samplerate)
            carrier = (0.68 + 0.32 * np.sin(2*np.pi*32*t))[:, None]
            y = y * (1.0 - p["robot"]) + y * carrier * p["robot"]
        y = np.tanh(y * p["drive"]) / max(1.0, np.tanh(p["drive"]))
        y *= p["gain"]
        np.clip(y, -0.98, 0.98, out=y)
        outdata[:] = y
        peak = float(np.max(np.abs(indata))) if indata.size else 0.0
        self.meter_peak = max(self.meter_peak * 0.82, peak)

    def update_meter(self):
        n = min(10, int(self.meter_peak * 15))
        self.meter.config(text="INPUT  " + "▰ "*n + "▱ "*(10-n))
        self.root.after(80, self.update_meter)

    def stop(self):
        if self.stream is not None:
            try:
                self.stream.stop()
                self.stream.close()
            except Exception:
                pass
            self.stream = None
        self.running = False
        self.start_button.config(text="▶   START PROCESSING", bg="#8b5cf6")
        self.status.config(text="●  STANDBY  —  select your devices", fg=GREEN)

    def toggle(self):
        if self.running:
            self.stop()
            return
        try:
            self.start()
        except Exception as exc:
            self.stop()
            messagebox.showerror("Audio engine could not start", str(exc))

    def close(self):
        self.stop()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = NeonVoice(root)
    root.mainloop()

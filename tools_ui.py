"""Transkript düzenleyici ve Whisper model yöneticisi."""

import os
import queue
import re
import shutil
import subprocess
import tkinter as tk
from tempfile import mkdtemp
from pathlib import Path
from threading import Thread
from tkinter import messagebox, ttk

from engine import APP_DIR, MODELS, MODEL_MIB, find_tool, model_location


class TranscriptEditor:
    def __init__(self, parent, folder, video):
        self.folder = folder
        self.video = video
        self.player = None
        self.current = None
        self.rows = []
        data = (folder / "transkript.srt").read_text(encoding="utf-8-sig")
        for block in re.split(r"\n\s*\n", data.strip()):
            if not block:
                continue
            lines = block.splitlines()
            if len(lines) < 3 or not re.fullmatch(r"\d{2,}:\d\d:\d\d,\d{3} --> \d{2,}:\d\d:\d\d,\d{3}", lines[1]):
                raise ValueError("Altyazı zaman damgası okunamadı.")
            self.rows.append((*lines[1].split(" --> "), " ".join(lines[2:])))
        self.window = tk.Toplevel(parent)
        self.window.title("Vidtips · Transkript")
        self.window.geometry("720x470")
        self.window.protocol("WM_DELETE_WINDOW", self.close)
        self.query = tk.StringVar()
        self.text = tk.StringVar()
        self.status = tk.StringVar()
        form = ttk.Frame(self.window, padding=12)
        form.pack(fill="both", expand=True)
        ttk.Label(form, text="Transkriptte ara").pack(anchor="w")
        ttk.Entry(form, textvariable=self.query).pack(fill="x")
        body = ttk.Frame(form)
        body.pack(fill="both", expand=True, pady=8)
        self.table = ttk.Treeview(body, columns=("time", "text"), show="headings", selectmode="browse")
        self.table.heading("time", text="Başlangıç")
        self.table.heading("text", text="Konuşma")
        self.table.column("time", width=115, stretch=False)
        scroll = ttk.Scrollbar(body, command=self.table.yview)
        self.table.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.table.pack(fill="both", expand=True)
        self.table.bind("<<TreeviewSelect>>", self.select)
        self.table.bind("<Double-1>", lambda _: self.play())
        ttk.Label(form, text="Seçili satırı düzenle").pack(anchor="w")
        self.entry = ttk.Entry(form, textvariable=self.text, state="disabled")
        self.entry.pack(fill="x")
        actions = ttk.Frame(form)
        actions.pack(fill="x", pady=8)
        ttk.Button(actions, text="Bu saniyeden oynat", command=self.play).pack(side="left")
        ttk.Button(actions, text="Düzenlenmiş TXT/SRT kaydet", command=self.save).pack(side="right")
        ttk.Label(form, textvariable=self.status, wraplength=680).pack(anchor="w")
        self.query.trace_add("write", lambda *_: self.refresh())
        self.text.trace_add("write", lambda *_: self.change())
        self.refresh()

    def refresh(self):
        self.current = None
        self.entry.configure(state="disabled")
        self.table.delete(*self.table.get_children())
        query = self.query.get().casefold()
        for index, (start, _, text) in enumerate(self.rows):
            if query in text.casefold() or query in start:
                self.table.insert("", "end", iid=str(index), values=(start, text))

    def select(self, _event):
        selected = self.table.selection()
        self.current = None
        if selected:
            index = int(selected[0])
            self.text.set(self.rows[index][2])
            self.current = index
            self.entry.configure(state="normal")

    def change(self):
        if self.current is None:
            return
        start, end, _ = self.rows[self.current]
        text = self.text.get()
        self.rows[self.current] = (start, end, text)
        self.table.set(str(self.current), "text", text)

    def stop_player(self):
        if self.player and self.player.poll() is None:
            self.player.terminate()
        self.player = None

    def play(self):
        if self.current is None:
            return
        player = find_tool("ffplay")
        if not player or not self.video.is_file():
            self.status.set("Oynatma için FFplay ve kaynak video gerekiyor.")
            return
        start = self.rows[self.current][0].replace(",", ".")
        try:
            self.stop_player()
            self.player = subprocess.Popen(
                [player, "-loglevel", "error", "-autoexit", "-window_title", "Vidtips",
                 "-protocol_whitelist", "file", "-ss", start, "-i", os.fspath(self.video)],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            self.status.set(f"Oynatma başlangıcı {start}")
        except OSError as exc:
            self.status.set(str(exc))

    def save(self):
        rows = [(start, end, text.strip()) for start, end, text in self.rows if text.strip()]
        try:
            folder = Path(mkdtemp(prefix="duzenlenmis_", dir=self.folder))
            try:
                (folder / "transkript.txt").write_text(
                    "".join(f"[{start.replace(',', '.')}] {text}\n" for start, _, text in rows), encoding="utf-8")
                (folder / "transkript.srt").write_text(
                    "".join(f"{n}\n{start} --> {end}\n{text}\n\n" for n, (start, end, text) in enumerate(rows, 1)),
                    encoding="utf-8",
                )
            except OSError:
                shutil.rmtree(folder, ignore_errors=True)
                raise
        except OSError as exc:
            self.status.set(f"Kaydedilemedi. {exc}")
        else:
            self.status.set(f"Kaydedildi · {folder.name}")

    def close(self):
        self.stop_player()
        self.window.destroy()


class ModelManager:
    def __init__(self, parent, task_running, finished):
        self.task_running = task_running
        self.finished = finished
        self.busy = False
        self.events = queue.SimpleQueue()
        self.window = tk.Toplevel(parent)
        self.window.title("Vidtips · Whisper modelleri")
        self.window.protocol("WM_DELETE_WINDOW", self.close)
        self.selected = tk.StringVar(value="base")
        self.message = tk.StringVar()
        self.statuses = {}
        panel = ttk.Frame(self.window, padding=14)
        panel.pack(fill="both", expand=True)
        for name in MODELS:
            status = tk.StringVar(value="Kontrol ediliyor…")
            self.statuses[name] = status
            row = ttk.Frame(panel)
            row.pack(fill="x", pady=3)
            ttk.Radiobutton(row, text=f"{name} · yaklaşık {MODEL_MIB[name]} MiB", value=name,
                            variable=self.selected, width=25).pack(side="left")
            ttk.Label(row, textvariable=status).pack(side="left", padx=10)
        buttons = ttk.Frame(panel)
        buttons.pack(fill="x", pady=10)
        ttk.Button(buttons, text="İndir", command=lambda: self.act("download")).pack(side="left")
        ttk.Button(buttons, text="Kaldır", command=lambda: self.act("remove")).pack(side="left", padx=8)
        ttk.Label(panel, textvariable=self.message, wraplength=400).pack(anchor="w")
        self.begin("refresh", self.selected.get())

    def act(self, action):
        if self.busy or self.task_running():
            self.message.set("Devam eden işlemin bitmesini bekleyin.")
            return
        name = self.selected.get()
        if action == "remove" and not messagebox.askyesno(
            "Modeli kaldır", f"{name} modeli bu cihazdan kaldırılsın mı?", parent=self.window,
        ):
            return
        self.begin(action, name)

    def begin(self, action, name):
        self.busy = True
        self.message.set("İndiriliyor…" if action == "download" else "Kontrol ediliyor…")
        Thread(target=self.worker, args=(action, name), daemon=True).start()
        self.window.after(100, self.poll)

    def worker(self, action, name):
        error = ""
        statuses = {}
        try:
            if action == "download":
                model_location(name, download=True)
            elif action == "remove":
                from faster_whisper.utils import _MODELS

                cache = APP_DIR / "modeller" / ("models--" + _MODELS[name].replace("/", "--"))
                if cache.is_dir():
                    shutil.rmtree(cache)
        except Exception as exc:
            error = str(exc)
        try:
            statuses = {key: bool(model_location(key)) for key in MODELS}
        except Exception as exc:
            error = error or str(exc)
        self.events.put((statuses, error, action))

    def poll(self):
        try:
            statuses, error, action = self.events.get_nowait()
        except queue.Empty:
            self.window.after(100, self.poll)
            return
        for key, variable in self.statuses.items():
            variable.set("Çevrimdışı hazır" if statuses.get(key) else "İndirilmemiş" if key in statuses else "Bilinmiyor")
        self.busy = False
        self.message.set(error or ("Model listesi güncellendi." if action != "refresh" else ""))
        self.finished()

    def close(self):
        if not self.busy:
            self.window.destroy()

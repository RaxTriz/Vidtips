"""Windows için Türkçe Tkinter arayüzü."""

import os
import queue
import subprocess
import tkinter as tk
from pathlib import Path
from threading import Thread
from tkinter import filedialog, messagebox, ttk

from engine import APP_DIR, MODELS, VIDEO_TYPES, AnalysisError, Job, Transcriber, analyze, read_source


LANGUAGES = {"Otomatik": None, "Türkçe": "tr", "İngilizce": "en"}


class App:
    def __init__(self, root):
        self.root = root
        root.title("Yerel Video Analizi")
        root.minsize(620, 390)
        root.protocol("WM_DELETE_WINDOW", self.close)
        ttk.Style(root).configure(".", font=("Segoe UI", 10))
        self.events = queue.Queue()
        self.working = False
        self.output = None
        self.transcriber = Transcriber()

        self.source = tk.StringVar()
        self.target = tk.StringVar(value=str(APP_DIR / "sonuclar"))
        self.frames = tk.BooleanVar(value=True)
        self.transcript = tk.BooleanVar(value=True)
        self.interval = tk.StringVar(value="10")
        self.model = tk.StringVar(value="base")
        self.language = tk.StringVar(value="Otomatik")
        self.status = tk.StringVar(value="Hazır")
        self.percent = tk.StringVar()

        root.columnconfigure(0, weight=1)
        panel = ttk.Frame(root, padding=20)
        panel.grid(sticky="nsew")
        panel.columnconfigure(0, weight=1)
        row = ttk.Frame(panel)
        row.grid(row=0, sticky="ew")
        row.columnconfigure(0, weight=1)
        ttk.Label(row, text="Video bağlantısı veya yerel dosya").grid(sticky="w")
        self.source_entry = ttk.Entry(row, textvariable=self.source)
        self.source_entry.grid(row=1, column=0, sticky="ew", pady=(4, 0))
        ttk.Button(row, text="Video seç…", command=self.choose_source).grid(row=1, column=1, padx=(8, 0))
        ttk.Label(row, text="Sonuç klasörü").grid(row=2, sticky="w", pady=(12, 0))
        ttk.Entry(row, textvariable=self.target).grid(row=3, column=0, sticky="ew", pady=(4, 0))
        ttk.Button(row, text="Klasör seç…", command=self.choose_target).grid(row=3, column=1, padx=(8, 0))

        options = ttk.LabelFrame(panel, text="Analiz seçenekleri", padding=10)
        options.grid(row=1, sticky="ew", pady=14)
        options.columnconfigure(1, weight=1)
        ttk.Checkbutton(options, text="JPG kareler", variable=self.frames,
                        command=self.update_options).grid(row=0, column=0, sticky="w")
        frame_row = ttk.Frame(options)
        frame_row.grid(row=0, column=1, sticky="w", padx=12)
        ttk.Label(frame_row, text="Aralık (sn)").pack(side="left")
        self.interval_input = ttk.Spinbox(frame_row, textvariable=self.interval,
                                          from_=1, to=3600, width=6)
        self.interval_input.pack(side="left", padx=7)
        ttk.Checkbutton(options, text="TXT / SRT transkript", variable=self.transcript,
                        command=self.update_options).grid(row=1, column=0, sticky="w", pady=(8, 0))
        whisper_row = ttk.Frame(options)
        whisper_row.grid(row=1, column=1, sticky="w", padx=12, pady=(8, 0))
        ttk.Label(whisper_row, text="Model").pack(side="left")
        self.model_input = ttk.Combobox(whisper_row, textvariable=self.model, values=MODELS, width=7)
        self.model_input.pack(side="left", padx=(7, 12))
        ttk.Label(whisper_row, text="Dil").pack(side="left")
        self.language_input = ttk.Combobox(
            whisper_row, textvariable=self.language, values=tuple(LANGUAGES), width=10,
        )
        self.language_input.pack(side="left", padx=7)

        buttons = ttk.Frame(panel)
        buttons.grid(row=2, sticky="ew")
        self.start_button = ttk.Button(buttons, text="Başlat", command=self.start)
        self.start_button.pack(side="left")
        self.open_button = ttk.Button(buttons, text="Sonucu aç", command=self.open_output, state="disabled")
        self.open_button.pack(side="left", padx=8)
        self.progress_bar = ttk.Progressbar(panel, maximum=100)
        self.progress_bar.grid(row=3, sticky="ew", pady=(14, 4))
        ttk.Label(panel, textvariable=self.percent).grid(row=4, sticky="e")
        self.status_label = ttk.Label(panel, textvariable=self.status, wraplength=520, justify="left")
        self.status_label.grid(row=5, sticky="ew")
        panel.bind("<Configure>", lambda event: self.status_label.configure(wraplength=event.width - 42))
        self.update_options()
        self.source_entry.focus_set()
        root.after(80, self.poll)

    def choose_source(self):
        suffixes = " ".join("*" + suffix for suffix in sorted(VIDEO_TYPES))
        selected = filedialog.askopenfilename(
            parent=self.root, title="Video seç", filetypes=[("Video dosyaları", suffixes)],
        )
        if selected:
            self.source.set(selected)

    def choose_target(self):
        selected = filedialog.askdirectory(parent=self.root, title="Sonuç klasörünü seç")
        if selected:
            self.target.set(selected)

    def update_options(self):
        self.interval_input.configure(state="normal" if self.frames.get() else "disabled")
        state = "readonly" if self.transcript.get() else "disabled"
        self.model_input.configure(state=state)
        self.language_input.configure(state=state)

    def start(self):
        if self.working:
            return
        try:
            source = read_source(self.source.get())
            interval = int(self.interval.get()) if self.frames.get() else 10
            if not 1 <= interval <= 3600:
                raise ValueError
            if not self.target.get().strip():
                raise AnalysisError("Bir sonuç klasörü seçin.")
            job = Job(source, Path(self.target.get().strip()).expanduser().resolve(), self.frames.get(),
                      self.transcript.get(), interval, self.model.get(), LANGUAGES[self.language.get()])
            if isinstance(source, Path) and not (job.frames or job.transcript):
                raise AnalysisError("Yerel video için en az bir analiz seçeneğini işaretleyin.")
        except ValueError:
            messagebox.showwarning("Kare aralığı", "1 ile 3600 arasında tam sayı girin.", parent=self.root)
            return
        except (AnalysisError, OSError, RuntimeError) as exc:
            messagebox.showwarning("Girişi kontrol edin", str(exc), parent=self.root)
            return
        self.working = True
        self.output = None
        self.start_button.configure(state="disabled")
        self.open_button.configure(state="disabled")
        self.show_progress(None, "Hazırlanıyor…")
        Thread(target=self.run_job, args=(job,), daemon=True).start()

    def run_job(self, job):
        try:
            notes = analyze(job, self.transcriber,
                            lambda percent, label: self.events.put(("progress", (percent, label))),
                            lambda path: self.events.put(("output", path)))
        except subprocess.TimeoutExpired:
            self.events.put(("error", "FFprobe zaman aşımına uğradı. Dosyayı ve sürücüyü kontrol edin."))
        except OSError as exc:
            self.events.put(("error", f"Dosyaya veya araca erişilemedi. Boş alanı ve klasör izinlerini kontrol edin.\n\n{exc}"))
        except AnalysisError as exc:
            self.events.put(("error", str(exc)))
        except Exception as exc:
            self.events.put(("error", f"İşlem tamamlanamadı.\n\n{type(exc).__name__}: {exc}"))
        else:
            self.events.put(("done", notes))

    def poll(self):
        while True:
            try:
                kind, value = self.events.get_nowait()
            except queue.Empty:
                break
            if kind == "progress":
                self.show_progress(*value)
            elif kind == "output":
                self.output = value
            else:
                self.working = False
                self.start_button.configure(state="normal")
                if self.output:
                    self.open_button.configure(state="normal")
                if kind == "done":
                    self.show_progress(100, value)
                else:
                    self.show_progress(0, "İşlem durdu.")
                    if self.output:
                        value += "\n\nOluşan dosyaları Sonucu aç düğmesiyle inceleyebilirsiniz."
                    messagebox.showerror("İşlem hatası", value, parent=self.root)
        self.root.after(80, self.poll)

    def show_progress(self, percent, label):
        self.status.set(label)
        self.percent.set("" if percent is None else f"%{percent}")
        if percent is None:
            if str(self.progress_bar["mode"]) != "indeterminate":
                self.progress_bar.configure(mode="indeterminate")
                self.progress_bar.start(12)
        else:
            if str(self.progress_bar["mode"]) == "indeterminate":
                self.progress_bar.stop()
            self.progress_bar.configure(mode="determinate", value=percent)

    def open_output(self):
        if self.output:
            try:
                os.startfile(str(self.output))
            except OSError as exc:
                messagebox.showerror("Klasör açılamadı", str(exc), parent=self.root)

    def close(self):
        if self.working:
            messagebox.showinfo("İşlem sürüyor", "Pencereyi kapatmadan önce işlemin bitmesini bekleyin.",
                                parent=self.root)
        else:
            self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()

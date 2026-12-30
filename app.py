"""Windows için Türkçe Tkinter arayüzü."""

import os
import queue
import subprocess
import tkinter as tk
import webbrowser
from pathlib import Path
from threading import Thread
from tkinter import filedialog, messagebox, ttk

from engine import (APP_DIR, AUDIO_TYPES, MODELS, VIDEO_QUALITIES, VIDEO_TYPES, AnalysisError, BlerpLink, Job, Transcriber,
                    analyze, read_source, remember_results_dir, saved_results_dir)
from tools_ui import ModelManager, TranscriptEditor


LANGUAGES = {"Otomatik": None, "Türkçe": "tr", "İngilizce": "en"}
DOWNLOAD_QUALITIES = {f"{resolution}p": resolution for resolution in VIDEO_QUALITIES if resolution}
DOWNLOAD_QUALITIES["En yüksek"] = None


class App:
    def __init__(self, root):
        self.root = root
        root.title("Vidtips")
        icon = APP_DIR / "Vidtips.ico"
        if icon.is_file():
            root.iconbitmap(default=str(icon))
        root.minsize(760, 580)
        root.protocol("WM_DELETE_WINDOW", self.close)
        ttk.Style(root).configure(".", font=("Segoe UI", 10))
        self.events = queue.Queue()
        self.working = False
        self.output = None
        self.transcriber = Transcriber()
        self.jobs = {}
        self.pending = queue.SimpleQueue()
        self.active = None
        self.model_manager = None

        self.source = tk.StringVar()
        self.target = tk.StringVar(value=str(saved_results_dir()))
        self.download_quality = tk.StringVar(value="720p")
        self.frames = tk.BooleanVar(value=True)
        self.transcript = tk.BooleanVar(value=True)
        self.interval = tk.StringVar(value="10")
        self.frame_mode = tk.StringVar(value="Zaman aralığı")
        self.frame_format = tk.StringVar(value="JPG")
        self.quality = tk.IntVar(value=80)
        self.vocabulary = tk.StringVar()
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
        ttk.Label(row, text="Bağlantı veya yerel video/ses dosyası").grid(sticky="w")
        self.source_entry = ttk.Entry(row, textvariable=self.source)
        self.source_entry.grid(row=1, column=0, sticky="ew", pady=(4, 0))
        ttk.Button(row, text="Dosya seç…", command=self.choose_source).grid(row=1, column=1, padx=(8, 0))
        ttk.Label(row, text="Sonuç klasörü").grid(row=2, sticky="w", pady=(12, 0))
        ttk.Entry(row, textvariable=self.target).grid(row=3, column=0, sticky="ew", pady=(4, 0))
        ttk.Button(row, text="Klasör seç…", command=self.choose_target).grid(row=3, column=1, padx=(8, 0))
        quality_row = ttk.Frame(row)
        quality_row.grid(row=4, columnspan=2, sticky="w", pady=(8, 0))
        ttk.Label(quality_row, text="Video indirme kalitesi").pack(side="left")
        ttk.Combobox(quality_row, textvariable=self.download_quality, values=tuple(DOWNLOAD_QUALITIES),
                     state="readonly", width=10).pack(side="left", padx=8)
        ttk.Label(quality_row, text="Bağlantılar için").pack(side="left")

        options = ttk.LabelFrame(panel, text="Analiz seçenekleri", padding=10)
        options.grid(row=1, sticky="ew", pady=14)
        options.columnconfigure(1, weight=1)
        ttk.Checkbutton(options, text="Kareler", variable=self.frames,
                        command=self.update_options).grid(row=0, column=0, sticky="w")
        frame_row = ttk.Frame(options)
        frame_row.grid(row=0, column=1, sticky="w", padx=12)
        self.mode_input = ttk.Combobox(frame_row, textvariable=self.frame_mode,
                                      values=("Zaman aralığı", "Sahne değişimi"), width=15)
        self.mode_input.pack(side="left", padx=(0, 8))
        self.mode_input.bind("<<ComboboxSelected>>", lambda _: self.update_options())
        ttk.Label(frame_row, text="Aralık (sn)").pack(side="left")
        self.interval_input = ttk.Spinbox(frame_row, textvariable=self.interval,
                                          from_=1, to=3600, width=6)
        self.interval_input.pack(side="left", padx=7)
        self.format_input = ttk.Combobox(frame_row, textvariable=self.frame_format, values=("JPG", "PNG"), width=5)
        self.format_input.pack(side="left", padx=4)
        self.format_input.bind("<<ComboboxSelected>>", lambda _: self.update_options())
        ttk.Label(frame_row, text="Kalite").pack(side="left", padx=(8, 0))
        self.quality_input = ttk.Scale(frame_row, from_=1, to=100, length=88,
                                       command=lambda value: self.quality.set(round(float(value))))
        self.quality_input.set(self.quality.get())
        self.quality_input.pack(side="left", padx=4)
        ttk.Label(frame_row, textvariable=self.quality, width=3).pack(side="left")
        self.frame_hint = ttk.Label(options)
        self.frame_hint.grid(row=2, column=1, sticky="w", padx=12, pady=(6, 0))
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
        ttk.Label(options, text="Terimler / özel adlar").grid(row=3, column=0, sticky="w", pady=(8, 0))
        self.vocabulary_input = ttk.Entry(options, textvariable=self.vocabulary)
        self.vocabulary_input.grid(row=3, column=1, sticky="ew", padx=12, pady=(8, 0))

        buttons = ttk.Frame(panel)
        buttons.grid(row=2, sticky="ew")
        self.start_button = ttk.Button(buttons, text="Kuyruğa ekle", command=self.start)
        self.start_button.pack(side="left")
        self.open_button = ttk.Button(buttons, text="Sonucu aç", command=self.open_output, state="disabled")
        self.open_button.pack(side="left", padx=8)
        self.edit_button = ttk.Button(buttons, text="Transkripti düzenle", command=self.edit_transcript, state="disabled")
        self.edit_button.pack(side="left", padx=(0, 8))
        ttk.Button(buttons, text="Modeller", command=self.open_models).pack(side="right")
        self.progress_bar = ttk.Progressbar(panel, maximum=100)
        self.progress_bar.grid(row=3, sticky="ew", pady=(14, 4))
        ttk.Label(panel, textvariable=self.percent).grid(row=4, sticky="e")
        self.status_label = ttk.Label(panel, textvariable=self.status, wraplength=520, justify="left")
        self.status_label.grid(row=5, sticky="ew")
        self.job_list = ttk.Treeview(panel, columns=("source", "status"), show="headings", height=5, selectmode="browse")
        self.job_list.heading("source", text="Video")
        self.job_list.heading("status", text="Durum")
        self.job_list.column("status", width=140, stretch=False)
        self.job_list.grid(row=6, sticky="ew", pady=(12, 4))
        self.job_list.bind("<<TreeviewSelect>>", lambda _: self.update_selection())
        controls = ttk.Frame(panel)
        controls.grid(row=7, sticky="ew")
        ttk.Button(controls, text="Bekleyen işi iptal et", command=self.cancel_pending).pack(side="left")
        ttk.Button(controls, text="Yeniden dene", command=self.retry_job).pack(side="left", padx=8)
        panel.bind("<Configure>", lambda event: self.status_label.configure(wraplength=event.width - 42))
        self.update_options()
        self.source_entry.focus_set()
        root.after(80, self.poll)

    def choose_source(self):
        suffixes = " ".join("*" + suffix for suffix in sorted(VIDEO_TYPES | AUDIO_TYPES))
        selected = filedialog.askopenfilenames(
            parent=self.root, title="Video veya ses dosyası seç", filetypes=[("Video ve ses dosyaları", suffixes)],
        )
        if len(selected) == 1:
            self.source.set(selected[0])
        elif selected:
            self.enqueue_sources(selected)

    def choose_target(self):
        current = Path(self.target.get()).expanduser()
        selected = filedialog.askdirectory(parent=self.root, title="Sonuç klasörünü seç",
                                           initialdir=str(current) if current.is_dir() else str(APP_DIR))
        if selected:
            self.target.set(selected)
            try:
                remember_results_dir(Path(selected))
            except OSError as exc:
                self.status.set(f"Sonuç klasörü bu oturumda kullanılacak. Tercih kaydedilemedi: {exc}")

    def update_options(self):
        frames = self.frames.get()
        self.interval_input.configure(state="normal" if frames and self.frame_mode.get() == "Zaman aralığı" else "disabled")
        self.mode_input.configure(state="readonly" if frames else "disabled")
        self.format_input.configure(state="readonly" if frames else "disabled")
        self.quality_input.configure(state="normal" if frames else "disabled")
        hint = "PNG'de kalite çözünürlüğü ayarlar." if self.frame_format.get() == "PNG" else "JPG'de kalite sıkıştırmayı ayarlar."
        self.frame_hint.configure(text=f"{hint} Kare başına en fazla 1 MB." if frames else "")
        state = "readonly" if self.transcript.get() else "disabled"
        self.model_input.configure(state=state)
        self.language_input.configure(state=state)
        self.vocabulary_input.configure(state="normal" if self.transcript.get() else "disabled")

    def start(self):
        self.enqueue_sources([self.source.get()])

    def enqueue_sources(self, sources):
        try:
            frame_mode = "scene" if self.frame_mode.get() == "Sahne değişimi" else "interval"
            interval = int(self.interval.get()) if self.frames.get() and frame_mode == "interval" else 10
            if not 1 <= interval <= 3600:
                raise ValueError
            if not self.target.get().strip():
                raise AnalysisError("Bir sonuç klasörü seçin.")
            output_root = Path(self.target.get().strip()).expanduser().resolve()
            jobs = [
                Job(read_source(source), output_root, self.frames.get(),
                    self.transcript.get(), interval, self.model.get(), LANGUAGES[self.language.get()],
                    frame_mode, self.frame_format.get().lower(), self.quality.get(),
                    self.vocabulary.get().strip(), DOWNLOAD_QUALITIES[self.download_quality.get()])
                for source in sources
            ]
            if any(isinstance(job.source, Path) and job.source.suffix.lower() not in AUDIO_TYPES
                   and not (job.frames or job.transcript) for job in jobs):
                raise AnalysisError("Yerel video için en az bir analiz seçeneğini işaretleyin.")
        except BlerpLink as link:
            if messagebox.askyesno("Blerp ses klibi", f"{link}\n\nBlerp sayfası açılsın mı?", parent=self.root):
                if not webbrowser.open(link.url):
                    messagebox.showinfo("Blerp ses klibi", link.url, parent=self.root)
            return
        except ValueError:
            messagebox.showwarning("Kare aralığı", "1 ile 3600 arasında tam sayı girin.", parent=self.root)
            return
        except (AnalysisError, OSError, RuntimeError) as exc:
            messagebox.showwarning("Girişi kontrol edin", str(exc), parent=self.root)
            return
        for job in jobs:
            self.add_job(job)
        self.start_next()
        try:
            remember_results_dir(output_root)
        except OSError as exc:
            messagebox.showwarning("Klasör tercihi", f"İş kuyruğa eklendi, klasör tercihi kaydedilemedi.\n{exc}",
                                   parent=self.root)

    def add_job(self, job):
        label = job.source.name if isinstance(job.source, Path) else job.source
        item = self.job_list.insert("", "end", values=(label, "Bekliyor"))
        self.jobs[item] = {"job": job, "state": "Bekliyor", "output": None, "video": None, "error": ""}
        self.pending.put(item)
        self.job_list.selection_set(item)

    def start_next(self):
        if self.working or (self.model_manager and self.model_manager.busy):
            return
        while not self.pending.empty():
            item = self.pending.get()
            record = self.jobs[item]
            if record["state"] == "Bekliyor":
                break
        else:
            return
        self.active = item
        self.working = True
        self.set_state(item, "İşleniyor")
        self.show_progress(None, "Hazırlanıyor…")
        Thread(target=self.run_job, args=(record["job"],), daemon=True).start()

    def selected(self):
        items = self.job_list.selection()
        return items[0] if items else None

    def set_state(self, item, state):
        self.jobs[item]["state"] = state
        self.job_list.set(item, "status", state)
        self.update_selection()

    def update_selection(self):
        record = self.jobs.get(self.selected(), {})
        self.output = record.get("output")
        self.open_button.configure(text="Hata ayrıntısı" if record.get("error") else "Sonucu aç",
                                   state="normal" if self.output or record.get("error") else "disabled")
        editable = (record.get("state") == "Tamamlandı" and self.output
                    and (self.output / "transkript" / "transkript.srt").is_file())
        self.edit_button.configure(state="normal" if editable else "disabled")

    def cancel_pending(self):
        item = self.selected()
        if item and self.jobs[item]["state"] == "Bekliyor":
            self.set_state(item, "İptal edildi")

    def retry_job(self):
        item = self.selected()
        if item and self.jobs[item]["state"] in {"Hata", "İptal edildi"}:
            self.add_job(self.jobs[item]["job"])
            self.start_next()

    def edit_transcript(self):
        record = self.jobs.get(self.selected(), {})
        if record.get("output") and record.get("video"):
            try:
                TranscriptEditor(self.root, record["output"] / "transkript", record["video"])
            except (OSError, ValueError) as exc:
                messagebox.showerror("Transkript açılamadı", str(exc), parent=self.root)

    def open_models(self):
        if self.model_manager and self.model_manager.window.winfo_exists():
            self.model_manager.window.lift()
        else:
            self.model_manager = ModelManager(self.root, lambda: self.working, self.models_finished)

    def models_finished(self):
        if not self.working:
            self.transcriber = Transcriber()
        self.start_next()

    def run_job(self, job):
        try:
            notes = analyze(job, self.transcriber,
                            lambda percent, label: self.events.put(("progress", (percent, label))),
                            lambda path: self.events.put(("output", path)),
                            lambda path: self.events.put(("video", path)))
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
            elif kind in {"output", "video"}:
                self.jobs[self.active][kind] = value
                self.update_selection()
            else:
                self.working = False
                if kind == "done":
                    self.set_state(self.active, "Tamamlandı")
                    self.show_progress(100, value)
                else:
                    self.jobs[self.active]["error"] = value
                    self.set_state(self.active, "Hata")
                    self.show_progress(0, "İşlem durdu.")
                self.active = None
                self.start_next()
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
        record = self.jobs.get(self.selected(), {})
        if record.get("error"):
            messagebox.showerror("İşlem hatası", record["error"], parent=self.root)
        if self.output:
            try:
                os.startfile(str(self.output))
            except OSError as exc:
                messagebox.showerror("Klasör açılamadı", str(exc), parent=self.root)

    def close(self):
        if self.working or (self.model_manager and self.model_manager.busy):
            messagebox.showinfo("İşlem sürüyor", "Pencereyi kapatmadan önce işlemin bitmesini bekleyin.",
                                parent=self.root)
        else:
            self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()

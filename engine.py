"""Yerel video analizi. Arayüzden bağımsız işlem hattı."""

import json
import math
import os
import re
import shutil
import subprocess
import sys
from collections import deque
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp
from urllib.parse import parse_qs, urlsplit


APP_DIR = Path(__file__).resolve().parent
VIDEO_TYPES = {".mp4", ".m4v", ".mov", ".mkv", ".webm", ".avi", ".ts", ".mpeg",
               ".mpg", ".flv", ".ogv", ".wmv", ".3gp", ".mts", ".m2ts"}
AUDIO_TYPES = {".mp3", ".wav", ".m4a", ".ogg", ".opus", ".flac", ".aac"}
MODELS = ("tiny", "base", "small")
LANGUAGES = {None, "tr", "en"}
MAX_FRAME_BYTES = 1_000_000
MODEL_MIB = {"tiny": 73, "base": 139, "small": 461}
VIDEO_QUALITIES = (360, 480, 720, 1080, 1440, 2160, None)


class AnalysisError(Exception):
    pass


class BlerpLink(AnalysisError):
    def __init__(self, url):
        super().__init__("Blerp sayfasında Download Audio seçeneğini kullanın. İnen MP3 dosyasını Vidtips’te açabilirsiniz.")
        self.url = url


@dataclass(frozen=True)
class Job:
    source: Path | str
    output_root: Path
    frames: bool = True
    transcript: bool = True
    interval: int = 10
    model: str = "base"
    language: str | None = None
    frame_mode: str = "interval"
    frame_format: str = "jpg"
    quality: int = 80
    vocabulary: str = ""
    video_quality: int | None = 720


def archive_prefix(source, now):
    if isinstance(source, Path):
        name = source.stem
    else:
        url = urlsplit(source)
        name = f"{url.hostname.removeprefix('www.')}-{parse_qs(url.query).get('v', [url.path.strip('/').rsplit('/', 1)[-1]])[0]}"
    safe = re.sub(r"[^\w.-]+", "_", name, flags=re.UNICODE).strip("._")[:55]
    return f"{now:%Y-%m-%d_%H-%M-%S}_{safe or 'video'}_"


def saved_results_dir():
    try:
        settings = json.loads((APP_DIR / "ayarlar.json").read_text(encoding="utf-8"))
        folder = Path(settings["results_dir"])
        if folder.is_absolute() and folder.is_dir():
            return folder
    except (OSError, ValueError, TypeError, KeyError):
        pass
    return APP_DIR / "sonuclar"


def remember_results_dir(folder):
    with TemporaryDirectory(prefix=".ayarlar-", dir=APP_DIR) as temp:
        pending = Path(temp) / "ayarlar.json"
        pending.write_text(json.dumps({"results_dir": str(folder)}, ensure_ascii=False), encoding="utf-8")
        pending.replace(APP_DIR / "ayarlar.json")


def read_source(value):
    value = value.strip().strip('"')
    if value.startswith("https\\://"):
        value = value.replace("\\:", ":", 1).replace("\\.", ".")
    if not value:
        raise AnalysisError("Bir bağlantı girin veya yerel video ya da ses dosyası seçin.")
    if "://" not in value:
        file = Path(value).expanduser()
        if file.suffix.lower() not in VIDEO_TYPES | AUDIO_TYPES or not file.is_file():
            raise AnalysisError("Geçerli bir yerel video veya ses dosyası seçin.")
        return file.resolve()

    try:
        url = urlsplit(value)
        host = url.hostname or ""
        valid = (url.scheme == "https" and url.username is None and url.password is None
                 and url.port in (None, 443) and not re.search(r"[\s\\]", value))
    except ValueError:
        valid = False
    if valid:
        path = url.path
        if host in {"blerp.com", "www.blerp.com"} and re.fullmatch(r"/soundbites?/[0-9a-fA-F]{24}/?", path):
            raise BlerpLink(url._replace(query="", fragment="").geturl())
        if host in {"youtube.com", "www.youtube.com", "m.youtube.com"}:
            if ((path == "/watch" and re.search(r"(?:^|&)v=[\w-]+(?:&|$)", url.query))
                    or re.fullmatch(r"/(?:shorts|live)/[\w-]+/?", path)):
                return url._replace(fragment="").geturl()
        if host == "youtu.be" and re.fullmatch(r"/[\w-]+/?", path):
            return url._replace(fragment="").geturl()
        if host in {"instagram.com", "www.instagram.com"}:
            if re.fullmatch(r"/reels?/[\w-]+/?", path):
                return url._replace(query="", fragment="").geturl()
        if host in {"tiktok.com", "www.tiktok.com", "m.tiktok.com"}:
            if re.fullmatch(r"/(?:@[^/]+/video/\d+|t/[\w-]+)/?", path):
                return url._replace(query="", fragment="").geturl()
        if host in {"vm.tiktok.com", "vt.tiktok.com"} and re.fullmatch(r"/[\w-]+/?", path):
            return url._replace(query="", fragment="").geturl()
    raise AnalysisError("Tek bir YouTube, Instagram Reels veya TikTok videosunun HTTPS bağlantısını girin.")


def find_tool(name):
    bundled = APP_DIR / "araclar" / f"{name}.exe"
    return str(bundled) if bundled.is_file() else shutil.which(name)


def run_lines(command, failure, on_line):
    recent = deque(maxlen=10)
    with subprocess.Popen(
        command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        encoding="utf-8", errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    ) as process:
        try:
            for raw in process.stdout:
                line = raw.rstrip()
                if not on_line(line) and line:
                    recent.append(line)
        except BaseException:
            process.kill()
            raise
        if process.wait():
            detail = "\n".join(recent)[-1800:]
            raise AnalysisError(f"{failure}\n\n{detail}".rstrip())


def download(url, folder, ffmpeg, report, quality=720):
    downloaded = None
    python = Path(sys.executable)
    if python.name.lower() == "pythonw.exe":
        python = python.with_name("python.exe")
    command = [
        str(python), "-I", "-B", "-m", "yt_dlp", "--ignore-config", "--no-plugin-dirs",
        "--use-extractors", "youtube.*,instagram.*,tiktok.*", "--no-cache-dir",
        "--no-playlist", "--playlist-items", "1", "--match-filter",
        "!is_live & !is_upcoming", "--no-overwrites", "--no-colors", "--newline",
        "--encoding", "utf-8", "--socket-timeout", "20", "--retries", "1",
        "--fragment-retries", "1", "--ffmpeg-location", ffmpeg,
        "--output", os.path.join(str(folder).replace("%", "%%"), "video.%(ext)s"),
        "--print", "after_move:FILE:%(filepath)j", "--progress",
        "--progress-template", "download:DOWNLOAD:%(progress._percent_str)s",
    ]
    if quality is not None:
        command.extend(["--format-sort-force", "-S", f"res:{quality}"])
    deno = find_tool("deno")
    if deno:
        command.extend(["--js-runtimes", f"deno:{deno}"])
    else:
        node = find_tool("node")
        if node:
            command.extend(["--js-runtimes", f"node:{node}"])
    command.extend(["--", url])

    def on_line(line):
        nonlocal downloaded
        if line.startswith("FILE:"):
            downloaded = Path(json.loads(line.removeprefix("FILE:"))).resolve()
            return True
        if line.startswith("DOWNLOAD:"):
            match = re.search(r"(\d+(?:\.\d+)?)%", line)
            if match:
                report(float(match[1]) / 100, "Video indiriliyor veya birleştiriliyor…")
            return True
        return False

    failure = ("Video indirilemedi. Bağlantıyı ve interneti kontrol edin. Platform giriş, "
               "bölge veya erişim kısıtlaması uyguluyorsa kullanma izniniz olan bir yerel dosya seçin.")
    report(None, "Video bağlantısı kontrol ediliyor…")
    run_lines(command, failure, on_line)
    if downloaded is None or downloaded.parent != folder or not downloaded.is_file():
        raise AnalysisError(f"{failure}\nYayın veya indirilebilir video bulunamadı.")
    return downloaded


def probe(ffprobe, video, *, audio_only=False):
    result = subprocess.run(
        [ffprobe, "-v", "error", "-protocol_whitelist", "file", "-show_entries",
         "stream=codec_type,duration:stream_disposition=attached_pic:format=duration",
         "-of", "json", "-i", str(video)],
        capture_output=True, encoding="utf-8", errors="replace", timeout=30,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if result.returncode:
        label = "Ses dosyası" if audio_only else "Video"
        raise AnalysisError(f"{label} okunamadı.\n\n{result.stderr.strip()[-1000:]}")
    info = json.loads(result.stdout)
    streams = info.get("streams", [])
    video_stream = next((stream for stream in streams if stream["codec_type"] == "video"
                         and not stream.get("disposition", {}).get("attached_pic")), None)
    audio_stream = next((stream for stream in streams if stream.get("codec_type") == "audio"), None)
    if audio_only and audio_stream is None:
        raise AnalysisError("Dosyada ses akışı bulunamadı.")
    if not audio_only and video_stream is None:
        raise AnalysisError("Dosyada görüntü akışı bulunamadı.")
    duration = None
    source_stream = audio_stream if audio_only else video_stream
    for value in (source_stream.get("duration"), info.get("format", {}).get("duration")):
        try:
            seconds = float(value)
        except (TypeError, ValueError):
            continue
        if math.isfinite(seconds) and seconds > 0:
            duration = seconds
            break
    return duration, audio_stream is not None


def ffmpeg_job(ffmpeg, video, duration, args, label, failure, report):
    def on_line(line):
        if line.startswith("out_time_us="):
            value = line.partition("=")[2]
            if duration and value.lstrip("-").isdigit():
                report(int(value) / 1_000_000 / duration, label)
            return True
        return bool(re.fullmatch(r"[a-z0-9_]+\s*=.*", line))

    report(0 if duration else None, label)
    command = [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-n",
               "-progress", "pipe:1", "-protocol_whitelist", "file", "-i", str(video), *args]
    run_lines(command, failure, on_line)


def extract_frames(ffmpeg, video, folder, duration, interval, report, *,
                   mode="interval", format="jpg", quality=80):
    frames = folder / "kareler"
    frames.mkdir()
    limit = 60
    step = max(interval, math.ceil(duration / limit)) if duration else interval
    label = "Sahne değişimleri taranıyor…" if mode == "scene" else f"Kareler çıkarılıyor ({step} sn aralık)…"
    selection = "gt(scene\\,0.32)" if mode == "scene" else f"gte(t-prev_selected_t\\,{step})"
    edge = 320 + round(640 * quality / 100) if format == "png" else 960
    def scale(edge):
        factor = f"min(1,{edge}/max(iw,ih))"
        return f"scale=w='max(1,trunc(iw*{factor}))':h='max(1,trunc(ih*{factor}))'"
    encode = ["-compression_level", "9", "-pred", "mixed"] if format == "png" else [
        "-q:v", str(31 - round(28 * quality / 100)),
    ]
    with TemporaryDirectory(prefix="kare_gecici_", dir=folder) as temp:
        scratch = Path(temp)
        ffmpeg_job(
            ffmpeg, video, duration,
            ["-map", "0:V:0", "-an", "-sn", "-vf", f"select=isnan(prev_selected_t)+{selection},{scale(edge)}",
             "-fps_mode", "vfr", "-frames:v", str(limit), *encode,
             os.path.join(str(scratch).replace("%", "%%"), f"kare_%04d.{format}")],
            label, "Görüntü kareleri çıkarılamadı.", report,
        )
        for frame in sorted(scratch.glob(f"kare_*.{format}")):
            source = frame
            max_edge = edge
            while source.stat().st_size > MAX_FRAME_BYTES:
                max_edge = max(1, max_edge * 3 // 4)
                resized = scratch / f"smaller-{max_edge}.{format}"
                ffmpeg_job(
                    ffmpeg, frame, None,
                    ["-vf", scale(max_edge),
                     "-frames:v", "1", "-update", "1", *encode, str(resized)],
                    "Kare 1 MB altına indiriliyor…", "Kare küçültülemedi.", lambda *_: None,
                )
                source = resized
                if max_edge == 1 and source.stat().st_size > MAX_FRAME_BYTES:
                    raise AnalysisError("Kare 1 MB sınırına indirilemedi.")
            source.replace(frames / frame.name)
            for resized in scratch.glob(f"smaller-*.{format}"):
                resized.unlink()
    count = len(list(frames.glob(f"kare_*.{format}")))
    if count == 0:
        raise AnalysisError("Videodan görüntü karesi çıkarılamadı.")
    method = "sahne değişimi" if mode == "scene" else f"{step} sn örnekleme aralığı"
    return f"{count} {format.upper()} kare, {method}"


def timestamp(seconds):
    hours, rest = divmod(max(0, round(seconds * 1000)), 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    secs, millis = divmod(rest, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


class Transcriber:
    def __init__(self):
        self.model = None
        self.model_name = None

    def write(self, audio, folder, model_name, language, report, vocabulary=""):
        from faster_whisper import WhisperModel
        if self.model_name != model_name:
            report(None, f"Whisper {model_name} hazırlanıyor. İlk kullanımda model indirilebilir…")
            self.model = None
            self.model_name = None
            model_path = model_location(model_name, download=True)
            self.model = WhisperModel(str(model_path), device="cpu", compute_type="int8",
                                      cpu_threads=min(4, os.cpu_count() or 1))
            self.model_name = model_name

        label = "Konuşma yerelde yazıya dökülüyor…"
        report(None, label)
        segments, info = self.model.transcribe(
            str(audio), language=language, beam_size=1, vad_filter=True, initial_prompt=vocabulary or None,
        )
        count = 0
        with (folder / "transkript.txt").open("x", encoding="utf-8") as txt, \
             (folder / "transkript.srt").open("x", encoding="utf-8") as srt:
            for segment in segments:
                text = " ".join(segment.text.split())
                if not text:
                    continue
                count += 1
                start, end = timestamp(segment.start), timestamp(segment.end)
                txt.write(f"[{start.replace(',', '.')}] {text}\n")
                srt.write(f"{count}\n{start} --> {end}\n{text}\n\n")
                if info.duration:
                    report(segment.end / info.duration, label)
        if not count:
            return "Konuşma tespit edilmedi. TXT ve SRT boş."
        return f"TXT ve SRT transkript, algılanan dil: {info.language}"


def model_location(name, *, download=False):
    from faster_whisper.utils import download_model
    from huggingface_hub.errors import LocalEntryNotFoundError

    cache = str(APP_DIR / "modeller")
    try:
        path = Path(download_model(name, cache_dir=cache, local_files_only=True))
    except LocalEntryNotFoundError:
        path = None
    if path and all((path / file).is_file() for file in ("model.bin", "config.json", "tokenizer.json")):
        return path
    if download:
        return Path(download_model(name, cache_dir=cache))


def analyze(job, transcriber, progress, output_ready, video_ready=lambda _: None):
    if not 1 <= job.interval <= 3600 or job.model not in MODELS or job.language not in LANGUAGES:
        raise AnalysisError("Kare aralığını, Whisper modelini ve dili kontrol edin.")
    if job.frame_mode not in {"interval", "scene"} or job.frame_format not in {"jpg", "png"} or not 1 <= job.quality <= 100:
        raise AnalysisError("Kare biçimini, örnekleme modunu ve kaliteyi kontrol edin.")
    if job.video_quality not in VIDEO_QUALITIES:
        raise AnalysisError("İndirme kalitesini kontrol edin.")
    remote = isinstance(job.source, str)
    audio_only = not remote and job.source.suffix.lower() in AUDIO_TYPES
    frames = job.frames and not audio_only
    if not (remote or audio_only or frames or job.transcript):
        raise AnalysisError("En az bir analiz seçeneğini işaretleyin.")
    ffmpeg = find_tool("ffmpeg")
    ffprobe = find_tool("ffprobe")
    if not ffmpeg or not ffprobe:
        raise AnalysisError("FFmpeg ve FFprobe bulunamadı. README.md dosyasındaki kurulumu tamamlayın.")

    stages = []
    if remote:
        stages.append("download")
    if frames:
        stages.append("frames")
    if job.transcript:
        stages.extend(("audio", "whisper"))
    weights = {"download": 30, "frames": 15, "audio": 10, "whisper": 45}
    total = sum(weights[stage] for stage in stages)
    last = None

    def for_stage(stage):
        index = stages.index(stage)
        start = sum(weights[name] for name in stages[:index])
        highest = 0.0

        def report(fraction, label):
            nonlocal highest, last
            percent = None
            if fraction is not None:
                highest = max(highest, min(1, fraction))
                percent = min(99, int(100 * (start + weights[stage] * highest) / total))
            event = (percent, label)
            if event != last:
                last = event
                progress(*event)
        return report

    progress(None, "Dosya hazırlanıyor…")
    video = None if remote else job.source
    if video:
        duration, audio = probe(ffprobe, video, audio_only=audio_only)
    now = datetime.now()
    month = job.output_root / now.strftime("%Y-%m")
    month.mkdir(parents=True, exist_ok=True)
    folder = Path(mkdtemp(prefix=archive_prefix(job.source, now), dir=month)).resolve()
    output_ready(folder)
    media = folder / ("ses" if audio_only else "video")
    media.mkdir()
    metadata = {"source": job.source if remote else job.source.name,
                "created_at": now.astimezone().isoformat(timespec="seconds")}
    if remote:
        metadata["preferred_resolution"] = job.video_quality
    (folder / "kaynak.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    notes = []
    if remote:
        video = download(job.source, media, ffmpeg, for_stage("download"), job.video_quality)
        notes.append(f"Video kaydedildi ({video.name})")
        if frames or job.transcript:
            duration, audio = probe(ffprobe, video)
    else:
        progress(None, "Ses arşive kopyalanıyor…" if audio_only else "Video arşive kopyalanıyor…")
        video = media / f"{media.name}{job.source.suffix.lower()}"
        with TemporaryDirectory(prefix=".medya-", dir=media) as temp:
            pending = Path(temp) / video.name
            shutil.copy2(job.source, pending)
            pending.replace(video)
        if audio_only:
            notes.append(f"Ses kaydedildi ({video.name})")
    video_ready(video)
    if frames:
        notes.append(extract_frames(ffmpeg, video, folder, duration, job.interval, for_stage("frames"),
                                    mode=job.frame_mode, format=job.frame_format, quality=job.quality))
    if job.transcript and audio:
        transcript = folder / "transkript"
        transcript.mkdir()
        with TemporaryDirectory(prefix="ses_", dir=folder) as temp:
            track = Path(temp) / "ses.flac"
            ffmpeg_job(
                ffmpeg, video, duration,
                ["-map", "0:a:0", "-vn", "-sn", "-af", "aresample=async=1:first_pts=0",
                 "-ac", "1", "-ar", "16000", str(track)],
                "Ses hazırlanıyor…", "Video sesi çıkarılamadı.", for_stage("audio"),
            )
            try:
                notes.append(transcriber.write(track, transcript, job.model, job.language, for_stage("whisper"),
                                               job.vocabulary))
            except Exception as exc:
                raise AnalysisError(
                    "Whisper transkripti oluşturulamadı. İlk model indirmesi için internet "
                    f"bağlantısını, boş alanı ve kurulumu kontrol edin.\n\n{str(exc)[-1500:]}"
                ) from exc
    elif job.transcript:
        notes.append("Ses akışı bulunamadı. Transkript atlandı.")
    return "\n".join(notes)

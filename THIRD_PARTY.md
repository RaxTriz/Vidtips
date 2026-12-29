# Üçüncü taraf bileşenleri

Vidtips Windows paketinde üçüncü taraf çalışma zamanları kendi lisanslarıyla kullanılır. Python ve Python paketlerinin lisans bildirimleri dağıtımlarıyla birlikte, FFmpeg lisansı ise `araclar/FFmpeg-LICENSE.txt` dosyasında tutulur.

| Bileşen | Dağıtım ve kaynak |
| --- | --- |
| FFmpeg / FFprobe / FFplay 9.1 x64 | [Gyan.dev dağıtımı ve kaynak referansları](https://github.com/GyanD/codexffmpeg/releases/tag/9.1), [FFmpeg 9.1 kaynak arşivi](https://ffmpeg.org/releases/ffmpeg-9.1.tar.xz), [Gyan derlemesindeki kütüphaneler](https://www.gyan.dev/ffmpeg/builds/#libraries) |
| CPython 3.13.9 ve Tk | [Python 3.13.9 dağıtımı ve kaynak kodu](https://www.python.org/downloads/release/python-3139/), [Tcl/Tk kaynak kodu](https://www.tcl-lang.org/software/tcltk/) |
| Node.js 24.24.0 | [Node.js kaynak kodu ve lisans bildirimleri](https://github.com/nodejs/node/tree/v24.24.0) |
| yt-dlp ve EJS | [yt-dlp](https://github.com/yt-dlp/yt-dlp), [yt-dlp EJS](https://github.com/yt-dlp/ejs) |
| Faster Whisper, CTranslate2, ONNX Runtime ve PyAV | [Faster Whisper](https://github.com/SYSTRAN/faster-whisper), [CTranslate2](https://github.com/OpenNMT/CTranslate2), [ONNX Runtime](https://github.com/microsoft/onnxruntime), [PyAV](https://github.com/PyAV-Org/PyAV) |
| Inno Setup | [Kurucu derleyicisinin kaynak kodu](https://github.com/jrsoftware/issrc) |

Whisper modelleri varsayılan Windows kurucusuna dahil edilmez. Bir model seçilince Faster Whisper, karşılık gelen modeli [Hugging Face üzerindeki SYSTRAN depo grubundan](https://huggingface.co/Systran) indirir.

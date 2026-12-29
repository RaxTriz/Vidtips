# Yerel Video Analizi

Windows'ta tek bir Instagram Reels, YouTube veya TikTok videosunu indirir. Bağlantıdan indirilen videoları ve yerel dosyaları JPG karelere ve zaman damgalı TXT / SRT transkripte dönüştürür.

## Windows 11 kurulumu

[Releases](../../releases) bölümünden `Setup.exe` dosyasını indirip açın. Kurucu uygulamayı hesabınıza kurar ve masaüstüne **Yerel Video Analizi** kısayolunu ekler. Python, FFmpeg, FFprobe ve Node.js paketle gelir. Bir Whisper modelini ilk kez kullanırken internet gerekir. Model indirildikten sonra yerel dosyaları aynı modelle çevrimdışı işleyebilirsiniz.

## Kaynak koddan çalıştırma

1. ZIP kullanıyorsanız dosyaları yazma izniniz olan bir klasöre çıkarın.
2. [Python 3.13 Windows 64 bit](https://www.python.org/downloads/windows/) kurun. Kurulumda **Add python.exe to PATH** seçeneğini işaretleyin ve **tcl/tk and IDLE** bileşenini seçili bırakın. Uygulama Python 3.11–3.13 ile kurulabilir. Python 3.13 ile doğrulanmıştır.
3. [FFmpeg Windows derlemesini](https://ffmpeg.org/download.html#build-windows) açın. Arşivin `bin` klasöründen `ffmpeg.exe` ve `ffprobe.exe` dosyalarını `Baslat.bat` yanına açacağınız `araclar` klasörüne koyun. İkisi de PATH üzerinde bulunuyorsa bu kopyalama adımı gereksizdir.
4. YouTube için [Deno 2.3+ veya Node.js 22+](https://github.com/yt-dlp/yt-dlp/wiki/EJS#step-1-install-a-supported-javascript-runtime) kullanın. Uygulama PATH üzerindeki çalıştırıcıyı bulur. Taşınabilir `deno.exe` veya `node.exe` dosyasını `araclar` klasörüne de koyabilirsiniz.
5. **Kur.bat** dosyasına çift tıklayın. Python paketleri internetten bu klasörün `.venv` ortamına kurulur. Ardından **Baslat.bat** dosyasına çift tıklayın.

Whisper modeli ilk kullanıldığında `modeller` klasörüne indirilir. Kurulum ve ilk model indirmesinden sonra yerel dosyalar aynı modelle çevrimdışı işlenebilir. Ses veya kareler herhangi bir analiz servisine yüklenmez. Uygulama Codex veya ücretli API çağrısı yapmaz.

## Kullanım

1. Video bağlantısını yapıştırın ya da **Video seç…** ile yerel dosyayı seçin. YouTube Shorts, `youtu.be`, Instagram `/reel/` ve `/reels/`, TikTok video ve kısa paylaşım bağlantıları desteklenir.
2. Kare ve transkript seçeneklerini işaretleyin. Bağlantı için ikisini de kapatırsanız yalnızca video indirilir. İndirme 720p civarını tercih eder. Varsayılan `base` modeli işlemciyi kullanır. Daha hızlı sonuç için `tiny`, daha yüksek doğruluk için `small` deneyebilirsiniz. Dili biliyorsanız **Türkçe** veya **İngilizce** seçin.
3. **Başlat** düğmesine basın. İlerleme, mevcut işlemden alınan bilgilere göre yaklaşık hesaplanır. Ölçülemeyen aşamalarda hareketli çubuk gösterilir.
4. **Sonucu aç** ile çıktı klasörüne gidin. Varsayılan konum `sonuclar` klasörüdür. Her işlem ayrı bir alt klasör oluşturur.

| Çıktı | İçerik |
| --- | --- |
| `video.*` | Bağlantıdan indirilen video |
| `transkript.txt` | Başlangıç zaman damgalı konuşma metni |
| `transkript.srt` | Başlangıç ve bitiş zamanlarıyla altyazı |
| `kareler/kare_0001.jpg` | Sıralı JPG kareler, uzun kenar en fazla 960 piksel |

Kareler varsayılan olarak 10 saniyelik aralıklarla alınır. Video uzunsa uygulama en fazla 60 kare üretmek için aralığı uzatabilir. Ses akışı olmayan videoda transkript adımı atlanır. Yerel kaynak dosyası olduğu yerde okunur.

Codex'te kısa bir analiz istiyorsanız önce `transkript.txt` dosyasını ekleyin. Görsel değerlendirme için yalnızca ilgili birkaç JPG kareyi ekleyin.

## Hata durumları

- **FFmpeg bulunamadı.** `ffmpeg.exe` ve `ffprobe.exe` dosyalarının ikisini de kontrol edin.
- **İlk Whisper modeli açılamadı.** İnternet bağlantısını ve boş alanı kontrol edin, sonra tekrar deneyin. `tiny` daha az disk ve işlemci kullanır.
- **Bağlantı indirilemedi.** Tekil video bağlantısını kontrol edin. Uygulama anonim erişim kullanır. Giriş gereksinimi, bölge kısıtlaması veya platform engeliyle karşılaşırsanız elinizdeki yetkili yerel kopyayı seçin. Video sitelerindeki değişiklikler için **Kur.bat** dosyasını yeniden çalıştırarak yt-dlp'yi güncelleyebilirsiniz.
- **İşlem yarıda kaldı.** Varsa oluşmuş dosyaları **Sonucu aç** ile inceleyin. Yeniden başlatılan işlem yeni bir sonuç klasörü kullanır.

Yalnızca indirme ve işleme izniniz olan videoları kullanın.

## Doğrulama

Windows 64 bit üzerinde Python 3.13.9, FFmpeg 9.1, yt-dlp 2026.12.12, faster-whisper 1.2.1 ve PyAV 18.1.1 ile kontrol edildi.

- Kur.bat paket kurulumu ve Baslat.bat ile Tkinter penceresinin açılması doğrulandı.
- Üretilmiş bir konuşma videosu arayüzden çevrimdışı işlendi. TXT, SRT, JPG ve kaynak dosyanın bütünlüğü kontrol edildi.
- Sessiz dikey video, uzun videoda örnekleme, bozuk video hatası ve ayrı çıktı klasörleri test edildi.
- yt-dlp, üretilmiş videoyu yerel HTTP sunucusundan indirdi. İlerleme ve son dosya doğrulandı.
- [Instagram örneğinin](https://www.instagram.com/reels/Dgn6ybUsZYe/) herkese açık üstverisi okundu. Platform testi bu üstveri kontrolüyle sınırlıydı.

Kaynaklar: [yt-dlp](https://github.com/yt-dlp/yt-dlp), [faster-whisper](https://github.com/SYSTRAN/faster-whisper), [FFmpeg](https://ffmpeg.org/documentation.html).

## Windows kurucusunu derleme

[Inno Setup](https://jrsoftware.org/inno-setup/downloads), Tkinter içeren 64 bit Python, `Kur.bat` ile hazırlanmış `.venv`, FFmpeg/FFprobe ve Node.js gerekir. Ortak DLL kullanan [FFmpeg derlemesinin](https://www.gyan.dev/ffmpeg/builds/) `bin` klasöründeki DLL dosyalarını FFmpeg ve FFprobe ile birlikte `araclar` klasörüne koyun. Lisans dosyasını `FFmpeg-LICENSE.txt` adıyla aynı klasöre ekleyebilirsiniz.

Derleyici, Python kurulum dizini ve araçların konumunu kendi sisteminize göre verin.

```powershell
.\packaging\Build-Setup.ps1 -Compiler 'C:\Inno Setup 6\ISCC.exe' `
  -PythonRoot 'C:\Python313' -SitePackages '.\.venv\Lib\site-packages' `
  -ToolsDir '.\araclar'
```

Kurucu `dist\Setup.exe` olarak üretilir. Çevrimdışı ilk kullanım için `base` modeli de kurucuya eklenecekse `-ModelCache '.\modeller'` parametresini verin. Bu önbelleği hazırlamak için uygulamada bir yerel dosyayı `base` modeliyle yazıya dökün.

# Vidtips

Vidtips, Windows'ta yerel videolardan ve desteklenen tekil Instagram Reels, YouTube veya TikTok bağlantılarından JPG/PNG kare ve zaman damgalı TXT/SRT transkript üretir. Yerel ses dosyalarını da arşivler ve yazıya döker.

[Uygulama kullanım kılavuzu](docs/APP-GUIDE.md) · [Sürüm geçmişi ve yama notları](CHANGELOG.md) · [Üçüncü taraf bileşenleri](THIRD_PARTY.md)

## Windows 11 kurulumu

[Releases](../../releases) bölümünde Windows kurucusu yayımlandığında `Setup.exe` dosyasını indirip açın. İlk kurulumun varsayılan konumu `%LOCALAPPDATA%\Programs\Vidtips` dizinidir. Yükseltmeler son kurulum konumunu kullanır. Kurucu masaüstüne **Vidtips** kısayolunu ekler. Python, FFmpeg, FFprobe, FFplay ve Node.js paketle gelir. Kurulumda ağ bağlantısı gerekmez. Bir Whisper modelini ilk kez kullanırken yalnızca seçilen model indirilir. Model indirildikten sonra yerel dosyaları aynı modelle çevrimdışı işleyebilirsiniz.

## Kaynak koddan çalıştırma

1. ZIP kullanıyorsanız dosyaları yazma izniniz olan bir klasöre çıkarın.
2. [Python 3.13 Windows 64 bit](https://www.python.org/downloads/windows/) kurun. Kurulumda **Add python.exe to PATH** seçeneğini işaretleyin ve **tcl/tk and IDLE** bileşenini seçili bırakın. Uygulama Python 3.11–3.13 ile kurulabilir. Python 3.13 ile doğrulanmıştır.
3. [FFmpeg Windows derlemesini](https://ffmpeg.org/download.html#build-windows) açın. Arşivin `bin` klasöründen `ffmpeg.exe` ve `ffprobe.exe` dosyalarını `Baslat.bat` yanındaki `araclar` klasörüne koyun. Transkript satırından video oynatmak için `ffplay.exe` de gerekir. Ortak DLL kullanan derlemelerde DLL'leri de kopyalayın. Araçlar PATH üzerinden de bulunabilir.
4. YouTube için [Deno 2.3+ veya Node.js 22+](https://github.com/yt-dlp/yt-dlp/wiki/EJS#step-1-install-a-supported-javascript-runtime) kullanın. Uygulama PATH üzerindeki çalıştırıcıyı bulur. Taşınabilir `deno.exe` veya `node.exe` dosyasını `araclar` klasörüne de koyabilirsiniz.
5. **Kur.bat** dosyasına çift tıklayın. Python paketleri internetten bu klasörün `.venv` ortamına kurulur. Ardından **Baslat.bat** dosyasına çift tıklayın.

Whisper modeli ilk kullanıldığında `modeller` klasörüne indirilir. Kurulum ve ilk model indirmesinden sonra yerel dosyalar aynı modelle çevrimdışı işlenebilir. Ses veya kareler herhangi bir analiz servisine yüklenmez. Uygulama Codex veya ücretli API çağrısı yapmaz.

## Kullanım

1. Video bağlantısını yapıştırın ya da **Dosya seç…** ile yerel video veya ses dosyasını seçin. YouTube Shorts, `youtu.be`, Instagram `/reel/` ve `/reels/`, TikTok video ve kısa paylaşım bağlantıları desteklenir. Blerp bağlantısında Vidtips resmi sayfayı açmayı önerir. Blerp'ten indirdiğiniz klibi yerel ses dosyası olarak seçin.
2. Kare ve transkript seçeneklerini işaretleyin. Bağlantı için ikisini de kapatırsanız yalnızca video indirilir. İndirme kalitesi için 360p–2160p arasından veya **En yüksek** seçeneğinden seçim yapın. Varsayılan 720p'dir. Seçilen çözünürlük yoksa uygun en yakın düşük seçenek, hepsi daha yüksekse mevcut en düşük seçenek kullanılır. Varsayılan `base` modeli işlemciyi kullanır. Daha hızlı sonuç için `tiny`, daha yüksek doğruluk için `small` deneyebilirsiniz. Dili biliyorsanız **Türkçe** veya **İngilizce** seçin.
3. **Kuyruğa ekle** düğmesine basın. Birden çok yerel dosyayı tek seferde seçerseniz hepsi aynı seçeneklerle sıraya eklenir. Bekleyen işleri iptal edebilir, hatalı veya iptal edilmiş işleri yeniden deneyebilirsiniz.
4. **Sonucu aç** ile ilgili videonun arşivine gidin. Varsayılan sonuç konumu uygulamanın kurulu olduğu yerdeki `sonuclar` klasörüdür. **Klasör seç** ile başka bir klasör seçerseniz Vidtips bunu sonraki açılışta hatırlar. Sonuçlar önce yıl ve aya, ardından kaynak adı veya bağlantı kimliği ve işlem zamanına göre ayrılır.

| Çıktı | İçerik |
| --- | --- |
| `video/video.*` | Bağlantıdan indirilen video veya yerel kaynak dosyanın arşiv kopyası |
| `ses/ses.*` | Yerel ses dosyasının arşiv kopyası |
| `transkript/transkript.txt` | Başlangıç zaman damgalı konuşma metni |
| `transkript/transkript.srt` | Başlangıç ve bitiş zamanlarıyla altyazı |
| `kareler/kare_0001.jpg` veya `.png` | Sıralı kareler, dosya başına en fazla 1.000.000 bayt |
| `kaynak.json` | Kaynak adı veya bağlantısı, işlem zamanı ve bağlantılar için çözünürlük tercihi |

Kareler varsayılan olarak 10 saniyelik aralıklarla alınır. **Sahne değişimi** modu ilk kareyi ve tespit edilen geçişleri alır. En fazla 60 kare kaydedilir. Kalite çubuğu JPG sıkıştırmasını veya PNG çözünürlüğünü ayarlar. Dosya 1 MB sınırına sığmazsa uygulama çözünürlüğü düşürür.

Tamamlanan bir işi seçip **Transkripti düzenle** ile satırları arayabilir, düzenleyebilir ve ilgili saniyeden videoyu oynatabilirsiniz. Düzenlenmiş TXT ve SRT yeni bir alt klasöre yazılır. **Terimler / özel adlar** alanı Whisper'a bağlam verir. **Modeller** menüsünde modelin yaklaşık boyutu, çevrimdışı durumu, indirme ve kaldırma işlemleri bulunur.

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

[Inno Setup](https://jrsoftware.org/inno-setup/downloads), Tkinter içeren 64 bit Python, `Kur.bat` ile hazırlanmış `.venv`, FFmpeg, FFprobe, FFplay ve Node.js gerekir. Ortak DLL kullanan [FFmpeg derlemesinin](https://www.gyan.dev/ffmpeg/builds/) `bin` klasöründeki DLL dosyalarını üç FFmpeg aracıyla birlikte `araclar` klasörüne koyun. Lisans dosyasını `FFmpeg-LICENSE.txt` adıyla aynı klasöre ekleyin.

Derleyici, Python kurulum dizini ve araçların konumunu kendi sisteminize göre verin.

```powershell
.\packaging\Build-Setup.ps1 -Compiler 'C:\Inno Setup 6\ISCC.exe' `
  -PythonRoot 'C:\Python313' -SitePackages '.\.venv\Lib\site-packages' `
  -ToolsDir '.\araclar'
```

Kurucu `dist\Setup.exe` olarak üretilir. Çevrimdışı ilk kullanım için `base` modeli de kurucuya eklenecekse `-ModelCache '.\modeller'` parametresini verin. Bu önbelleği hazırlamak için uygulamada bir yerel dosyayı `base` modeliyle yazıya dökün.

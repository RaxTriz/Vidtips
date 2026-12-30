# Vidtips sürüm geçmişi

## 1.2.1

### Türkçe

- Blerp ses klibi bağlantıları tanınır ve resmi indirme işlemi için Blerp sayfası açılabilir.
- MP3, WAV, M4A, OGG, Opus, FLAC ve AAC dosyaları arşivlenebilir. Ses dosyaları isteğe bağlı TXT/SRT transkript üretir ve görüntü karesi adımını atlar.

### English

- Vidtips recognizes Blerp soundbite links and can open the official Blerp page for downloads.
- MP3, WAV, M4A, OGG, Opus, FLAC, and AAC files can be archived and optionally transcribed to TXT and SRT. Audio files skip frame extraction.

## 1.2.0

### Türkçe

- Yeni kurulumlar varsayılan olarak `%LOCALAPPDATA%\Programs\Vidtips` konumunu kullanır ve buradaki `sonuclar` klasörünü oluşturur. Son seçilen sonuç klasörü sonraki açılışta hatırlanır.
- Her video ay ve kaynak bazında ayrı arşivlenir. Video, kareler, transkript ve kaynak bilgisi ayrı konumlarda tutulur. Yerel videoların arşiv kopyası alınır.
- Video bağlantıları için 360p–2160p ve en yüksek kalite tercihleri eklendi. Varsayılan 720p.
- Vidtips ikonu uygulamaya, kısayollara ve Windows kurucusuna eklendi.

### English

- Fresh installs default to `%LOCALAPPDATA%\Programs\Vidtips` and create a `sonuclar` results folder there. Vidtips remembers the last selected results folder.
- Each video gets its own archive organized by month and source, with separate locations for the video, frames, transcript, and source metadata. Local videos are copied into the archive.
- Video downloads now offer resolution preferences from 360p to 2160p, plus the highest available quality. The default is 720p.
- Added a Vidtips icon to the application, shortcuts, and Windows installer.

## 1.1.1

### Türkçe — Kurulum paketi denetimi

- Python paketi uygulama için gerekli yürütücüler, DLL’ler, standart kütüphane ve Tk bileşenleriyle sınırlandı. Derleme dosyaları, başlıklar, örnekler, paket araçları ve kullanılmayan geliştirme modülleri çıkarıldı.
- FFmpeg paketinde video işleme ve oynatma için gerekli çalışma zamanı dosyaları ile lisans bildirimi kaldı. Geliştirme arşivleri ve ilgisiz DLL’ler çıkarıldı.
- Kurulum sırasında ek dosya indirilmez. İlk transkriptte yalnızca seçilen Whisper modeli indirilir. Aynı modelle sonraki yerel transkriptler çevrimdışı çalışır.
- Kurucu **154,8 MiB’den 153,7 MiB’ye** indi. Kare boyutu sınırı, transkript düzenleme, oynatma, iş kuyruğu ve model yönetimi tekrar test edildi.

### English — Installer audit

- The bundled Python runtime now includes the executables, DLLs, standard library, and Tk components used by the app. Build files, headers, examples, packaging tools, and unused development modules were removed.
- The FFmpeg bundle retains the runtime files needed for video processing and playback, along with the license notice. Development archives and unrelated DLLs were removed.
- Setup requires no additional downloads. The first transcription downloads only the selected Whisper model. Subsequent local transcriptions can run offline with the same model.
- The installer shrank from **154.8 MiB to 153.7 MiB**. The frame size limit, transcript editing, playback, job queue, and model management were retested.


## 1.1.0 — Vidtips

- Uygulamanın adı **Vidtips** oldu. Windows 11 kurucusu masaüstüne ve Başlat menüsüne Vidtips kısayolu ekliyor.
- Transkript düzenleyici eklendi. Metinde arama, ilgili saniyeden video oynatma, satır düzeltme ve ayrı TXT/SRT kopyaları kaydetme destekleniyor. Terimler ve özel adlar Whisper'a bağlam olarak verilebiliyor.
- Zaman aralığıyla örneklemeye ikinci bir seçenek olarak sahne değişimlerinde kare alma eklendi. JPG ve PNG destekleniyor. Kalite çubuğu JPG sıkıştırmasını veya PNG çözünürlüğünü ayarlıyor.
- **Kare başına en fazla 1 MB (1.000.000 bayt)** sınırı getirildi. Testte sınırı aşan 1,51 MB'lık bir PNG, 608 KB'a indi. Örnek Reels dosyasından sahne modunda 12 PNG çıktı.
- İş kuyruğuna birden çok yerel video ekleme, bekleyen işi iptal etme, hata ayrıntısı ve yeniden deneme eklendi.
- Model yöneticisi yaklaşık indirme boyutunu ve çevrimdışı hazır olma durumunu gösteriyor. Modeller uygulamadan indirilebiliyor ve kaldırılabiliyor.
- Testte görülen Whisper model yolu hatası düzeltildi. İş kuyruğunda bozuk video, iptal ve yeniden deneme, transkriptte oynatma ve dışa aktarma, model yöneticisinde gerçek indirme ve kaldırma test edildi.
- Çalışma zamanında gerekmeyen geliştirme dosyaları çıkarıldı. Video oynatma bileşeniyle birlikte kurucu **154,8 MiB** oldu. Önceki 151,8 MiB sürüme göre yaklaşık **3,1 MiB** daha büyük.

## 1.0.1 — Daha küçük Windows kurucusu

- **Windows 11 kurucusu 319 MiB’den 152 MiB’ye indirildi.** Yaklaşık **%52 daha küçük**.
- FFmpeg ve FFprobe ortak DLL kullanmaya başladı. Kurucunun sıkıştırması güçlendirildi ve kullanılmayan Python geliştirme araçları çıkarıldı.
- Whisper modeli ilk transkriptte indiriliyor. İndirmeden sonra aynı modelle yerel videolar çevrimdışı işlenebiliyor. Derleme sırasında varsayılan modeli kurucuya ekleme seçeneği korundu.
- Windows yükseltmesi ve masaüstü kısayolundan açılış test edildi. Reels örneğinin yerel kopyası çevrimdışı işlendi, 8 JPG kare ile 19 zaman damgalı TXT/SRT bölümü üretildi.

## 1.0.0 — İlk Windows kurucusu

- Tek dosyalı Windows 11 kurucusu eklendi. Kurucu kullanıcı hesabına kurulum yapıyor ve masaüstü kısayolunu otomatik oluşturuyor.
- Python, FFmpeg, FFprobe, Node.js ve varsayılan Whisper `base` modeli bu ilk kurucuya dahil edildi. Yeni kurulumda yerel transkripsiyon ilk çalıştırmadan itibaren çevrimdışı kullanılabiliyordu.
- Kurulum, masaüstü kısayolu ve kurulu programda video işleme doğrulandı.
- Kaynak kod, Windows başlatıcısı ve kurulum derleme betiği Git geçmişine alındı.

## 1.0.0 öncesi — İlk prototip ve taşınabilir sürüm

- İlk Windows prototipi yerel dosyalar ve tekil Instagram Reels, YouTube veya TikTok bağlantıları için hazırlandı. Bağlantı indirme, JPG kare çıkarma ve Whisper ile yerelde zaman damgalı TXT/SRT üretme eklendi.
- Varsayılan 10 saniye örnekleme aralığı, en fazla 60 kare, ayrı çıktı klasörleri ve `tiny`, `base`, `small` model seçenekleri eklendi. Kullanıcı Türkçe ve İngilizce seçebiliyor veya dil algılamayı modele bırakabiliyordu.
- Üretilmiş konuşma videosu, sessiz dikey video, uzun video, bozuk dosya ve yerel HTTP indirmesiyle temel akışlar doğrulandı. Kaynak dosya bütünlüğü kontrol edildi.
- Instagram Reels denemesinde yaklaşık 73 saniyelik video indirildi. 8 JPG ve 19 Türkçe TXT/SRT bölümü üretildi. Bir özel adın yanlış yazılması, sonraki transkript düzenleyicisine ve terim alanına gerekçe oldu.
- Betikle başlatılan prototipten sonra destek dosyalarıyla birlikte çalışan taşınabilir Windows EXE ve masaüstü kısayolu hazırlandı.

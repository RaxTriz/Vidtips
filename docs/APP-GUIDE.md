# Vidtips kullanım kılavuzu

Bu kılavuz Vidtips 1.2.0 ana ekranındaki seçenekleri açıklar.

**1.2.1 ve sonrası:** **Dosya seç…** düğmesi yerel ses dosyalarını da kabul eder. Blerp ses klibi bağlantısını girip **Kuyruğa ekle** dediğinizde Vidtips, Blerp sayfasını tarayıcıda açmayı önerir. Hesabınızda **Download Audio** varsa klibi Blerp’ten indirip MP3 dosyasını Vidtips’te seçin. Ses, arşivdeki `ses/` klasörüne kopyalanır. İsterseniz **TXT / SRT transkript** seçeneğini açabilirsiniz. [Blerp’in indirme kılavuzu](https://blerp.com/blog/post/dmca-free-soundbites-for-content-creation)

![Vidtips 1.2.0 ana ekranı. Kaynak, sonuç klasörü, video kalitesi, kare ve transkript ayarları ile iş kuyruğu.](images/vidtips-main-window.png)

## Hızlı başlangıç

1. **Video bağlantısı veya yerel dosya** alanına tek bir video bağlantısı yapıştırın veya **Video seç…** ile bilgisayarınızdan bir dosya seçin.
2. **Sonuç klasörü** alanını kontrol edin. Görüntü almak için **Kareler**, konuşmayı yazıya dökmek için **TXT / SRT transkript** seçeneğini açın.
3. **Kuyruğa ekle** düğmesine basın. İş bitince listeden ilgili videoyu seçip **Sonucu aç** düğmesine basın.

## Video ve kayıt ayarları

| Seçenek | Anlamı ve kullanımı |
| --- | --- |
| **Video bağlantısı veya yerel dosya** | YouTube, Instagram Reels veya TikTok’tan tek bir video bağlantısı ya da bir yerel dosya yolu girin. **Video seç…** penceresinde birden çok yerel video seçerseniz Vidtips bunları mevcut ayarlarla sıraya ekler. |
| **Sonuç klasörü** | Arşivlerin kaydedileceği ana klasör. Temiz kurulumda varsayılan konum `%LOCALAPPDATA%\Programs\Vidtips\sonuclar` dizinidir. Ekrandaki kullanıcı dizini bilgisayarınıza göre değişir. **Klasör seç…** ile başka bir klasör seçtiğinizde Vidtips sonraki açılışta onu hatırlar. |
| **Video indirme kalitesi** | Yalnızca bağlantıdan indirilen videolar için 360p, 480p, 720p, 1080p, 1440p, 2160p veya **En yüksek** seçilebilir. Varsayılan 720p’dir. Seçilen çözünürlük sunulmuyorsa Vidtips önce onun altındaki en yüksek çözünürlüğü tercih eder. Sunulan tüm seçenekler daha yüksekse en düşük olanı seçer. Yerel dosya arşive özgün kalitesiyle kopyalanır. |

## Görüntü kareleri

| Seçenek | Anlamı ve kullanımı |
| --- | --- |
| **Kareler** | Videodan ayrı görüntü dosyaları üretir. Yalnızca konuşma metni gerekiyorsa kapatabilirsiniz. |
| **Zaman aralığı** | İlk kareyi alır, ardından belirlediğiniz saniye aralığına göre örnekler. **Aralık (sn)** varsayılan olarak 10’dur. Uzun videoda 60 kare sınırına uymak için aralık otomatik uzatılabilir. |
| **Sahne değişimi** | İlk kareyi ve görüntüde belirgin değişimler algılandığında yeni kareleri alır. Slayt veya ekran değişimlerini yakalamak için uygundur. Bu modda **Aralık (sn)** kullanılmaz. Çıktı en fazla 60 karedir. |
| **JPG / PNG** | **JPG** genellikle daha küçük dosya üretir ve kamera görüntüleri için uygundur. **PNG** kayıpsız sıkıştırma kullanır ve arayüz yazıları, grafikler ve slaytlar için uygundur. |
| **Kalite** | Varsayılan değer 80’dir. JPG’de sıkıştırma düzeyini, PNG’de kare çözünürlüğünü ayarlar. Kare başına sınır **1 MB (1.000.000 bayt)**. Bir kare bu sınırı aşarsa Vidtips çözünürlüğünü küçültür. |

## Konuşmayı yazıya dökme

| Seçenek | Anlamı ve kullanımı |
| --- | --- |
| **TXT / SRT transkript** | Konuşmayı zaman damgalı TXT metnine ve SRT altyazısına dönüştürür. Video sesi yoksa bu adım atlanır. |
| **Model** | **tiny** yaklaşık 73 MiB ve daha hızlıdır. **base** yaklaşık 139 MiB boyutunda, hız ve doğruluk arasında dengeli varsayılan seçenektir. **small** yaklaşık 461 MiB’dir ve zor kayıtlarda denenebilir. Sonuçlar ses kalitesine ve konuşmaya göre değişir. |
| **Dil** | **Otomatik** dil tespiti yapar. Videonun konuşma dilini biliyorsanız **Türkçe** veya **İngilizce** seçebilirsiniz. Bu alan çeviri yapmaz. |
| **Terimler / özel adlar** | Marka, ürün veya kişi adlarını konuşma tanıma için ipucu olarak ekleyin. Örneğin `Vidtips, Whisper, FFmpeg`. Model bu adları yine de yanlış yazabilir. |
| **Modeller** | Hangi modellerin çevrimdışı hazır olduğunu gösterir. Bir modeli önceden indirmek veya kaldırmak için kullanılır. İlk transkriptte gerekli model eksikse Vidtips yalnızca seçilen modeli indirir. Model hazır olduğunda yerel dosyaları çevrimdışı işleyebilirsiniz. |

## İş kuyruğu ve sonuçlar

- **Kuyruğa ekle** o anki ayarlarla bir iş oluşturur. Kuyruk işleri sırayla işler. Daha sonra değiştirdiğiniz seçenekler yeni işler için kullanılır.
- **Sonucu aç** seçili işin arşivini açar. İş başarısızsa **Hata ayrıntısı** düğmesi hata mesajını gösterir. Kısmi dosya varsa arşive de erişebilirsiniz.
- **Transkripti düzenle** tamamlanmış, altyazı dosyası bulunan işlerde etkinleşir. Metinde arayın, satırı seçip düzeltin ve **Bu saniyeden oynat** ile ilgili bölümü dinleyin. **Düzenlenmiş TXT/SRT kaydet** yeni kopyalar oluşturur ve ilk çıktıları korur.
- **Bekleyen işi iptal et** sırada bekleyen seçili işi iptal eder.
- **Yeniden dene** başarısız veya iptal edilmiş işi aynı ayarlarla yeni bir iş olarak kuyruğa ekler.

Vidtips sonuçları ay klasörü altında kaynak adı veya video kimliği ve işlem zamanıyla ayırır. Her arşivde ilgili çıktılar bulunur.

| Çıktı | İçerik |
| --- | --- |
| `video/video.*` | İndirilen video veya yerel kaynağın arşiv kopyası |
| `kareler/` | JPG veya PNG kareler |
| `transkript/` | Zaman damgalı TXT, SRT ve varsa düzenlenmiş kopyalar |
| `kaynak.json` | Kaynak adı veya bağlantısı, işlem zamanı ve varsa indirme kalitesi tercihi |

## Örnek kullanımlar

- **Yalnızca bağlantıdaki videoyu kaydetmek:** Video bağlantısını ekleyin, indirme kalitesini seçin, **Kareler** ve **TXT / SRT transkript** seçeneklerini kapatın.
- **Sunumun görsel özetini çıkarmak:** Yerel videoyu seçin, **Kareler → Sahne değişimi → PNG** kullanın. Konuşma önemliyse transkripti de açık bırakın.
- **Türkçe konuşmayı hızlıca yazıya dökmek:** **Kareler** seçeneğini kapatın, **TXT / SRT transkript** seçeneğini açık tutun ve **Türkçe** dilini seçin. Önce `base` ile başlayabilir, daha hızlı sonuç gerekiyorsa `tiny` deneyebilirsiniz.

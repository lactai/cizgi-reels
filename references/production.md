# Ses, zamanlama ve teslim

## Çalışma alanı

Windows PowerShell örneğinde K için aktif SKILL.md dosyasının bulunduğu gerçek dizini kullan. Proje kökünden çalış. WSL veya Linux ortamında değişken ve yol ayracını uyarla. API anahtarı yalnız çalıştıran işlemin ortamında veya güvenli gizli değişken yöneticisinde bulunmalı. Kullanıcıdan sohbet içine anahtar yazmasını isteme. voice.py otomatik .env okumaz.

```powershell
$K = "SKILL.md dosyasının bulunduğu dizin"
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install "numpy>=1.24" "Pillow>=10"
ffmpeg -version
ffprobe -version
$font = "C:\Windows\Fonts\arialbd.ttf"
& $py -B "$K/scripts/check.py" kontrol01
& $py -B "$K/scripts/render.py" kontrol01 "$K/scripts/check.py" $font --style A --preview
```

Test dizini yeni olmalı. İki satırda baş, orta ve son sessizliği bulunan sentetik test sinyali bekle. Yaklaşık 2,42 saniyelik toplam ve OK çıktısı, kelime kaymasının ve satır eklemenin doğrulandığı anlamına gelir. Deneme MP4'ü yalnız teknik kontrol içindir. Üretimde kaynağa benzer Türkçe glifli kalın yuvarlak yazı seç. Mevcutsa Nunito ExtraBold veya benzerini kullan. İ, ı, ğ, ş, ç, ö, ü ve büyük biçimlerini render ederek kontrol et.

## Ses yönetimi

- ELEVENLABS_API_KEY ve ELEVENLABS_VOICE_ID değişkenlerini değerlerini göstermeden denetle. Anlaşılır Türkçe, doğal orta-alt register, sakin erkek anlatıcı örneklerle uyumludur. Kullanıcının seçtiği sesi önceliklendir. Kaynak konuşmacının sesini klonlama. Ayrı karakter istenirse ilgili satırda örneğin "voice_env":"ELEVENLABS_ANNE_VOICE_ID" belirt. Tüm gerekli değerleri ilk ücretli çağrıdan önce kontrol et.
- story.json tam bir JSON dizisi olsun. Her id benzersiz ve kalıcı, text boş olmayan doğal Türkçe, emotion tek kısa İngilizce yönlendirme veya boş dize. Metne köşeli parantez, sahne komutu veya SSML koyma. Sayı ve kısaltmaları okunuşuyla yaz. Aynı duygu ve sesin sürdüğü kısa cümleleri birleştir. Tek sözcüğü ayrı üretmek tınıyı koparabilir. Yaklaşık 1–3 cümlelik duygu birimleriyle başla. Bir ses satırı birden çok görsel plan taşıyabilir.
- Merakta curious ile yükselen vurgu, şefkatte warmly ile yumuşayan başlangıç, tehlikede tense ile kısa ve net fiiller, kırgınlıkta sadly ile düşük bitiş, içten itirafta whispers ile yakın söyleyiş, rahatlamada relieved ile gevşeyen son, mizah finalinde dryly ile ciddi ton dene. Doğal anlatımda boş etiket yeter. Ton farkını ses yüksekliğiyle taklit etme. Duraklama, nefes, iç çekme ve efekt etiketleri ekleme. Etiketlerin etkisi sese bağlı. Yanlış okunursa değiştir veya kaldır. Aynı metinle yeni yorum gerekirse yalnız o satırda sayısal take değerini artır.
- Her satır ayrı Eleven v3 isteği, dil tr, stability 0.5, MP3 44.1 kHz, karakter hizalaması. Her yeni istek kredi tüketebilir. Başarılı yanıtlar build/cache altında yerel tutulur. Metin, ses, duygu veya take değişirse yeniden üretir. Anahtarları ve cache klasörünü kaynak kontrolüne alma. Hatalı yetkilendirme ve kota sorununda tekrarlama. Belirsiz ağ kesintisinde tekrar ücret olasılığını değerlendir. HTTP 429 için servis bekleme süresini uygula. Model veya zamanlama uyumsuzsa resmi belgeleri kontrol et. Başka bir TTS'ye sessizce geçme.
- Resmî kaynaklar [zamanlı ses](https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps) ve [duygu etiketleri](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-do-audio-tags-work-with-eleven-v3-and-v4).

```powershell
& $py -B "$K/scripts/voice.py" story.json build --db -48 --ms 35
```

## Sessizlik ve senkron

1. Sesi kuru, müziksiz işle. Kod 44.100 Hz mono PCM üzerinde yaklaşık 5 ms RMS pencerelerinde çalışır. İlk ve son aktif pencere dışını atar. İçeride eşiğin altında en az 35 ms süren her aralığın tamamını kaldırır. Korunan parçaların sınırına en fazla 2 ms kazanç eğrisi uygular. Ek durak veya satır arası dolgu koymaz. Kelime içindeki doğal düşük enerjili sesleri korumak için her sıfır örneğini kesme.
2. kept çiftleri her kaynak satırının dahil başlangıç, hariç bitiş örnekleridir. Yeni zaman = önceki satırların korunmuş toplam süresi + kaynak zamanına kadar korunmuş parçaların toplamı. timeline.json içindeki start ve end saniye olarak mutlak değerlerdir. Etiketler görünmez. Harf eşlemesi yoksa tahmini süreyi nihai altyazı olarak kullanma. Sesi yeniden hizala veya hatayı gider.
3. Artık boşluğu denetle. Aşağıdaki ölçümde bulunan aralıkları dinle. Hâlâ belirgin sessizlik varsa --ms 25 veya --db -45 ile yeniden dene. Fısıltı, s, ş, f veya kelime sonları kesildiyse --db -54 veya --ms 45 dene. Parametre değişince aynı cache ile tekrar çalıştır. Yüksek sesli soluk sessizlik değildir. Rahatsız eden nefesi ayrı incele, gerekirse satırı yeniden üret. Amaç tüm algılanan boşlukların sıfır dolgu ile çıkması ve hecelerin korunması.
4. Kurgu istenen süreden uzunsa metin değişikliği yetkin dahilindeyse tekrarları azalt. Hazır metni izinsiz kısaltma. Sabit süre için sona sessizlik ekleme. Müzik ayrıca istenirse kullanım hakkı olan enstrümantal parçayı kırpma bittikten sonra konuşmanın altında miksle. Sesin başlangıcını kaydırma. Kuru konuşmayı sakla.

```powershell
ffmpeg -hide_banner -i build/voice.wav -af "silencedetect=noise=-48dB:d=0.035" -f null -
```

## Çizim motoru sözleşmesi

P/art.py bağımsız bir Python modülü olsun. Aşağıdaki iskelette çizim işlevlerini seçilen referansa göre gerçekten uygula. Bağımlı dosyaları __file__ ile çöz. Modül yüklenirken render veya API başlatma. Yerel projede oluşturduğun güvenilir çizim kodunu çalıştır.

```python
STYLE = "A"
def frame(t, row, lines, size):
    # t mutlak saniye, row etkin ses satırı, lines tüm zaman çizelgesi
    # size prova için (432,768), final için (1080,1920)
    words = row["words"]
    active = max((j for j,v in enumerate(words) if v["start"] <= t), default=0)
    pose = choreography(row["id"], active, t, words, lines)
    return paint_scene(size, pose)  # tam boyutlu PIL.Image, yazısız
```

Örnek story.json için A02 ile ikili planı kur. s01'de “uzattı” sözcüğüne kâğıdın bankoya temasını bağla. s02'de memurun gözleri kâğıda insin. s03'te Temel'e yaklaş ve “ücretsizse” sözcüğünde kaşı kaldır. Eylem anahtarlarını ilgili words dizisinden bul. Metin revize edildiğinde indis ve sözcük eşleşmesini yeniden doğrula. Aynı kelime tekrarlanırsa kaçıncı kullanım olduğunu belirt. Her planın başlangıç ve bitişini kesinleştir. Son kelime biterken hareket tamamlanmış olsun.

- Her iki profilde de yazı ortası kadraj yüksekliğinin yaklaşık %74,5'inde. Bir veya iki satır, kalın yuvarlak kırık beyaz harfler, koyu kahve kontur, yalnız söylenen kelimede altın sarısı vurgu kullan. A'da kısa replikleri, B'de anlamlı söz gruplarını bir arada tut. Kameradan bağımsız çiz. Önemli jestleri ve ilan metnini bu bandın dışında tut.
- Altyazı tek kelimede taşıyorsa okunaklı ölçüde font ayarla veya uzun kelimeyi doğal yerinden böl. Anlamı bozan gruplarda projenin yerel render kopyasında groups işlevini düzenle. Türkçe harfleri ASCII'ye çevirme.

```powershell
& $py -B "$K/scripts/render.py" build art.py $font --style A --preview
& $py -B "$K/scripts/render.py" build art.py $font --style A
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration,pix_fmt -of json build/final.mp4
ffmpeg -v error -i build/final.mp4 -f null -
```

STYLE ve --style aynı harf olmalı. Başarı ölçütleri 1080 × 1920, 30 fps, H.264 yuv420p, AAC, görüntü-ses süre farkı en çok bir kare + AAC yuvarlama payı. İlk, orta ve son kelimeleri görüntüyle karşılaştır. Hedef en fazla bir kare kayma. Bozuk kare, yanlış el, fazladan nesne, siyah kuyruk, mekanik tekrar, duygu etiketi okunması ve ses patlaması olmamalı. Prova ile final farklı ölçeklerde olduğundan yazıyı finalde de kontrol et.

## Anahtarsız prova

Gerçek ses yoksa [draft.py](../scripts/draft.py) ile ayrı ve yeni bir klasörde geçici süreler oluştur. Sıfır PCM yalnız video kabının saatini sağlar. Prova dizinini build yerine kullanma. Konuşma geldiğinde tüm anahtar kareleri gerçek zamanlardan yeniden hesapla.

```powershell
& $py -B "$K/scripts/draft.py" story.json sessiz01
& $py -B "$K/scripts/render.py" sessiz01 art.py $font --style A --preview
```

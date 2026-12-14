# Çizgi Reels (Codex Skill)

Türkçe bir hikâyeyi, fıkrayı, kıssayı veya hazır seslendirme metnini; paket içindeki görsel referans stillerine sadık kalarak kodla (Python + Pillow) canlandırılan, ElevenLabs destekli, boşluksuz sesli ve kelime bazlı senkron altyazılı **9:16 dikey (Reels / Shorts)** videolara dönüştüren bir **Codex skill** paketidir.

## Özellikler

- **İki Görsel Profil:**
  - **Profil A:** Gündelik diyaloglar ve fıkralar için (20–30 sn, önden/üç çeyrek çizim stili).
  - **Profil B:** Tarihî kıssa ve saray öyküleri için (45–60 sn, yandan/profil çizim stili).
- **Tamamen Kodla Üretilen 2D Animasyon:** Referans kareleri kopyalamadan Python/Pillow ile karakter, poz, sahne derinliği ve kamera hareketi üretimi.
- **ElevenLabs v3 Seslendirme & Önbellekleme:** Duygu etiketli (`calmly`, `curious`, `dryly`, `warmly` vb.) Türkçe anlatım, yerel `cache` desteğiyle gereksiz kredi harcamadan revizyon.
- **Otomatik Sessizlik Kırpma & Kelime Senkronu:** 44.1 kHz PCM üzerinde sessizliklerin temizlenmesi, karakter hizalamasının yeniden haritalanması ve söylenen kelimenin anlık vurgulanması.
- **Anahtarsız Prova Modu:** ElevenLabs API anahtarı olmadan `draft.py` ile sessiz önizleme (storyboard/animasyon kontrolü).

## Gereksinimler

- **Python 3.10+**
- **FFmpeg** ve **ffprobe** (sistem `PATH` üzerinde erişilebilir olmalı)
- Python paketleri: `requirements.txt` (`numpy>=1.24`, `Pillow>=10`)
- Türkçe karakter destekli kalın yuvarlak bir `.ttf` fontu (ör. Nunito ExtraBold veya sistemdeki bold bir font)
- **ElevenLabs API Anahtarı** ve bir **Voice ID** (yalnızca sesli final üretim için; sessiz prova için gerekmez)

## Kurulum

### 1. Skill'i Codex dizinine kopyala

**Windows (PowerShell):**
```powershell
git clone https://github.com/lactai/cizgi-reels.git "$HOME\.codex\skills\cizgi-reels"
```

**macOS / Linux:**
```bash
git clone https://github.com/lactai/cizgi-reels.git ~/.codex/skills/cizgi-reels
```

### 2. Ortam değişkenlerini ayarla (Sesli üretim için)

`scripts/voice.py` güvenlik gereği `.env` dosyasını otomatik okumaz. Anahtarları çalıştırdığın terminal oturumunda veya sistem ortam değişkenlerinde tanımla:

**Windows (PowerShell):**
```powershell
$env:ELEVENLABS_API_KEY="sk_..."
$env:ELEVENLABS_VOICE_ID="ses_kimligi"
```

**macOS / Linux:**
```bash
export ELEVENLABS_API_KEY="sk_..."
export ELEVENLABS_VOICE_ID="ses_kimligi"
```

*(İsteğe bağlı olarak farklı karakter sesleri için `ELEVENLABS_<KARAKTER>_VOICE_ID` değişkenleri tanımlanabilir.)*

## Kullanım

Codex içinde skill'i `$cizgi-reels` ile çağırabilirsin:

```text
$cizgi-reels ile şu fıkrayı Profil A stilinde seslendir ve dikey video olarak üret: ...
```

```text
$cizgi-reels ile adalet konulu 50 saniyelik bir saray kıssası yaz ve Profil B stilinde animasyon videosunu hazırla.
```

```text
$cizgi-reels ile şu metni sadece sessiz önizleme olarak canlandır: ...
```

## Klasör Yapısı

```text
cizgi-reels/
├── SKILL.md                  # Ana skill yönergesi ve üretim akışı
├── README.md                 # Proje açıklaması ve kurulum rehberi
├── LICENSE                   # MIT lisansı
├── requirements.txt          # Python bağımlılıkları
├── .gitignore                # Git hariç tutma kuralları
├── agents/
│   └── openai.yaml           # Codex arayüz ve tetikleme yapılandırması
├── assets/
│   ├── icon.svg              # Skill ikonu
│   ├── A01.jpg ... A12.jpg   # Profil A görsel stil referansları
│   └── B01.jpg ... B12.jpg   # Profil B görsel stil referansları
├── references/
│   ├── art.md                # Çizim, oran, renk ve hareket rehberi
│   ├── production.md         # Ses, zamanlama, render ve kalite rehberi
│   └── story.json            # Örnek hikâye şeması
└── scripts/
    ├── voice.py              # ElevenLabs v3 ses üretimi ve sessizlik kırpma
    ├── draft.py              # API anahtarsız geçici zamanlama üretici
    ├── render.py             # Kare işleme, altyazı bindirme ve MP4 muxing
    └── check.py              # Çevrimdışı teknik regresyon testi
```

## Hızlı Teknik Doğrulama

Kurulumdan sonra sisteminin hazır olduğunu test etmek için boş bir çalışma klasöründe çalıştırabilirsin:

**Windows (PowerShell):**
```powershell
$K = "$HOME\.codex\skills\cizgi-reels"
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r "$K\requirements.txt"
.\.venv\Scripts\python.exe -B "$K\scripts\check.py" kontrol01
.\.venv\Scripts\python.exe -B "$K\scripts\render.py" kontrol01 "$K\scripts\check.py" "C:\Windows\Fonts\arialbd.ttf" --style A --preview
```

**macOS / Linux:**
```bash
K="$HOME/.codex/skills/cizgi-reels"
python3 -m venv .venv
./.venv/bin/python -m pip install -r "$K/requirements.txt"
./.venv/bin/python -B "$K/scripts/check.py" kontrol01
# macOS örneği: /System/Library/Fonts/Supplemental/Arial Bold.ttf
# Linux örneği: /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
./.venv/bin/python -B "$K/scripts/render.py" kontrol01 "$K/scripts/check.py" "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" --style A --preview
```

`check.py` çıktısında `OK` görüyorsan ve `kontrol01/preview.mp4` oluşuyorsa ses kırpma, zamanlama ve render hattı sorunsuz çalışıyor demektir.

## Lisans

Bu proje [MIT Lisansı](LICENSE) altında lisanslanmıştır.

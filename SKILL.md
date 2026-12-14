---
name: cizgi-reels
description: Türkçe bir hikâyeyi, fıkrayı, kıssayı veya hazır seslendirme metnini paketteki Temel ve gazete ilanı veya padişah ve kurtlar çizgi referanslarına sadık, kodla canlandırılan 9:16 Reels veya Shorts videosuna dönüştür. Kullanıcı bu referanslardaki çizimi, duygulu ElevenLabs anlatımı, boşluksuz ses ve eşzamanlı altyazı istediğinde kullan. Senaryo, çizim kodu, sahne planı, ses, zamanlama veya mevcut projenin revizyonu için de uygundur.
---

# Çizgi Reels

## İşi başlat

- Türkçe çalış. Hazır metni sözcük sırasını koruyarak kullan. Yalnız konu verildiyse A için 20–30 saniyelik, B için 45–60 saniyelik, ilk cümlede somut bir olayla başlayan hikâye yaz. Sonucu önceden söyleme. Karakterin seçimini ve sonucunu göster. Son repliğin ardından gereksiz öğüt, takip çağrısı, logo, jenerik veya boş kapanış ekleme.
- Sadece metin, storyboard veya test istendiyse kapsamı orada bitir. Video istendiyse mümkün olan tüm üretim ve doğrulama adımlarını çalıştır. Kullanıcıya kod yazdırma.
- Bu dosyanın dizinini K, yeni proje dizinini P kabul et. Tüm üretilenleri P içinde tut. K üzerinde çalışma çıktısı bırakma. Windows'ta python yerine gerekirse py kullan. Python 3.10+, numpy, Pillow 10+, FFmpeg ve ffprobe denetle. Eksikleri proje sanal ortamında tamamla. Ses anahtarlarını yazdırma.
- Önce [çizim ve hareket rehberini](references/art.md) oku. Kullanıcı referans belirttiyse onu seç. Belirtmediyse fıkra ve gündelik diyaloglarda A (Temel ve gazete ilanı), tarihî kıssa ve saray öykülerinde B (padişah ve kurtlar) seç. Kararsızsan A kullan. Tek projede yalnız bir profil kullan. O profilin assets/ altındaki on iki JPG dosyasını görsel olarak aç. Kaynak kareleri doğrudan sahneye yapıştırma, üzerlerindeki altyazıyı aktarma. Kareleri göremiyorsan tahminle farklı bir çizim üretme. Önce erişimi düzelt.
- [Ses ve yapım rehberini](references/production.md) oku. P/plan.md içine profil, sabit karakter tanımları, sahneler, eylem sözcükleri, duygu, kostüm ve eşya devamlılığı yaz. Kullanıcıya gereksiz onay turu açma.

## Üretim sırası

1. P/story.json oluştur. [Örneğin](references/story.json) biçimini kullan. Anlatıcı ve repliklerde tek ses, değişen yorum varsay. Ayrı ses açıkça istenirse voice_env kullan. Önce metni ve duygu etiketlerini denetle.
2. Aynı karakterin tam boy, yakın yüz ve eylem pozunu kodla çiz. P/art.py içindeki frame işlevini kullan. Bir yakın ve bir genel planı seçilen JPG'lerle yan yana görsel olarak denetle. Düzeltmeden seri üretime geçme. Çizim, poz, yüz ifadesi, sahne derinliği ve renk kilitlerini tek tek doğrula. Basit şekillerle geçici taslakları nihai kabul etme.
3. [scripts/voice.py](scripts/voice.py) ile gerçek Türkçe ses üret. Önceki değişmemiş satırların önbelleğini koru. Anahtar yoksa mevcut ses ve gerçek zamanlama verisini ara. Yoksa [scripts/draft.py](scripts/draft.py) ile çizim ve animasyonu geçici zamanlarla hazırla, çıktıyı sessiz önizleme diye adlandır, eksik ayarı bildir. Sahte konuşma kullanma.
4. P/build/timeline.json içindeki kırpılmış kelime zamanlarını oku. Hareketi, sahne kesimini ve dudakları bu verilere bağla. P/art.py ve gerektiğinde ayrı karakter, mekân, poz modüllerini üret. [scripts/render.py](scripts/render.py) ile önce düşük çözünürlüklü prova sonra tam kalite MP4 üret. Altyazıyı tek kez render.py ekler.
5. [scripts/check.py](scripts/check.py) yalnız teknik regresyon testidir. Görsel örnek veya hikâye üreteci olarak kullanma. Yeni kurulum ve motor değişiminde yapım rehberindeki testi çalıştır.
6. İlk kareyi, her plan ortasını, her temas ve kesimin iki yanını, son kareyi izle. Sesli çıktıyı dinle. Hataları kaynak kodunda düzelt ve yeniden işle. Sahne karşılaştırmaları ile ses kesim ölçülerini P/qa.md içinde kaydet. Gerçekte yapamadığın kontrolü geçti sayma.
7. Kullanıcıya oynatılabilir final.mp4, istediği kaynak ve metin dosyalarını ver. Çıktı süresini, kullanılan profili, ses durumunu ve kalan sınırlamaları kısa bildir. Gizli bilgi, servis yanıtı, önbellek veya test sesini teslim etme. Önceki başarılı sürümü revizyonda koru.

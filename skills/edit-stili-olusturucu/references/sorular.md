# Soru turu

## Nasıl sorulur

- Her mesajda **tek soru**. Cevabı bekle.
- 2-4 hazır seçenek ver, her birini günlük dille ve gözünde canlandıracağı şekilde anlat.
- Bir seçeneği "önerim" diye işaretle; önerin önceki cevaplara dayansın.
- "Bilmiyorum" derse sen seç, tek cümleyle neden seçtiğini söyle, geç.
- Soru sorma aracın varsa (AskUserQuestion) onu kullan, yoksa numarayla yaz.
- Teknik kelime kullanma. "Punch-in" değil, "kesimlerde yakınlaşıp uzaklaşma".
- Kullanıcı bir cevapta birkaç soruyu yanıtlarsa tekrar sorma. "Gerisini sen seç" derse sorma, seç.
- Her 5 soruda bir kaçta kaç olduğunu söyle.

Başta sor: **"Hızlı kurulum mu (10 soru, 3-4 dakika), detaylı mı (20 soru civarı, daha isabetli)?"**
Hızlıda sadece A bölümü; detaylıda A + B. Atlanan B maddelerini
`kurgu-ilkeleri.md` içindeki video türü tablosundan doldur ve bunu söyle.

## A. Temel sorular

| # | Soru | Seçenek örnekleri | Ayar |
|---|---|---|---|
| A1 | Ne tür videolar çekiyorsun? | kısa bilgi, hikaye, ders, ürün tanıtımı, yorum | tür tablosu |
| A2 | Nerede yayınlanacak? | Reels / TikTok / Shorts, YouTube yatay, LinkedIn, hepsi | `platform` |
| A3 | Format ve çekim? | dikey çekiyorum; yatay çekip dikey istiyorum (kırp / arkası bulanık); yatay kalsın | `format`, `kadraj` |
| A4 | Kesim temposu? | hızlı, orta, sakin, hiç kesme | `kesim.*` |
| A5 | İlk saniyeler? | üstte büyük başlık, çarpıcı cümle başa, ikisi, düz | `hook.*`, `acilis` |
| A6 | Yakınlaştırma ve geçiş? | kesimlerde yakın-uzak, yavaş yaklaşma, karışık, sabit; geçiş: sert, parlama, karartma | `zoom.*`, `gecis.*` |
| A7 | Altyazı görünümü? | kalın beyaz + renkli kelime, kelimenin arkasında kutu, satır kutulu, sade, yok | `altyazi.stil`, `vurgu` |
| A8 | Altyazı yeri ve miktarı? | altta 3 kelime, ortada 2 kelime, altta tam cümle | `konum`, `kelime_sayisi` |
| A9 | Görsel öğe? | yazı kartları, kendi görsellerim, ikisi, hiç | kurallar, `ogeler` |
| A10 | Müzik, ses efekti, renk? | müzik (dosya yolu) / yok; whoosh, pop, yok; doğal, sıcak, soğuk, sinematik, canlı | `muzik`, `efekt`, `renk` |

## B. Detay soruları

| # | Soru | Neden | Ayar / kural |
|---|---|---|---|
| B1 | Videoların kime hitap ediyor ve izleyince ne yapsınlar? | başlık ve kart dili | kurallar |
| B2 | Hedef süre? (30 sn altı, 30-60, 60-90, süre önemli değil) | ne kadar sert kesileceği | kurallar |
| B3 | Takılma, tekrar, "şey / yani" ne olsun? (hepsini temizle, sadece tekrarlar, doğal kalsın) | kesim | `kes` kuralı |
| B4 | Font? (kalın dar: Anton; yuvarlak modern: Poppins; sade: Arial; kendi fontum) | görünüm | `altyazi.font` |
| B5 | Marka rengin var mı? Vurgu ve başlık zemini ne olsun? | tutarlılık | `vurgu_renk`, `hook.zemin`, `hook.renk` |
| B6 | Altyazı ekrana nasıl gelsin? (direkt, küçükten büyüyerek, yumuşak belirerek) | hareket | `altyazi.animasyon` |
| B7 | Altyazı tamamı büyük harf mi? | görünüm | `buyuk_harf` |
| B8 | Başlık ne tonda olsun? (soru, iddia, vaat, sayı) | hook yazımı | kurallar |
| B9 | Üstte ilerleme çubuğu ister misin? | izlenme hissi | `ilerleme_cubugu` |
| B10 | Nerede çekiyorsun? Arkada gürültü olur mu? | ses | `ses_temizle` |
| B11 | Video nasıl bitsin? (son sözle, takip çağrısı kartı, yorum çağrısı) | kapanış | kurallar, kart |
| B12 | Editte **asla** istemediğin ne? | en değerli kural | "Asla" listesi |

Font seçeneklerini anlatırken görsel gösteremiyorsan bunu söyle; ilk versiyonda görüp değiştirebilir.

## Örnek videolar (sorulardan sonra)

> "Şimdi editini beğendiğin 2-4 örnek video ver: dosya yolu ya da link. Örnekler birbirine yakın olsun,
> atla deve olmasın. Hepsi aynı tarzda olursa aklındaki şeye çok daha hızlı yaklaşırız."

- Link açılmazsa (Instagram ve TikTok sık sık giriş ister) videoyu indirmesini ya da ekran kaydı almasını iste.
- Örnek vermek istemiyorsa devam et, ama sonucun daha genel olacağını söyle.
- Analiz için `ornek-analizi.md` dosyasını uygula.

## Bitirirken

Stili 8-10 maddede özetle, "değiştirmek istediğin var mı?" diye sor, sonra skill'i yaz.

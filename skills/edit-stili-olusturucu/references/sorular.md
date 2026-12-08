# Soru listesi

Kurallar:
- Her mesajda **tek soru**. Cevabı bekle.
- 2-4 hazır seçenek ver, her seçeneği günlük dille anlat. "Bilmiyorum" derse sen seç ve söyle.
- Soru sorma aracın varsa (AskUserQuestion) onu kullan, yoksa seçenekleri numarayla yaz.
- Teknik kelime kullanma ("punch-in" yerine "kesimlerde hafif yakınlaşıp uzaklaşma").
- Kullanıcı bir cevapta birkaç soruyu yanıtlarsa onları tekrar sorma.

Başta şunu söyle: "10 kısa soru soracağım, sonra beğendiğin birkaç örnek video isteyeceğim."

| # | Soru | Seçenek örnekleri | Ayar |
|---|---|---|---|
| 1 | Videoların nerede yayınlanacak? | Reels / TikTok / Shorts, YouTube yatay, LinkedIn, hepsi | `platform` |
| 2 | Format ne olsun? | Dikey 9:16, yatay 16:9, kare 1:1, 4:5. Yatay çekip dikey istiyorsa: kırpılsın mı, arkası bulanık mı? | `format`, `kadraj` |
| 3 | Kesim temposu? | Hızlı (nefes boşluğu bile gider), orta, sakin, hiç kesme | `kesim.*` |
| 4 | İlk saniyeler nasıl açılsın? | Üstte büyük başlık, en çarpıcı cümle başa alınsın, ikisi, düz başlasın | `hook.*`, plan `acilis` |
| 5 | Sahneler arası geçiş? | Sert kesim, beyaz parlama, kısa karartma | `gecis.*` |
| 6 | Yakınlaştırma ve kamera hareketi? | Kesimlerde yakın-uzak, yavaş yaklaşma, karışık, hiç | `zoom.*` |
| 7 | Altyazı nasıl olsun? Bunu iki adımda sor: önce görünüm (font, boyut, renk, kutulu mu), sonra konum ve kelime vurgusu | Kalın beyaz + sarı kelime, kutulu, sade küçük, altyazı yok | `altyazi.*` |
| 8 | Görsel öğe ve b-roll? | Sadece yazı kartları, kendi görsellerimi vereceğim, ikisi, hiç | kurallar + plan `ogeler` |
| 9 | Müzik ve ses efekti? | Kendi müziğim (dosya yolunu iste), müzik yok. Geçiş sesi: whoosh, pop, yok | `muzik.*`, `efekt.*` |
| 10 | Renk ve genel hava? | Doğal, sıcak, soğuk, sinematik, canlı, siyah-beyaz | `renk` |

## Örnek videolar (sorulardan sonra)

Şöyle iste:

> "Şimdi editini beğendiğin 2-4 örnek video ver: dosya yolu ya da link. Örnekler birbirine yakın olsun,
> atla deve olmasın. Hepsi aynı tarzda olursa aklındaki şeye çok daha hızlı yaklaşırız."

- Link açılmazsa (Instagram ve TikTok sık sık giriş ister) videoyu indirmesini ya da ekran kaydı almasını iste.
- Örnek vermek istemiyorsa devam et, ama sonucun daha genel olacağını söyle.
- Örnekler birbirinden çok farklıysa farkı söyle ve hangisine daha yakın olmak istediğini sor.
- Örnekler cevaplarla çelişiyorsa (cevap "sakin", örnekler çok hızlı) hangisinin geçerli olduğunu sor.

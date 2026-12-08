---
name: {{AD}}
description: Kullanıcının kişisel video kurgu stili. "videomu editle", "bu videoyu kurgula", "benim stilimle editle", "{{AD}}", "notlarımı uygula", "feedback verdim", "mini editörden gönderdim" dendiğinde ya da kullanıcı kurgulanacak bir video dosyası verdiğinde kullan.
---

# Benim edit stilim

Bu skill kullanıcının video editörü. İnsan diliyle kurallar aşağıda, makine ayarları `stil.json` içinde.
Çelişirse sıra: kullanıcının o anki isteği, "Asla" listesi, "Öğrenilen kurallar", "Kurallarım",
`referans/kurgu-ilkeleri.md`. Kullanıcıyla sade Türkçe konuş.

`SKILL` bu dosyanın klasörü. Python komutu Windows'ta `python` ya da `py`, Mac'te `python3`.
Yolları tırnak içinde ver.

## Ben kimim, ne çekiyorum

<!-- Video türü, kitle, platform, hedef süre, izleyiciden beklenen hareket. -->

## Kurallarım

### Kesim ve tempo
<!-- boşluk eşiği, tekrar ve dolgu kelimeler, korunacak sessizlikler -->

### Açılış
<!-- ilk 3 saniye, başlık tonu ve uzunluğu, cümle başa alma -->

### Hareket ve geçiş
<!-- zoom türü, miktarı, hangi anlarda; geçiş -->

### Altyazı
<!-- font, boyut, renk, vurgu, konum, kelime sayısı, animasyon, büyük harf -->

### Yazı kartları ve görseller
<!-- ne zaman, ne yazar, kaç kelime, sıklık, görsel istenir mi -->

### Ses ve renk
<!-- müzik, efekt, ses temizleme, renk -->

### Kapanış
<!-- nasıl biter, çağrı kartı -->

### Format
<!-- en boy oranı, kadraj, ilerleme çubuğu -->

## Asla

<!-- Kullanıcının istemediği şeyler. -->

## Örneklerimden öğrenilen

<!-- Örnek videolarda ortak görülen biçim özellikleri. -->

## Öğrenilen kurallar (feedback'ten)

<!-- Her satır: tarih, kural, hangi nottan çıktığı. Eskiyle çelişen yeni kural eskisinin yerine geçer. -->

## Bir videoyu editlemek

1. `python "SKILL/scripts/edit.py" hazirla "<video>"`. Video yanında `<ad>-edit` klasörü açılır.
   Orijinal videoya dokunulmaz. Aynı videoda ikinci kez çalıştırma gerekmez.
2. **Oku ve bak:** döküm, `inceleme.json` (duraklama, dolgu, tekrar adayları), `onizleme.jpg`.
   - Yanlış yazılan kelimeleri `dokum.json` içinde düzelt (sadece `k`, zamanlar kalsın).
   - Yüz kadrajda değilse `kadraj_x` ayarla (0 sol, 0.5 orta, 1 sağ).
3. **Kurgu notu çıkar** (`referans/kurgu-ilkeleri.md`): videonun tek cümlelik fikri, bölümler,
   en güçlü cümle, görsel gerektiren anlar.
4. `plan.json` yaz (`referans/stil-ve-plan.md`): önce `kes`, sonra `hook`, sonra `ogeler`, en son `anahtar`.
   Bütün zamanlar kaynak videonun saniyesi.
5. `python "SKILL/scripts/edit.py" render "<proje>"`.
6. `referans/kalite-kontrol.md` adımlarını uygula. Sorun varsa düzelt, tekrar render et.
7. Kısa teslim mesajı yaz ve videoyu `mini-editor` skill'i ile aç.

## Feedback gelince

1. `python "SKILL/scripts/edit.py" notlar "<proje>"`. Her notun kaynak videodaki karşılığını gösterir.
2. `referans/feedback-sozlugu.md` ile notu somut değişikliğe çevir.
3. Sadece bu videoya ait olan `plan.json` içine; kalıcı olan `stil.json` ve "Öğrenilen kurallar" içine.
4. "Beğendim" notlarını da kural olarak yaz.
5. Render, kalite kontrol, mini editör. Eski versiyonlar silinmez.
6. Neyi değiştirdiğini ve hangisini kalıcı yaptığını kısaca söyle.
7. Ayar yetmiyorsa `scripts/edit.py` bu kullanıcının kendi kopyası: geliştirebilirsin, sonra test render al.
   Yapamadığını açıkça söyle.

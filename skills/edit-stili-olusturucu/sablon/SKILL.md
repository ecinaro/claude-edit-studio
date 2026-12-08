---
name: {{AD}}
description: Kullanıcının kişisel video kurgu stili. "videomu editle", "bu videoyu kurgula", "benim stilimle editle", "{{AD}}", "notlarımı uygula", "feedback verdim", "mini editörden gönderdim" dendiğinde ya da kullanıcı kurgulanacak bir video dosyası verdiğinde kullan.
---

# Benim edit stilim

Bu skill kullanıcının video editörü. Makine ayarları `stil.json` içinde, insan diliyle kurallar aşağıda.
Ayar ve plan alanlarının tamamı: `stil-ve-plan.md`. Kullanıcıyla sade Türkçe konuş, teknik terim kullanma.

Aşağıdaki komutlarda `SKILL` bu dosyanın bulunduğu klasör. Python komutu Windows'ta `python` ya da `py`,
Mac'te `python3`. Yolları tırnak içinde ver.

## Kurallarım

<!-- Cevaplardan ve örnek videolardan çıkan net maddeler. Her madde uygulanabilir olsun. -->

### Tempo ve kesim

### Açılış (hook)

### Geçiş ve kamera hareketi

### Altyazı

### Görsel öğeler ve b-roll

### Müzik, ses, renk

### Format ve platform

## Öğrenilen kurallar (feedback'ten)

<!-- Her satır: tarih, kural, hangi nottan çıktığı. Eskiyle çelişen yeni kural eskisinin yerine geçer. -->

## Bir videoyu editlemek

1. `python "SKILL/scripts/edit.py" hazirla "<video>"` çalıştır. Video yanında `<ad>-edit` klasörü açılır.
   Orijinal videoya dokunulmaz.
2. Çıkan dökümü ve `onizleme.jpg` karelerini oku.
   - Yanlış yazılmış kelimeleri `dokum.json` içinde düzelt (sadece `k` alanı, zamanlar kalsın).
   - Yüz kadrajın dışında kalıyorsa `plan.json` içinde `kadraj_x` ayarla (0 sol, 0.5 orta, 1 sağ).
3. Kurallarıma göre `plan.json` yaz: hook metni, tekrar ve hatalı alınan yerleri `kes`,
   vurgulanacak kelimeler `anahtar`, söyleneni destekleyen yazı ve görseller `ogeler`.
   Bütün zamanlar kaynak videonun saniyesi.
4. `python "SKILL/scripts/edit.py" render "<proje>"` çalıştır.
5. `python "SKILL/scripts/edit.py" kare "<proje>" 1 5 10` ile birkaç kare al ve bak: altyazı okunuyor mu,
   yüz kapanıyor mu, kadraj doğru mu. Sorun varsa düzeltip tekrar render et.
6. Videoyu mini editörde aç: `mini-editor` skill'ini kullan.

## Feedback gelince

1. `python "SKILL/scripts/edit.py" notlar "<proje>"` çalıştır. Her notun kaynak videodaki karşılığını gösterir.
2. Her notu ikiye ayır:
   - **Sadece bu video** (örnek: "bu cümle çıksın") -> `plan.json`.
   - **Hep böyle olsun** (örnek: "altyazı çok küçük") -> `stil.json` ve "Öğrenilen kurallar".
   - Emin değilsen tek bir kısa soru sor: "Bunu her videoda uygulayayım mı?"
3. "Beğendim" notları da kuraldır: neyin beğenildiğini "Öğrenilen kurallar"a yaz ki kaybolmasın.
4. Yeni versiyonu render et (eskisi silinmez), neyi değiştirdiğini kısa maddelerle söyle ve mini editörde aç.
5. Yapamadığın bir istek olursa açıkça söyle. Ayar yetmiyorsa `scripts/edit.py` bu kullanıcının kendi
   kopyası, geliştirebilirsin; sonra test render al.

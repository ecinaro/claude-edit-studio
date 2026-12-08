---
name: mini-editor
description: Videoyu oynatıp saniye saniye "beğendim / beğenmedim" notu bırakılan küçük yerel sayfayı açar; notlar Claude'un okuyacağı feedback.json dosyasına yazılır. "mini editörü aç", "videoyu oynat", "feedback vereceğim", "videoya not bırakacağım", "/mini-editor" dendiğinde ya da yeni bir edit versiyonu hazır olduğunda kullan.
---

# Mini editör

`SKILL` = bu dosyanın klasörü. Python komutu Windows'ta `python` ya da `py`, Mac'te `python3`.

## Açmak

Proje klasörü (en yeni vN.mp4 açılır) ya da doğrudan bir video ver:

`python "SKILL/scripts/sunucu.py" "<proje klasörü ya da video>"`

- Komutu **arka planda** çalıştır (run_in_background). Kullanıcı "Claude'a gönder" deyince komut kendiliğinden biter.
- Çıktıdaki `http://127.0.0.1:...` adresini kullanıcıya yaz. Sayfa tarayıcıda kendiliğinden açılır.
  Claude içinde gömülü bir tarayıcı / önizleme aracın varsa adresi orada da aç ve
  komuta `--tarayici-yok` ekle.
- Kullanıcıya şunu söyle: "Videoyu izle, bir yere not bırakmak için çubuğa tıkla. Bitince
  'Claude'a gönder' düğmesine bas."

## Notları okumak

Komut bitince (ya da kullanıcı "gönderdim" deyince) videonun yanındaki `<video adı>.feedback.json`
dosyasını oku. Edit projesiyse `edit.py notlar "<proje>"` daha ayrıntılı çıktı verir; kişisel edit
skill'indeki **Feedback gelince** adımlarını uygula.

```json
{ "video": "v1.mp4", "durum": "gonderildi", "genel_not": "...",
  "notlar": [ { "saniye": 4.2, "tepki": "begenmedim", "not": "altyazı küçük" } ] }
```

`tepki`: `begendim`, `begenmedim`, `not`. `durum` `taslak` ise kullanıcı henüz göndermemiş; notlar yine kayıtlıdır.
Sayfa sadece bu bilgisayarda açılır, video hiçbir yere yüklenmez.

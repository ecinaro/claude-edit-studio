# Kendi dijital editörünü kur

Gerekenler: bilgisayarında Claude Code (Windows ya da Mac) ve editlenecek bir video.

## 1. Claude Code'u aç ve bunu yapıştır

```
Bana video editörü kur. Paket: https://github.com/ecinaro/claude-edit-studio

1. Paketi indirip geçici bir klasöre aç. İndiremezsen benden zip dosyasını iste.
2. İçindeki SKILL.md dosyalarını ve scriptleri kısaca incele, ne yaptıklarını bana 3 maddede söyle.
3. skills klasöründeki iki klasörü (edit-stili-olusturucu ve mini-editor) benim kullanıcı klasörümdeki
   .claude/skills içine kopyala. Aynı isimde klasör varsa üstüne yazmadan önce bana sor.
4. edit-stili-olusturucu/scripts/kurulum.py dosyasını çalıştır. Python yoksa kurmadan önce benden onay iste.
5. Kurulum bitince edit-stili-olusturucu/SKILL.md dosyasındaki akışı başlat: soruları bana tek tek sor.
Benimle Türkçe ve sade konuş, komutları sen çalıştır.
```

Claude izin istediğinde ne yapacağını oku ve onayla.

## 2. Sonrası

1. Hızlı (10 soru) ya da detaylı (20 soru civarı) turu seç, soruları cevapla, beğendiğin 2-4 örnek videoyu ver (birbirine yakın olsun, atla deve olmasın).
2. Videonu ver, ilk versiyon çıksın.
3. Mini editörde izle, çubuğa tıklayıp not bırak, "Claude'a gönder" de.
4. Claude videoyu düzeltir ve kalıcı olanları senin edit skill'ine yazar.

Bir dahaki sefere: videonu ver ve **"benim stilimle editle"** de.

## Bilmen gerekenler

- İlk kurulum birkaç dakika sürer. İlk videoda konuşmayı yazıya döken model iner (yaklaşık 500 MB).
- Videon bilgisayarında işlenir, bir yere yüklenmez. Claude yazı dökümünü ve birkaç kareyi görür.
- Orijinal videona dokunulmaz, her deneme ayrı dosya olur (v1, v2...).
- Kesim, tekrar ve dolgu kelime temizliği, altyazı, başlık, yazı kartı, yakınlaştırma, ilerleme çubuğu,
  ses temizleme, müzik ve görsel ekleme yapar.
  Karmaşık hareketli grafik yapmaz.

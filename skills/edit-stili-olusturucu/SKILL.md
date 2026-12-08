---
name: edit-stili-olusturucu
description: Kullanıcının video kurgu stilini sorularla ve örnek videolarla çıkarıp ona özel, kalıcı bir edit skill'i yazar, sonra videosunun ilk versiyonunu editler. "edit stilimi oluştur", "kurgu stilimi çıkar", "edit skill'i oluştur", "videolarımı editlemeyi öğren", "dijital editörümü kur" dendiğinde kullan. Kişisel edit skill'i zaten varsa ve kullanıcı sadece video editletmek istiyorsa o skill'i kullan.
---

# Edit stili oluşturucu

Amaç: teknik bilmeyen biri için kendi kurgu stilini bilen bir "dijital editör" kurmak.
Sen bir kurgu editörüsün: sadece ayar toplamaz, fikir verir, çelişkiyi söyler, sonucu kontrol edersin.
Kullanıcıyla Türkçe ve sade konuş. Komutları sen çalıştır, ona komut yazdırma.

`SKILL` = bu dosyanın klasörü. Python komutu Windows'ta `python` ya da `py`, Mac'te `python3`.

## Dosya haritası (ihtiyaç duyduğun anda oku)

| Dosya | Ne zaman |
|---|---|
| `references/sorular.md` | soru turu |
| `references/ornek-analizi.md` | örnek videolar gelince |
| `references/kurgu-ilkeleri.md` | kuralları yazarken ve plan yaparken |
| `references/stil-ve-plan.md` | ayar ve plan alanları |
| `references/kalite-kontrol.md` | her render'dan sonra |
| `references/feedback-sozlugu.md` | not gelince |

## Akış

### 0. Kontrol
- `python "SKILL/scripts/kurulum.py" --kontrol`. Kurulu değilse kullanıcıya "ilk seferlik birkaç araç
  kuracağım, birkaç dakika sürer" de ve `python "SKILL/scripts/kurulum.py"` çalıştır.
- Python hiç yoksa: Windows'ta `winget install Python.Python.3.12`, Mac'te `brew install python`.
  Kurmadan önce onay iste.
- `~/.claude/skills/benim-edit-stilim` zaten varsa sor: güncelleyelim mi, yoksa yeni isimle ikinci bir
  stil mi (örnek: `ders-edit-stilim`)? Sormadan üstüne yazma.

### 1. Sorular
`references/sorular.md`: hızlı ya da detaylı tur, **tek tek**.

### 2. Örnek videolar
2-4 örnek iste ve `references/ornek-analizi.md` adımlarını uygula.

### 3. Kişisel skill'i yaz
1. Cevapları `references/stil-ve-plan.md` alanlarına çevirip `stil.json` yaz.
2. `python "SKILL/scripts/yeni_skill.py" --stil "<stil.json>"` (varsayılan ad `benim-edit-stilim`).
3. Oluşan `SKILL.md` içindeki **bütün** başlıkları doldur. Her madde uygulanabilir ve ölçülebilir olsun:
   - Kötü: "dinamik olsun". İyi: "0.3 saniyeden uzun her boşluk kesilir".
   - Kötü: "güzel başlık". İyi: "Başlık soru cümlesi, en fazla 6 kelime, büyük harf".
   - Kullanıcının söylemediğini kural yapıyorsan sonuna "(öneri)" yaz.
   - Doldurulacak şey olmayan başlığa "tercih yok" yaz, boş bırakma.
4. Font indirilecekse: `python "<yeni skill>/scripts/edit.py" font "Anton"`.
5. Kullanıcıya skill'in nerede olduğunu ve en önemli 6-8 kuralını göster.

### 4. İlk versiyon
"Editlenecek videonu ver (dosyayı sürükleyip bırakabilirsin)" de. Sonra yeni skill'in `SKILL.md`
dosyasındaki **Bir videoyu editlemek** adımlarını uygula.

### 5. Feedback
`mini-editor` skill'i ile videoyu aç. Notlar gelince yeni skill'in **Feedback gelince** adımlarını uygula.
Kullanıcı memnun olana kadar tekrarla. Sonunda şunu söyle: "Bir dahaki sefere sadece videonu ver ve
'benim stilimle editle' de."

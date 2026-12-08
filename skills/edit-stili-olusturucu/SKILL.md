---
name: edit-stili-olusturucu
description: Kullanıcının video kurgu stilini sorularla ve örnek videolarla çıkarıp ona özel, kalıcı bir edit skill'i yazar, sonra videosunun ilk versiyonunu editler. "edit stilimi oluştur", "kurgu stilimi çıkar", "edit skill'i oluştur", "videolarımı editlemeyi öğren", "dijital editörümü kur" dendiğinde kullan. Kişisel edit skill'i zaten varsa ve kullanıcı sadece video editletmek istiyorsa o skill'i kullan.
---

# Edit stili oluşturucu

Amaç: teknik bilmeyen biri için kendi kurgu stilini bilen bir "dijital editör" kurmak.
Kullanıcıyla Türkçe ve sade konuş. Komutları sen çalıştır, ona komut yazdırma.

`SKILL` = bu dosyanın klasörü. Python komutu Windows'ta `python` ya da `py`, Mac'te `python3`.

## Akış

### 0. Kontrol
- `python "SKILL/scripts/kurulum.py" --kontrol`. Kurulu değilse kullanıcıya "ilk seferlik birkaç araç
  kuracağım, birkaç dakika sürer" de ve `python "SKILL/scripts/kurulum.py"` çalıştır.
- Python hiç yoksa: Windows'ta `winget install Python.Python.3.12`, Mac'te `brew install python`.
  Kurmadan önce onay iste.
- `~/.claude/skills/benim-edit-stilim` zaten varsa sor: güncelleyelim mi, yoksa yeni isimle ikinci bir stil mi?
  Sormadan üstüne yazma.

### 1. Sorular
`references/sorular.md` dosyasını oku ve oradaki gibi **tek tek** sor.

### 2. Örnek videolar
2-4 örnek iste (metni `references/sorular.md` içinde). Sonra:

`python "SKILL/scripts/analiz.py" "<çalışma klasörü>/ornek-analiz" "<örnek1>" "<örnek2>" ...`

Her örneğin `genel.jpg` ve `ilk-3-saniye.jpg` karelerini **aç ve bak**. Şunları karşılaştır:
plan süresi (tempo), ilk 3 saniyede ne oluyor, altyazı görünümü ve yeri, yazı kartları, yakınlaştırma,
renk. Sadece **en az iki örnekte ortak** olanı kural yap. Kareden anlaşılmayanı uydurma.
Kullanıcıya 4-6 maddede "örneklerinde şunları gördüm" de ve onayını al.
Ölçümler tahmindir: el hareketi görsel değişim sayılabilir, aynı kadrajdaki kesim ya da yumuşak geçiş
kaçabilir. Sayılara değil karelerde gördüğüne güven.

### 3. Kişisel skill'i yaz
1. Cevapları `references/stil-ve-plan.md` alanlarına çevirip bir `stil.json` dosyası yaz.
2. İndirilecek font seçildiyse not al.
3. `python "SKILL/scripts/yeni_skill.py" --stil "<stil.json>"` (varsayılan ad `benim-edit-stilim`).
4. Oluşan `SKILL.md` içinde **Kurallarım** başlıklarını net, uygulanabilir maddelerle doldur.
   Kötü: "dinamik olsun". İyi: "0.35 saniyeden uzun her boşluk kesilir".
5. Font indirilecekse: `python "<yeni skill>/scripts/edit.py" font "Anton"`.
6. Kullanıcıya skill'in nerede olduğunu ve kurallarını göster.

### 4. İlk versiyon
"Editlenecek videonu ver (dosyayı sürükleyip bırakabilirsin)" de. Sonra yeni skill'in
`SKILL.md` dosyasındaki **Bir videoyu editlemek** adımlarını uygula.

### 5. Feedback
`mini-editor` skill'i ile videoyu aç. Notlar gelince yeni skill'in **Feedback gelince** adımlarını uygula.
Kullanıcı memnun olana kadar tekrarla. Sonunda şunu söyle: "Bir dahaki sefere sadece videonu ver ve
'benim stilimle editle' de."

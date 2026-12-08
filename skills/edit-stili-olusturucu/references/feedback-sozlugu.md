# Feedback sözlüğü

İnsanlar "sıkıcı" der, "min_bosluk 0.3 olsun" demez. Aşağıdaki tablo çeviri içindir.
Bir seferde en fazla bir-iki kademe değiştir ki kullanıcı farkı değerlendirebilsin.

| Kullanıcı der ki | Önce bak | Tipik değişiklik |
|---|---|---|
| Sıkıcı, akmıyor | en uzun değişimsiz bölüm | `min_bosluk` düşür, vurguya zoom, kart ekle |
| Çok hızlı, nefes almıyor | kesim payları | `min_bosluk` ve `pay_sonra` yükselt, önemli cümle sonrasını `koru` |
| Kelime yutuluyor, kesik | o saniyedeki parça sınırı | `pay_once` / `pay_sonra` artır ya da o aralığı `koru` |
| Başı zayıf | ilk cümle ve başlık | gereksiz girişi `kes`, başlığı yeniden yaz, `acilis` öner |
| Altyazı küçük / büyük | `boyut` | 12-16 puan artır ya da azalt |
| Altyazı yüzümde | `konum`, `alt_bosluk` | `alt_bosluk` 0.04 azalt (0.15 altına inersen uyar), `tek_satir` |
| Altyazı okunmuyor | zemin rengi | `stil: kutu` ya da daha kalın font |
| Yazı yanlış | `dokum.json` | kelimeyi düzelt; aynı özel isim tekrar edecekse kurallara yaz |
| Çok kalabalık | aynı andaki öğeler | kart sayısını yarıya indir, vurgu rengini kaldır |
| Boş duruyor | kart aralığı | 5-6 saniyede bir kart ya da görsel iste |
| Zoom rahatsız ediyor | `zoom.miktar`, sıklık | miktarı 1.06-1.08 yap ya da `yavas` / `yok` |
| Geçişler sert | gerçekten geçiş mi, kesim mi | `pay` artır, `siyah` ya da `flas` dene |
| Sesim az / dipten gürültü var | `kontrol` ses değeri | `ses_temizle`, `ses_seviyesi` -13 |
| Müzik bastırıyor | `muzik.ses_db` | 4-6 dB düşür |
| Renk soluk / karanlık | kareler | `canli` ya da `dogal`; karanlık çekimin motorla sınırlı düzeleceğini söyle |
| "Daha profesyonel olsun" | belirsiz | tek soru sor: "Hangisi: daha sade mi, daha hareketli mi?" |

## Notu sınıflandır

- **Kalıcı:** görünüm ve alışkanlık notları (boyut, renk, tempo, "hep", "bir daha").
- **Tek seferlik:** içeriğe bağlı notlar ("bu cümle", "buradaki kart", "bu videoda").
- **Belirsiz:** tek kısa soru sor. Birden fazla belirsiz varsa hepsini tek mesajda sor.

## Kuralları temiz tut

- Yeni kural eskisiyle çelişiyorsa eskiyi sil ya da değiştir, ikisini bırakma.
- Aynı konuda üçüncü not geldiyse yön yanlış demektir: ayarı kademe kademe değil, iki seçenek
  gösterip (iki kısa render) seçtirerek çöz.
- Koşullu kural koşuluyla yazılır: "Ders videolarında zoom yok", sadece "zoom yok" değil.
- "Öğrenilen kurallar" 20 maddeyi geçerse ilgili başlıkların altına taşıyıp sadeleştir.
- Beğenilen şeyi de yaz. Yoksa sonraki düzeltmede kaybolur.

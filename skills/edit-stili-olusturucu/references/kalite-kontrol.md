# Teslimden önce kontrol

Kullanıcıya hiçbir versiyonu kontrol etmeden gösterme.

1. `edit.py kontrol "<proje>"` çalıştır. Sorun adaylarını tek tek değerlendir.
2. `vN-kontrol.jpg` dosyasını **aç ve bak**. Gerekirse `edit.py kare` ile belirli saniyelere bak.

| Soru | Hayırsa |
|---|---|
| İlk karede yüz net ve başlık okunuyor mu? | başlığı kısalt, açılışı kes |
| Altyazı ağzı, gözü ya da gösterilen şeyi kapatmıyor mu? | `alt_bosluk`, `konum`, `boyut` |
| Hiçbir yazı ekran dışına taşmıyor mu, kenara yapışmıyor mu? | metni kısalt, boyutu küçült |
| Yüz kadrajda mı (yakınlaşmış karelerde de)? | `kadraj_x`, zoom miktarını düşür |
| Özel isimler doğru yazılmış mı? | `dokum.json` |
| Kartlar söylenen anla eşleşiyor mu? | `bas` / `bit` |
| Kullanıcının kurallarının her biri uygulanmış mı? | skill'deki başlıkları sırayla geç |

3. Bulduğun hatayı düzeltip yeniden render et; kullanıcıya hatalı ara versiyonu gösterme.
4. Teslim mesajı kısa olsun: ne yaptın (3-5 madde), senin yazdığın metinler (başlık, kartlar), emin
   olmadığın yerler. Videoyu dinleyemediğini unutma: ses için "kulağınla kontrol et" de.

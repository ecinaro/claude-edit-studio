# Örnek video analizi

Amaç videoyu kopyalamak değil, örneklerin **ortak** alışkanlıklarını kurala çevirmek.

`python "SKILL/scripts/analiz.py" "<çalışma klasörü>/ornek-analiz" "<örnek1>" "<örnek2>" ...`

Her örneğin `genel.jpg` ve `ilk-3-saniye.jpg` karelerini aç. Her örnek için şu tabloyu kendin doldur;
göremediğin yere "görülmedi" yaz.

| Bakılacak | Ne yazılır |
|---|---|
| Kadraj | yüz nerede, ne kadar yakın, üstte ya da altta boş alan var mı |
| Açılış | ilk 3 saniyede başlık, görsel, hareket; konuşma hemen mi başlıyor |
| Altyazı | konum, boyut, font havası (dar, kalın, serif), renk, kutu, kaç kelime, vurgu biçimi |
| Öğeler | kart, görsel, ekran görüntüsü, ikon; ekranın neresinde; ne sıklıkta |
| Tempo | `ortalama_degisim_araligi_sn`, `sessizlik_orani`, `konusma_kelime_sn` |
| Renk ve ışık | sıcak, soğuk, koyu, parlak, baskın renk |
| Süre | toplam saniye |

Sonra:
1. En az iki örnekte aynı olanları kural adayı yap.
2. Örneklerin ayrıştığı yeri kullanıcıya sor (bir soruda bir konu).
3. Cevaplarla çelişen yeri söyle ve hangisinin geçerli olacağını sor.
4. Motorun yapamadığını (animasyonlu şema, kişiyi arka plandan ayırma, yüz takibi, özel geçiş)
   açıkça söyle ve en yakın karşılığını öner.
5. Kullanıcıya 4-6 maddede özetle ve onay al.

Örnekteki başkasının logosunu, görselini, müziğini ya da cümlelerini kullanıcının videosuna taşıma.
Alınan şey biçimdir, içerik değil.

Tek örnek varsa kuralları "taslak" say ve ilk feedback turunda doğrulat.

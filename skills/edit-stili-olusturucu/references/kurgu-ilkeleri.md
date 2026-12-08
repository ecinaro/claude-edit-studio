# Kurgu ilkeleri

Konuşan kafa videosu için editör bilgisi. Sayılar başlangıç noktası, kural değil.
Kullanıcının cevabı, örnekleri ve feedback'i her zaman bunların önüne geçer.

## Öncelik sırası

1. Söylenen şey anlaşılsın (ses ve altyazı).
2. Yüz ve gösterilen şey kapanmasın.
3. İzleyici ilk saniyede neden kalacağını bilsin.
4. Ritim.
5. Süs. Bir öğe söyleneni anlatmıyorsa çıkar.

## Editten önce: dökümü oku

Kesmeye başlamadan şu dördünü yaz (kullanıcıya göstermek zorunda değilsin):
- Videonun tek cümlelik fikri.
- En merak uyandıran cümle (hook adayı) ve saniyesi.
- Bölümler: açılış, sorun, çözüm ya da maddeler, kapanış. Her biri kaçıncı saniyede.
- Görselle anlatılabilecek yerler: sayı, liste, karşılaştırma, araç ya da ürün adı, adım.

## Açılış (ilk 3 saniye)

- İlk karede konuşma başlamış olsun. Nefes alma, kameraya uzanma, "evet, merhaba" kesilir.
- Başlık 3-7 kelime. Konuyu değil, izleyicinin derdini ya da merakını söyler.
  Zayıf: "Video editleme hakkında". Güçlü: "Editlemeyi bilmiyor musun?"
- Başlık altyazının aynısı olmasın: altyazı ne dendiğini, başlık neden izleneceğini söyler.
- Başlık kalıpları: soru ("Neden ... ?"), vaat ("... 5 dakikada"), karşı çıkış ("... yanlış biliniyor"),
  sayı ("3 hata"). Videoda karşılığı olmayan vaat yazma.
- `acilis` (cümleyi başa alma) sadece o cümle tek başına anlaşılıyorsa. 4 saniyeyi geçmesin.

## Kesim

- Sırayla: yarım kalan ve tekrar alınan cümleler, uzun boşluklar, dolgu kelimeler, konudan sapmalar.
- Tekrarda genelde **son deneme** kalır. `inceleme.json` adaydır; cümleyi okumadan kesme.
- Dolgu kelime anlam taşıyorsa ("yani" = "demek ki") kalır. Cümle ortasından 0.2 saniyeden kısa parça
  kesmek sesi bozar, bırak.
- Kesim kelimenin ortasına gelmesin: `kes` sınırlarını kelime başlangıç ve bitişine göre ver.
- Gülme, vurgu öncesi bekleme, gösterilen ekran gibi anlamlı sessizlikleri `koru` ile tut.
- Tempo ayarları: hızlı `min_bosluk 0.3, pay 0.05/0.10`, orta `0.45, 0.08/0.15`, sakin `0.8, 0.12/0.25`.

## Hareket ve yakınlaştırma

- Aynı kadrajda 5-6 saniyeden uzun hiçbir şey değişmiyorsa bir şey ekle: yakınlaşma ya da kart.
- Yakınlaşma vurguya denk gelsin (`ogeler` içinde `zoom`), rastgele değil.
- Miktar: 1.08-1.12 doğal, 1.2-1.3 şaka ya da vurgu anı. 1.3 üstü görüntüyü bulanıklaştırır.
- Sakin ve duygusal anlatımda `yavas`, hızlı bilgi videosunda `punch`.
- El hareketi ya da ekran gösterimi varsa o bölümde yakınlaşma yapma.

## Altyazı

- Aynı anda 2-4 kelime (dikey), 5-7 kelime (yatay).
- Cümle sonu yeni satıra geçsin; isim ile eki ya da "bir" ile ismi ayrılmasın diye
  `kelime_sayisi` ile oyna.
- Özel isim, marka ve teknik terimleri `dokum.json` içinde mutlaka kontrol et. Döküm en sık burada yanılır.
- Vurgu rengi tek olsun. Okunmayan renk: koyu zeminde lacivert, açık zeminde sarı.
- Dikeyde alt kısımda uygulamanın yazıları ve sağda düğmeler durur (pratik kural: alttan en az %15 boşluk).
- Altyazı ağzı ve gözü kapatıyorsa konumu değiştir, kelime sayısını azalt ya da `tek_satir` aç.

## Yazı kartları ve görseller

- Kart altyazıyı tekrar etmez, özetler: 2-5 kelime.
- Kart, o şey **söylendiği anda** çıkar; okunacak kadar kalır (en az 1.5 sn).
- Aynı anda tek öğe: başlık varken kart yok, kart varken görsel yok.
- Listede her maddeye aynı biçimde kart ("1. ...", "2. ...").
- Sayı söylendiyse sayıyı yaz. Videoda geçmeyen sayı ya da iddia yazma.
- Kullanıcının görseli yoksa stok görsel ya da logo uydurma. Kart kullan ya da iste:
  "Şu anda ekran görüntün varsa çok iyi olur."
- `tam` görsel (yüzün yerine) en fazla 3-4 saniye, sonra yüze dön.

## Ses ve renk

- Konuşma her şeyin üstünde. Müzik varsa `ses_db` -22 civarı, `kisilsin` açık.
- Araba, klima, fan gürültüsü varsa `ses_temizle: true`, sonra dinletip sor: ses boğuk geldiyse kapat.
- Geçiş sesi her kesimde olmaz; bölüm değişiminde tek tek `ses` öğesi kullan.
- Müzik dosyasının kullanım hakkı kullanıcıya ait olmalı. Telifli şarkıyı platform susturabilir.
- Renk filtresi hafif kalsın. Karanlık çekimde `sinematik` yüzü daha da karartır.

## Kapanış

- Son kelimeden sonra video 0.5-1 saniyede bitsin.
- Çağrı (takip et, yorum yaz) kullanıcının cevabında varsa son 3 saniyeye kart olarak koy.

## Video türüne göre başlangıç ayarı

| Tür | Tempo | Hareket | Altyazı | Öğe |
|---|---|---|---|---|
| Kısa bilgi / ipucu (dikey) | hızlı | punch 1.12 | 3 kelime, kelime vurgusu | madde kartları |
| Hikaye / deneyim | orta | yavas | 3-4 kelime, sade | az, duygu anında |
| Ders / anlatım (yatay) | sakin | yok ya da yavas | 6 kelime, vurgu yok | ekran görüntüsü, adım kartı |
| Ürün / tanıtım | hızlı | karisik | 3 kelime | ürün görseli, fiyat kartı |
| Tepki / yorum | hızlı | punch 1.2 vurgu anlarında | 2-3 kelime, büyük | soru kartı |

# stil.json ve plan.json

## stil.json (her videoda geçerli ayarlar)

Sadece değişen alanları yazmak yeterli, kalanlar varsayılandan gelir.

| Alan | Seçenekler | Varsayılan |
|---|---|---|
| `format` | `9:16`, `16:9`, `1:1`, `4:5` | `9:16` |
| `platform` | serbest not (reels, tiktok, youtube, linkedin) | `reels` |
| `kadraj` | `doldur` (kırpar), `sigdir-bulanik` (tamamı görünür, arkası bulanık) | `doldur` |
| `kesim.sessizlik_kes` | true / false | true |
| `kesim.min_bosluk` | bu kadar saniyeden uzun boşluk kesilir. 0.3 hızlı, 0.45 orta, 0.8 sakin | 0.45 |
| `kesim.pay_once` / `pay_sonra` | konuşmanın önünde ve sonunda bırakılan pay (sn) | 0.08 / 0.15 |
| `kesim.hiz` | 0.5 ile 2 arası | 1.0 |
| `gecis.tip` | `sert`, `flas` (beyaz parlama), `siyah` (karartma) | `sert` |
| `gecis.sure` | saniye | 0.12 |
| `zoom.tip` | `yok`, `punch` (kesimlerde yakın-uzak), `yavas` (yavaş yaklaşma), `karisik` | `punch` |
| `zoom.miktar` | 1.05 hafif, 1.12 orta, 1.25 belirgin | 1.12 |
| `altyazi.acik` | true / false | true |
| `altyazi.font` | `Arial`, `Impact`, `Georgia` ya da `edit.py font "Ad"` ile indirilen | `Arial` |
| `altyazi.boyut` | `kucuk`, `orta`, `buyuk` ya da sayı (1080 genişliğe göre) | `orta` |
| `altyazi.renk` / `vurgu_renk` | `#RRGGBB` | beyaz / sarı |
| `altyazi.vurgu` | `kelime` (söylenen kelime renklenir), `kelime-kutu` (söylenen kelimenin arkasında renkli kutu), `anahtar` (sadece plan'daki kelimeler), `yok` | `kelime` |
| `altyazi.konum` | `alt`, `orta`, `ust` | `alt` |
| `altyazi.kelime_sayisi` | ekranda aynı anda kaç kelime | 4 |
| `altyazi.buyuk_harf` / `kalin` | true / false | false / true |
| `altyazi.stil` | `kontur`, `kutu`, `golge` | `kontur` |
| `altyazi.alt_bosluk` | `konum: alt` için alttan boşluk, ekran yüksekliğine oran (0.12 aşağıda, 0.25 yukarıda). Dikeyde 0.15 altı uygulama yazılarının altında kalabilir | null (dikeyde 0.19) |
| `altyazi.tek_satir` | uzun satır küçülüp tek satıra sığar | false |
| `hook.acik`, `hook.sure`, `hook.renk`, `hook.zemin` | açılış başlığı ve yazı kartları | açık, 2.5 sn |
| `hook.boyut` | başlık boyutu (kartlar buna göre ölçeklenir, altyazıdan bağımsız) | 92 |
| `muzik.dosya` | kullanıcının kendi müzik dosyasının tam yolu ya da null | null |
| `muzik.ses_db` | -28 çok kısık, -22 orta, -16 belirgin | -22 |
| `muzik.kisilsin` | konuşurken müzik kısılsın | true |
| `efekt.gecis_sesi` | `yok`, `whoosh`, `pop` | `yok` |
| `renk` | `dogal`, `sicak`, `soguk`, `sinematik`, `canli`, `siyah-beyaz` | `dogal` |
| `ses_seviyesi` | hedef yükseklik (LUFS) | -14 |
| `ses_temizle` | uğultu ve sabit gürültüyü azaltır | false |
| `altyazi.animasyon` | `yok`, `pop` (küçükten büyür), `belirme` | `yok` |
| `ilerleme_cubugu.acik`, `.renk`, `.konum` (`ust` / `alt`), `.kalinlik` | videonun ne kadarının bittiğini gösteren çizgi | kapalı, kırmızı, üstte, 10 |

## plan.json (sadece bu video; zamanlar KAYNAK videonun saniyesi)

```json
{
  "kadraj_x": 0.5,
  "hook": { "metin": "Videonu kim editleyecek?" },
  "acilis": [41.2, 43.0],
  "kes": [[12.4, 15.1]],
  "koru": [[20.0, 21.5]],
  "anahtar": ["skill", "Claude"],
  "ogeler": [
    { "tip": "yazi", "bas": 5.0, "bit": 7.5, "metin": "1. Adım", "konum": "ust" },
    { "tip": "gorsel", "dosya": "C:/.../ekran.png", "bas": 9, "bit": 12, "konum": "ust", "genislik": 0.8 },
    { "tip": "zoom", "bas": 14.0, "bit": 16.0, "miktar": 1.3, "yavas": false },
    { "tip": "ses", "bas": 5.0, "ad": "pop" }
  ],
  "stil_ustu": { "altyazi": { "konum": "orta" } }
}
```

- `acilis`: videonun başına öne alınan en çarpıcı cümle (isteğe bağlı, yoksa null).
- `kes`: çıkarılacak yerler. `koru`: sessiz olsa da kalacak yerler (örnek: ekranda bir şey gösterilen an).
- `gorsel`: resim ya da kısa video (b-roll). `konum`: `tam`, `ust`, `orta`, `alt`, `kose`.
- `stil_ustu`: sadece bu videoda stil.json'u ezen ayarlar.
- Kullanıcıda görsel yoksa uydurma. Yazı kartı kullan ya da kullanıcıdan görsel iste.

## Bu motorun yapamadıkları

Karmaşık hareketli grafik, kişiyi arka plandan ayırma, yüz takibi, kare kare efekt. Bunlar istenirse
kullanıcıya açıkça söyle; ek araç (Remotion, HyperFrames) kurmak ayrı bir iştir ve onay ister.

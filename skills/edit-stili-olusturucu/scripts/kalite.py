"""Editorial helpers: find cut candidates in the speech, and check a rendered version."""
import re

from ortak import run

FILLERS = {"şey", "yani", "hani", "işte", "eee", "ee", "eeee", "ııı", "ıı", "aaa", "mmm", "hmm", "falan"}


def plain(word):
    return re.sub(r"[^\wçğıöşü]", "", word.replace("İ", "i").replace("I", "ı").lower())


def inspect_speech(words, pause=0.6):
    """Candidates only. The editor decides: 'yani' can carry meaning, a repeat can be on purpose."""
    result = {"duraklamalar": [], "dolgu_kelimeler": [], "tekrarlar": []}
    keys = [plain(w["k"]) for w in words]
    for i, word in enumerate(words):
        if i and word["b"] - words[i - 1]["s"] >= pause:
            result["duraklamalar"].append([words[i - 1]["s"], word["b"]])
        if keys[i] in FILLERS:
            result["dolgu_kelimeler"].append({"k": word["k"], "bas": word["b"], "bit": word["s"]})
    # A phrase said again within 12 s usually means a retake: the first attempt is the cut candidate.
    i = 0
    while i < len(words) - 1:
        for j in range(i + 2, len(words) - 1):
            if words[j]["b"] - words[i]["b"] > 12:
                break
            length = 0
            while j + length < len(words) and i + length < j and keys[i + length] == keys[j + length]:
                length += 1
            if length >= 2:
                result["tekrarlar"].append({
                    "ifade": " ".join(w["k"] for w in words[i:i + length]),
                    "ilk_deneme": [words[i]["b"], words[j]["b"]],
                })
                i = j - 1
                break
        i += 1
    return result


def check(chart, video):
    """Return (problems, facts, key moments) for one rendered version."""
    problems, facts = [], []
    total, items, hook = chart["sure"], chart["ogeler"], chart.get("hook")
    for caption in chart["altyazilar"]:
        shown = caption["bit"] - caption["bas"]
        if shown < 0.35:
            problems.append(f"{caption['bas']:.1f} sn: altyazı çok kısa kalıyor ({shown:.2f} sn): {caption['metin']}")
        elif len(caption["metin"]) / shown > 22:
            problems.append(f"{caption['bas']:.1f} sn: altyazı okunamayacak kadar hızlı: {caption['metin']}")
    cards = sorted((i for i in items if i["tip"] == "yazi"), key=lambda i: i["bas"])
    for number, card in enumerate(cards):
        text, shown = card["metin"], card["bit"] - card["bas"]
        if len(text) > 32:
            problems.append(f"{card['bas']:.1f} sn: kart metni uzun ({len(text)} harf), 2-5 kelimeye indir: {text}")
        if shown < max(1.0, len(text) / 17 + 0.4):
            problems.append(f"{card['bas']:.1f} sn: kart okunmadan gidiyor ({shown:.1f} sn): {text}")
        if hook and card["bas"] < hook["sure"] - 0.1:
            problems.append(f"{card['bas']:.1f} sn: kart açılış başlığıyla çakışıyor: {text}")
        if number and card["bas"] < cards[number - 1]["bit"] - 0.05:
            problems.append(f"{card['bas']:.1f} sn: iki kart aynı anda ekranda: {text}")
    changes = sorted({0.0, total, *(s["cikis_bas"] for s in chart["segmentler"]),
                      *(i["bas"] for i in items if i["tip"] != "ses")})
    longest, start = max((b - a, a) for a, b in zip(changes, changes[1:]))
    facts.append(f"En uzun değişimsiz bölüm: {longest:.1f} sn ({start:.1f}. saniyeden başlıyor)")
    captions = chart["altyazilar"]
    if captions:
        if captions[0]["bas"] > 0.7:
            problems.append(f"İlk {captions[0]['bas']:.1f} sn konuşma yok, açılış ağır kalır")
        if total - captions[-1]["bit"] > 1.5:
            problems.append(f"Sonda {total - captions[-1]['bit']:.1f} sn boşluk var")
    if not hook and not (captions and captions[0]["bas"] < 0.5):
        problems.append("İlk anda ekranda ne başlık ne altyazı var")
    log = run(["-i", video, "-vn", "-af", "ebur128", "-f", "null", "-"])
    loudness = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)
    if loudness:
        facts.append(f"Ses yüksekliği: {loudness[-1]} LUFS (hedef {chart['stil']['ses_seviyesi']})")
    facts.append(f"Süre {total:.1f} sn, {len(chart['segmentler'])} parça, {len(cards)} kart")
    moments = [min(0.4, total / 2)] + [(i["bas"] + i["bit"]) / 2 for i in items if i["tip"] in ("yazi", "gorsel")][:4]
    moments += [total * share for share in (0.3, 0.6, 0.95)]
    return problems, facts, sorted(set(round(m, 2) for m in moments))[:8]


def contact_sheet(video, moments, out):
    picks = "+".join(f"lt(prev_t,{t})*gte(t,{t})" for t in moments)
    run(["-y", "-i", video, "-vf", f"select='{picks}',scale=360:-2,tile=4x2", "-frames:v", "1",
         "-update", "1", out])

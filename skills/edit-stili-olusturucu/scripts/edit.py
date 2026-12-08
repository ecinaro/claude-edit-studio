"""Rule-based video editor on top of ffmpeg.

  edit.py hazirla VIDEO [--proje DIR] [--model small] [--dil tr]   transcript, cut candidates, frames
  edit.py render PROJE --stil stil.json                            writes vN.mp4 + vN.harita.json
  edit.py kontrol PROJE [--surum N]                                checks to run before showing a version
  edit.py notlar PROJE [--surum N]                                 feedback mapped to source time
  edit.py kare PROJE SANIYE... [--surum N]                         frames from a version, for checking
  edit.py font "Anton"                                             download a free Google Font

All times in plan.json are SOURCE video seconds, so they stay valid across versions.
The source video is only read, never changed.
"""
import argparse
import copy
import json
import re
import shutil
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import kalite
import ortak
from ortak import probe, read_json, run, write_json

SKILL_DIR = Path(__file__).resolve().parent.parent
FONT_DIR = SKILL_DIR / "fonts"
FPS = 30
SIZES = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
COLORS = {
    "dogal": "",
    "sicak": "colorbalance=rs=0.06:bs=-0.06:rm=0.05:bm=-0.05,eq=saturation=1.06",
    "soguk": "colorbalance=rs=-0.05:bs=0.07:rm=-0.03:bm=0.05",
    "sinematik": "eq=contrast=1.08:saturation=0.9:brightness=-0.01,colorbalance=bs=0.05:rh=0.05:bh=-0.04",
    "canli": "eq=contrast=1.05:saturation=1.25",
    "siyah-beyaz": "hue=s=0,eq=contrast=1.1",
}
DEFAULT_STYLE = {
    "format": "9:16", "platform": "reels", "kadraj": "doldur",
    "kesim": {"sessizlik_kes": True, "min_bosluk": 0.45, "pay_once": 0.08, "pay_sonra": 0.15, "hiz": 1.0},
    "gecis": {"tip": "sert", "sure": 0.12},
    "zoom": {"tip": "punch", "miktar": 1.12},
    "altyazi": {"acik": True, "font": "Arial", "boyut": "orta", "renk": "#FFFFFF", "vurgu_renk": "#FFE14D",
                "vurgu": "kelime", "konum": "alt", "kelime_sayisi": 4, "buyuk_harf": False,
                "kalin": True, "stil": "kontur", "alt_bosluk": None, "tek_satir": False, "animasyon": "yok"},
    "hook": {"acik": True, "sure": 2.5, "boyut": 92, "renk": "#FFFFFF", "zemin": "#000000"},
    "muzik": {"dosya": None, "ses_db": -22, "kisilsin": True},
    "efekt": {"gecis_sesi": "yok"},
    "renk": "dogal",
    "ses_seviyesi": -14,
    "ses_temizle": False,
    "ilerleme_cubugu": {"acik": False, "renk": "#E5322D", "konum": "ust", "kalinlik": 10},
}


def merge(base, extra):
    out = copy.deepcopy(base)
    for key, value in (extra or {}).items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = merge(out[key], value)
        else:
            out[key] = value
    return out


# ---------------------------------------------------------------- project

def cmd_hazirla(args):
    video = Path(args.video).expanduser().resolve()
    if not video.exists():
        sys.exit(f"Video bulunamadı: {video}")
    project = Path(args.proje).resolve() if args.proje else video.parent / f"{video.stem}-edit"
    project.mkdir(parents=True, exist_ok=True)
    info = probe(video)
    words, language = [], args.dil
    if info["ses"]:
        print("Konuşma yazıya dökülüyor...", flush=True)
        words, language = ortak.transcribe(video, args.model, args.dil)
    write_json(project / "proje.json", {"video": str(video), **info})
    write_json(project / "dokum.json", {"dil": language, "kelimeler": words})
    if not (project / "plan.json").exists():
        write_json(project / "plan.json", {"kadraj_x": 0.5, "hook": {"metin": ""}, "acilis": None,
                                           "kes": [], "koru": [], "anahtar": [], "ogeler": [],
                                           "stil_ustu": {}})
    step = max(info["sure"] / 8, 0.1)
    run(["-y", "-i", video, "-vf", f"fps=1/{step:.3f},scale=320:-2,tile=4x2", "-frames:v", "1",
         "-update", "1", project / "onizleme.jpg"])
    print(f"Proje: {project}")
    print(f"Süre {info['sure']:.1f} sn, {info['genislik']}x{info['yukseklik']}, {len(words)} kelime")
    print(f"Önizleme kareleri: {project / 'onizleme.jpg'}")
    for line in sentences(words):
        print(f"  [{line[0]['b']:7.2f} - {line[-1]['s']:7.2f}] {' '.join(w['k'] for w in line)}")
    found = kalite.inspect_speech(words)
    write_json(project / "inceleme.json", found)
    for a, b in found["duraklamalar"]:
        print(f"  duraklama {a:.2f}-{b:.2f}")
    for item in found["dolgu_kelimeler"]:
        print(f"  dolgu adayı {item['bas']:.2f}-{item['bit']:.2f}: {item['k']}")
    for item in found["tekrarlar"]:
        a, b = item["ilk_deneme"]
        print(f"  tekrar adayı {a:.2f}-{b:.2f}: {item['ifade']}")


def sentences(words, limit=14, gap=0.7):
    group = []
    for word in words:
        if group and (word["b"] - group[-1]["s"] > gap or len(group) >= limit
                      or group[-1]["k"].endswith((".", "?", "!"))):
            yield group
            group = []
        group.append(word)
    if group:
        yield group


# ---------------------------------------------------------------- timeline

def subtract(intervals, holes):
    out = []
    for a, b in intervals:
        parts = [(a, b)]
        for x, y in holes:
            parts = [piece for p, q in parts for piece in ((p, min(q, x)), (max(p, y), q))
                     if piece[1] - piece[0] > 1e-3]
        out.extend(parts)
    return out


def union(intervals, join=0.0):
    out = []
    for a, b in sorted(intervals):
        if out and a - out[-1][1] <= join:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def keep_intervals(video, info, words, plan, style):
    cut, total = style["kesim"], info["sure"]
    if not cut["sessizlik_kes"] or not info["ses"]:
        keep = [(0.0, total)]
    else:
        quiet = ortak.silences(video, cut["min_bosluk"], total)
        if words:
            speech = []
            for w in words:
                # Whisper can stretch a word over a pause; trim it unless nothing would remain.
                parts = [p for p in subtract([(w["b"], w["s"])], quiet) if p[1] - p[0] > 0.08]
                speech.extend(parts or [(w["b"], w["s"])])
        else:
            speech = subtract([(0.0, total)], quiet)
        padded = [(max(0.0, a - cut["pay_once"]), min(total, b + cut["pay_sonra"])) for a, b in speech]
        keep = union(padded, max(0.0, cut["min_bosluk"] - cut["pay_once"] - cut["pay_sonra"]))
    keep = union([*map(tuple, keep), *map(tuple, plan.get("koru") or [])], 0.02)
    keep = subtract(keep, plan.get("kes") or [])
    return [(a, min(b, total)) for a, b in keep if min(b, total) - a >= 0.2]


def split_points(a, b, words, plan, style):
    """Split long shots at sentence ends (for punch zoom) and at manual zoom edges."""
    points = []
    for item in plan.get("ogeler") or []:
        if item.get("tip") == "zoom":
            points += [item["bas"], item["bit"]]
    if style["zoom"]["tip"] in ("punch", "karisik"):
        last = a
        for w in words:
            if w["k"].endswith((".", "?", "!", ",")) and a < w["s"] < b and w["s"] - last > 3.5 and b - w["s"] > 1.5:
                points.append(w["s"] + 0.05)
                last = w["s"]
    edges = [a]
    for p in sorted(points):
        if p - edges[-1] > 0.3 and b - p > 0.3:
            edges.append(p)
    edges.append(b)
    return list(zip(edges, edges[1:]))


def build_segments(video, info, words, plan, style):
    speed = float(style["kesim"]["hiz"])
    pieces = []
    if plan.get("acilis"):
        pieces.append((*plan["acilis"], True))
    for a, b in keep_intervals(video, info, words, plan, style):
        pieces += [(x, y, False) for x, y in split_points(a, b, words, plan, style)]
    segments, clock = [], 0.0
    for index, (a, b, teaser) in enumerate(pieces):
        frames = max(1, round((b - a) / speed * FPS))
        zoom = 1.0
        kind = style["zoom"]["tip"]
        if kind == "punch" or (kind == "karisik" and index % 4 != 2):
            zoom = style["zoom"]["miktar"] if index % 2 else 1.0
        slow = kind == "yavas" or (kind == "karisik" and index % 4 == 2)
        for item in plan.get("ogeler") or []:
            if item.get("tip") == "zoom" and item["bas"] - 0.05 <= (a + b) / 2 <= item["bit"]:
                zoom, slow = float(item.get("miktar", 1.25)), bool(item.get("yavas", False))
        segments.append({"kaynak_bas": round(a, 3), "kaynak_bit": round(b, 3), "kare": frames,
                         "cikis_bas": round(clock, 3), "cikis_bit": round(clock + frames / FPS, 3),
                         "zoom": zoom, "yavas": slow, "acilis": teaser})
        clock += frames / FPS
    if not segments:
        sys.exit("Kesimlerden sonra video boş kaldı. plan.json içindeki 'kes' listesini kontrol et.")
    return segments


def to_output(t, segments, speed):
    """Source second -> output second (a cut moment snaps to the next kept shot)."""
    body = sorted((s for s in segments if not s["acilis"]), key=lambda s: s["kaynak_bas"])
    for s in body:
        if t < s["kaynak_bas"]:
            return s["cikis_bas"]
        if t <= s["kaynak_bit"]:
            return min(s["cikis_bit"], s["cikis_bas"] + (t - s["kaynak_bas"]) / speed)
    return segments[-1]["cikis_bit"]


# ---------------------------------------------------------------- render

def render_segment(video, info, seg, index, count, style, plan, size, out):
    width, height = size
    speed = float(style["kesim"]["hiz"])
    length = seg["kare"] / FPS
    x = float(plan.get("kadraj_x", 0.5))
    chain = [f"setpts=(PTS-STARTPTS)/{speed}"]
    if info["hdr"]:
        if ortak.has_filter(ortak.ffmpeg(), "zscale"):
            chain.append("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
                         "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
        elif index == 0:
            print("Uyarı: HDR video, renkler soluk çıkabilir.")
    chain.append(f"fps={FPS}")
    if style["kadraj"] == "sigdir-bulanik":
        chain.append(f"split[a][b];[a]scale={width}:{height}:force_original_aspect_ratio=increase,"
                     f"crop={width}:{height},boxblur=30:2[bg];[b]scale={width}:{height}:"
                     "force_original_aspect_ratio=decrease:force_divisible_by=2[fg];"
                     "[bg][fg]overlay=(W-w)/2:(H-h)/2")
    else:
        chain.append(f"scale={width}:{height}:force_original_aspect_ratio=increase,"
                     f"crop={width}:{height}:(iw-{width})*{x}:(ih-{height})/2")
    zoom = seg["zoom"]
    if seg["yavas"]:
        target = zoom if zoom > 1 else style["zoom"]["miktar"]
        chain.append(f"scale={width * 2}:{height * 2},zoompan=z='1+{target - 1:.4f}*on/{seg['kare']}'"
                     f":x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*0.4':d=1:s={width}x{height}:fps={FPS}")
    elif zoom > 1:
        chain.append(f"scale={round(width * zoom / 2) * 2}:{round(height * zoom / 2) * 2},"
                     f"crop={width}:{height}:(iw-{width})/2:(ih-{height})*0.4")
    chain.append("setsar=1,tpad=stop_mode=clone:stop_duration=1")
    transition = style["gecis"]
    color = {"flas": "white", "siyah": "black"}.get(transition["tip"])
    if color:
        d = min(float(transition["sure"]), length / 3)
        if index:
            chain.append(f"fade=t=in:st=0:d={d:.3f}:color={color}")
        if color == "black" and index < count - 1:
            chain.append(f"fade=t=out:st={length - d:.3f}:d={d:.3f}:color=black")

    args = ["-y", "-ss", f"{seg['kaynak_bas']:.3f}", "-t", f"{seg['kaynak_bit'] - seg['kaynak_bas']:.3f}",
            "-i", video]
    if info["ses"]:
        audio = ["aresample=48000"]
        if speed != 1:
            audio.append(f"atempo={speed}")
        audio += ["afade=t=in:d=0.015", f"afade=t=out:st={max(0, length - 0.025):.3f}:d=0.025", "apad"]
        args += ["-map", "0:v:0", "-map", "0:a:0", "-af", ",".join(audio)]
    else:
        args += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v:0", "-map", "1:a"]
    args += ["-vf", ",".join(chain), "-frames:v", seg["kare"], "-t", f"{length:.4f}",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
             "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", out]
    run(args)


def ass_color(value, alpha=0):
    value = value.lstrip("#")
    return f"&H{alpha:02X}{value[4:6]}{value[2:4]}{value[0:2]}".upper()


def ass_time(t):
    cs = max(0, round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def upper_tr(text):
    return text.replace("i", "İ").replace("ı", "I").upper()


def ass_safe(text):
    return str(text).replace("{", "(").replace("}", ")").replace("\\", "/").replace("\n", "\\N")


def bare(word):
    return re.sub(r"[^\wçğıöşü]", "", word.replace("İ", "i").replace("I", "ı").lower())


def caption_groups(words, segments, style):
    speed, limit = float(style["kesim"]["hiz"]), int(style["altyazi"]["kelime_sayisi"])
    groups = []
    for seg in segments:
        group = []
        for w in words:
            if not seg["kaynak_bas"] <= (w["b"] + w["s"]) / 2 < seg["kaynak_bit"]:
                continue
            start = seg["cikis_bas"] + max(0.0, w["b"] - seg["kaynak_bas"]) / speed
            end = min(seg["cikis_bit"], seg["cikis_bas"] + (w["s"] - seg["kaynak_bas"]) / speed)
            if group and (len(group) >= limit or start - group[-1][2] > 0.6
                          or group[-1][0].endswith((".", "?", "!"))):
                groups.append(group)
                group = []
            group.append((w["k"], start, max(end, start + 0.05)))
        if group:
            groups.append(group)
    return groups


def write_ass(path, groups, cards, hook, style, size):
    width, height = size
    sub = style["altyazi"]
    unit = min(width, height) / 1080
    named = {"kucuk": 54, "orta": 70, "buyuk": 92}
    font_size = round(named.get(sub["boyut"], sub["boyut"] if isinstance(sub["boyut"], (int, float)) else 70) * unit)
    vertical = height > width * 1.5
    margins = {"alt": (2, height * (0.19 if vertical else 0.07)), "orta": (5, 0),
               "ust": (8, height * (0.13 if vertical else 0.07))}
    align, margin_v = margins.get(sub["konum"], margins["alt"])
    if sub["konum"] == "alt" and sub["alt_bosluk"] is not None:
        margin_v = height * float(sub["alt_bosluk"])
    boxed = sub["stil"] == "kutu"
    border = 3 if boxed else 1
    outline = {"kutu": 10, "kontur": 5, "golge": 0}.get(sub["stil"], 5) * unit
    shadow = 3 * unit if sub["stil"] == "golge" else 0
    outline_color = ass_color("#000000", 0x50 if boxed else 0)
    side = round(width * 0.08)
    bold = -1 if sub["kalin"] else 0
    hook_style = style["hook"]

    def style_line(name, size_px, primary, edge, border_style, edge_width, depth, alignment, margin, weight):
        return (f"Style: {name},{sub['font']},{size_px},{primary},{primary},{edge},&H80000000,{weight},0,0,0,"
                f"100,100,0,0,{border_style},{edge_width:.1f},{depth:.1f},{alignment},{side},{side},"
                f"{round(margin)},1")

    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {width}", f"PlayResY: {height}", "WrapStyle: 0",
        "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold,"
        " Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow,"
        " Alignment, MarginL, MarginR, MarginV, Encoding",
        style_line("Alt", font_size, ass_color(sub["renk"]), outline_color, border, outline, shadow,
                   align, margin_v, bold),
        style_line("Hook", round(hook_style["boyut"] * unit), ass_color(hook_style["renk"]),
                   ass_color(hook_style["zemin"], 0x30), 3, 16 * unit, 0, 8, height * 0.12, -1),
        style_line("Kart", round(hook_style["boyut"] * 0.82 * unit), ass_color(hook_style["renk"]),
                   ass_color(hook_style["zemin"], 0x30), 3, 14 * unit, 0, 5, 0, -1),
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]

    def event(layer, start, end, name, text, margin=0):
        lines.append(f"Dialogue: {layer},{ass_time(start)},{ass_time(end)},{name},,0,0,{margin},,{text}")

    keywords = {bare(k) for k in style.get("_anahtar", [])}
    accent = ass_color(sub["vurgu_renk"]).replace("&H00", "&H") + "&"
    shown = []
    for i, group in enumerate(groups):
        following = groups[i + 1][0][1] if i + 1 < len(groups) else 1e9
        end = min(following, group[-1][2] + 0.25)
        texts = [ass_safe(upper_tr(k) if sub["buyuk_harf"] else k) for k, _, _ in group]
        shown.append({"bas": round(group[0][1], 2), "bit": round(end, 2), "metin": " ".join(texts)})

        def paint(active):
            def one(j, t):
                if sub["vurgu"] == "yok" or not (j == active or bare(t) in keywords):
                    return t
                if sub["vurgu"] == "kelime-kutu":  # a thick coloured border reads as a box behind the word
                    return f"{{\\3c{accent}\\bord{12 * unit:.0f}\\shad0}}{t}{{\\r}}"
                return f"{{\\c{accent}}}{t}{{\\r}}"

            # The extra hard space keeps a word box clear of its neighbours.
            gap = " \\h" if sub["vurgu"] == "kelime-kutu" else " "
            line = gap.join(one(j, t) for j, t in enumerate(texts))
            # Optionally shrink long groups so a second line never climbs onto the face.
            glyph = 0.32 if sub["font"] in ("Anton", "Bebas Neue", "Oswald", "Impact") else 0.5  # condensed fonts
            room = (width - 2 * side) / (font_size * glyph)
            length = len(" ".join(texts))
            if not sub["tek_satir"] or length <= room:
                return line
            fit = f"{{\\fs{round(font_size * room / length)}}}"
            return fit + line.replace("{\\r}", "{\\r}" + fit)

        entrance = {"pop": "{\\fscx82\\fscy82\\t(0,90,\\fscx100\\fscy100)}",
                    "belirme": "{\\fad(110,0)}"}.get(sub["animasyon"], "")
        if sub["vurgu"] in ("kelime", "kelime-kutu"):
            for j, (_, start, _) in enumerate(group):
                stop = group[j + 1][1] if j + 1 < len(group) else end
                event(0, start, stop, "Alt", ("" if j else entrance) + paint(j))
        else:
            event(0, group[0][1], end, "Alt", entrance + paint(-1))
    if hook:
        text = ass_safe(upper_tr(hook[0]) if sub["buyuk_harf"] else hook[0])
        event(2, 0, hook[1], "Hook", "{\\fad(0,150)}" + text)
    for card in cards:
        tag = {"ust": "{\\an8}", "alt": "{\\an2}"}.get(card.get("konum"), "{\\an5}")
        event(1, card["bas"], card["bit"], "Kart", tag + "{\\fad(120,120)}" + ass_safe(card["metin"]),
              round(height * 0.12) if card.get("konum") in ("ust", "alt") else 0)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")
    return shown


def resolve(project, value):
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = project / path
    if not path.exists():
        sys.exit(f"Dosya bulunamadı: {path}")
    return path.resolve()


def sfx_source(name):
    if name == "pop":
        return "sine=f=620:d=0.09:r=48000,afade=t=out:st=0.02:d=0.07,volume=0.5"
    return ("anoisesrc=d=0.35:c=pink:r=48000:a=0.6,highpass=f=400,lowpass=f=5000,"
            "afade=t=in:d=0.22,afade=t=out:st=0.22:d=0.13,volume=0.45")


def cmd_render(args):
    project = Path(args.proje).resolve()
    meta = read_json(project / "proje.json")
    if not meta:
        sys.exit("Bu klasör bir proje değil. Önce 'hazirla' çalıştır.")
    video = Path(meta["video"])
    plan = read_json(project / "plan.json", {})
    style_file = Path(args.stil) if args.stil else SKILL_DIR / "stil.json"
    if args.stil and not style_file.exists():
        sys.exit(f"Stil dosyası bulunamadı: {style_file}")
    style = merge(merge(DEFAULT_STYLE, read_json(style_file, {})), plan.get("stil_ustu"))
    words = read_json(project / "dokum.json", {}).get("kelimeler", [])
    size = SIZES.get(style["format"])
    if not size:
        sys.exit(f"Bilinmeyen format: {style['format']} (seçenekler: {', '.join(SIZES)})")
    speed = float(style["kesim"]["hiz"])
    if not 0.5 <= speed <= 2:
        sys.exit("Hız 0.5 ile 2 arasında olmalı.")

    segments = build_segments(video, meta, words, plan, style)
    total = segments[-1]["cikis_bit"]
    versions = [int(m.group(1)) for p in project.glob("v*.mp4") if (m := re.fullmatch(r"v(\d+)\.mp4", p.name))]
    version = max(versions, default=0) + 1
    work = project / "gecici"
    shutil.rmtree(work, ignore_errors=True)
    (work / "fonts").mkdir(parents=True)
    for font in FONT_DIR.glob("*.[ot]tf"):
        shutil.copy(font, work / "fonts" / font.name)

    for i, seg in enumerate(segments):
        print(f"\rParça {i + 1}/{len(segments)}", end="", flush=True)
        render_segment(video, meta, seg, i, len(segments), style, plan, size, work / f"p{i:04d}.mov")
    print("\rBirleştiriliyor...      ", flush=True)
    (work / "liste.txt").write_text("".join(f"file 'p{i:04d}.mov'\n" for i in range(len(segments))),
                                    encoding="utf-8")

    items = []
    for item in plan.get("ogeler") or []:
        if item.get("tip") in ("yazi", "gorsel", "ses"):
            start = to_output(item["bas"], segments, speed)
            end = to_output(item.get("bit", item["bas"] + 2), segments, speed)
            if item["tip"] == "ses" or end - start > 0.1:
                items.append({**item, "kaynak_bas": item["bas"], "bas": round(start, 3), "bit": round(end, 3)})

    hook = None
    text = (plan.get("hook") or {}).get("metin")
    if style["hook"]["acik"] and text:
        hook = (text, min(float(style["hook"]["sure"]), total))
    style["_anahtar"] = plan.get("anahtar") or []
    groups = caption_groups(words, segments, style) if style["altyazi"]["acik"] else []
    captions = write_ass(work / "yazi.ass", groups, [i for i in items if i["tip"] == "yazi"], hook, style, size)

    width, height = size
    inputs, graph, index = ["-f", "concat", "-safe", "0", "-i", "liste.txt"], [], 1
    video_label = "0:v"
    color = COLORS.get(style["renk"])
    if color is None:
        sys.exit(f"Bilinmeyen renk: {style['renk']} (seçenekler: {', '.join(COLORS)})")
    if color:
        graph.append(f"[0:v]{color}[renk]")
        video_label = "renk"
    for item in (i for i in items if i["tip"] == "gorsel"):
        path = resolve(project, item["dosya"])
        length = item["bit"] - item["bas"]
        still = path.suffix.lower() in IMAGE_EXT
        inputs += (["-loop", "1", "-framerate", str(FPS)] if still else []) + ["-t", f"{length:.3f}", "-i", str(path)]
        place = item.get("konum", "ust")
        if place == "tam":
            scale = f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}"
            position = "x=0:y=0"
        else:
            share = float(item.get("genislik", 0.35 if place == "kose" else 0.8))
            scale = (f"scale={round(width * share)}:{round(height * 0.5)}:"
                     "force_original_aspect_ratio=decrease:force_divisible_by=2")
            position = {"ust": "x=(W-w)/2:y=H*0.1", "orta": "x=(W-w)/2:y=(H-h)/2",
                        "kose": "x=W-w-W*0.05:y=H*0.08", "alt": "x=(W-w)/2:y=H-h-H*0.1"}.get(place, "x=(W-w)/2:y=H*0.1")
        fade = "format=rgba,fade=t=in:d=0.12:alpha=1,"
        graph.append(f"[{index}:v]{scale},{fade}setpts=PTS-STARTPTS+{item['bas']:.3f}/TB[g{index}]")
        graph.append(f"[{video_label}][g{index}]overlay={position}:eof_action=pass:"
                     f"enable='between(t,{item['bas']:.3f},{item['bit']:.3f})'[o{index}]")
        video_label = f"o{index}"
        index += 1
    bar = style["ilerleme_cubugu"]
    if bar["acik"]:
        thick = max(2, round(float(bar["kalinlik"]) * min(width, height) / 1080 / 2) * 2)
        top = 0 if bar["konum"] == "ust" else height - thick
        graph.append(f"color=c=0x{bar['renk'].lstrip('#')}:s={width}x{thick}:r={FPS}:d={total:.3f}[serit]")
        graph.append(f"[{video_label}][serit]overlay=x='-w+w*t/{total:.3f}':y={top}:eof_action=pass[cubuk]")
        video_label = "cubuk"
    graph.append(f"[{video_label}]ass=yazi.ass:fontsdir=fonts,format=yuv420p[vson]")

    mix, voice = [], "[0:a]"
    if style["ses_temizle"]:  # rumble and steady noise (car, fan, air conditioner)
        graph.append("[0:a]highpass=f=80,afftdn=nr=12:nf=-30[temiz]")
        voice = "[temiz]"
    music = style["muzik"].get("dosya")
    if music:
        inputs += ["-stream_loop", "-1", "-i", str(resolve(project, music))]
        graph.append(f"[{index}:a]aresample=48000,atrim=0:{total:.3f},volume={float(style['muzik']['ses_db'])}dB,"
                     f"afade=t=out:st={max(0, total - 1.5):.3f}:d=1.5[muz]")
        index += 1
        if style["muzik"]["kisilsin"]:
            graph.append(f"{voice}asplit[ses][anahtar]")
            graph.append("[muz][anahtar]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[muzk]")
            mix = ["[ses]", "[muzk]"]
        else:
            mix = [voice, "[muz]"]
    else:
        mix = [voice]

    sounds = []
    effect = style["efekt"]["gecis_sesi"]
    if effect != "yok":
        last = -9.0
        for seg in segments[1:]:
            if seg["cikis_bas"] - last >= 2.5:
                last = seg["cikis_bas"]
                sounds.append((max(0, last - (0.2 if effect == "whoosh" else 0)), effect, None))
    sounds += [(i["bas"], i.get("ad", "pop"), i.get("dosya")) for i in items if i["tip"] == "ses"]
    for start, name, file in sounds:
        if file:
            inputs += ["-i", str(resolve(project, file))]
        else:
            inputs += ["-f", "lavfi", "-i", sfx_source(name)]
        delay = round(start * 1000)
        graph.append(f"[{index}:a]aresample=48000,adelay={delay}:all=1[e{index}]")
        mix.append(f"[e{index}]")
        index += 1

    loud = f"loudnorm=I={float(style['ses_seviyesi'])}:TP=-1.5:LRA=11,aresample=48000"
    if len(mix) > 1:
        graph.append(f"{''.join(mix)}amix=inputs={len(mix)}:duration=first:normalize=0,{loud}[ason]")
    else:
        graph.append(f"{mix[0]}{loud}[ason]")
    (work / "graf.txt").write_text(";\n".join(graph), encoding="utf-8")

    out = project / f"v{version}.mp4"
    run(["-y", *inputs, "-filter_complex", ";".join(graph), "-map", "[vson]", "-map", "[ason]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-c:a", "aac", "-b:a", "192k",
         "-t", f"{total:.3f}", "-movflags", "+faststart", out], cwd=work)

    write_json(project / f"v{version}.harita.json", {
        "surum": version, "video": out.name, "sure": total, "hiz": speed, "segmentler": segments,
        "altyazilar": captions, "ogeler": items,
        "hook": {"metin": hook[0], "sure": hook[1]} if hook else None, "stil": {k: v for k, v in style.items() if k != "_anahtar"},
    })
    shutil.rmtree(work, ignore_errors=True)
    print(f"Hazır: {out}")
    print(f"{meta['sure']:.1f} sn -> {total:.1f} sn, {len(segments)} parça, {len(captions)} altyazı satırı")


# ---------------------------------------------------------------- feedback

def latest(project, pattern):
    found = {int(m.group(1)): p for p in project.iterdir() if (m := re.fullmatch(pattern, p.name))}
    return max(found) if found else None


def cmd_kontrol(args):
    project = Path(args.proje).resolve()
    version = args.surum or latest(project, r"v(\d+)\.mp4")
    chart = read_json(project / f"v{version}.harita.json") if version else None
    if not chart:
        sys.exit("Henüz render yok.")
    video = project / f"v{version}.mp4"
    problems, facts, moments = kalite.check(chart, video)
    sheet = project / f"v{version}-kontrol.jpg"
    kalite.contact_sheet(video, moments, sheet)
    print(f"v{version} kontrolü")
    for fact in facts:
        print(f"  {fact}")
    print(f"Sorun adayları: {len(problems)}")
    for problem in problems:
        print(f"  - {problem}")
    print(f"Gözle bakılacak kareler: {sheet}")


def cmd_notlar(args):
    project = Path(args.proje).resolve()
    version = args.surum or latest(project, r"v(\d+)\.feedback\.json")
    if not version:
        sys.exit("Henüz not yok. Önce mini editörde not bırakılmalı.")
    feedback = read_json(project / f"v{version}.feedback.json")
    chart = read_json(project / f"v{version}.harita.json")
    if not feedback or not chart:
        sys.exit(f"v{version} için not ya da harita dosyası yok.")
    words = read_json(project / "dokum.json", {}).get("kelimeler", [])
    print(f"v{version} notları (durum: {feedback.get('durum')})")
    if feedback.get("genel_not"):
        print(f"GENEL: {feedback['genel_not']}")
    for note in sorted(feedback.get("notlar", []), key=lambda n: n["saniye"]):
        t = note["saniye"]
        seg = next((s for s in chart["segmentler"] if t < s["cikis_bit"]), chart["segmentler"][-1])
        source = seg["kaynak_bas"] + (t - seg["cikis_bas"]) * chart["hiz"]
        near = " ".join(w["k"] for w in words if source - 1.5 <= w["b"] <= source + 1.5)
        caption = next((c["metin"] for c in chart["altyazilar"] if c["bas"] <= t <= c["bit"]), "-")
        active = [o.get("metin") or o.get("dosya") or o["tip"] for o in chart["ogeler"] if o["bas"] <= t <= o["bit"]]
        print(f"\n- {t:.2f} sn [{note['tepki']}] {note.get('not', '')}")
        print(f"  kaynak videoda {source:.2f} sn | parça {seg['kaynak_bas']:.2f}-{seg['kaynak_bit']:.2f}"
              f" zoom {seg['zoom']}")
        print(f"  konuşma: {near or '-'}\n  altyazı: {caption} | öğeler: {', '.join(active) or '-'}")


def cmd_kare(args):
    project = Path(args.proje).resolve()
    version = args.surum or latest(project, r"v(\d+)\.mp4")
    if not version:
        sys.exit("Henüz render yok.")
    for second in args.saniye:
        out = project / f"v{version}-{second:g}sn.jpg"
        run(["-y", "-ss", f"{second:.3f}", "-i", project / f"v{version}.mp4", "-frames:v", "1",
             "-vf", "scale=540:-2", "-update", "1", out])
        print(out)


def cmd_font(args):
    """Fetch a font family from the public google/fonts repository (open licences)."""
    slug = re.sub(r"[^a-z0-9]", "", args.ad.lower())
    for licence in ("ofl", "apache"):
        url = f"https://api.github.com/repos/google/fonts/contents/{licence}/{urllib.parse.quote(slug)}"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "edit-skill"}),
                                        timeout=30) as reply:
                entries = json.load(reply)
        except OSError:
            continue
        wanted = [e for e in entries if e["name"].endswith(".ttf") and "Italic" not in e["name"]]
        wanted = [e for e in wanted if re.search(r"-(Regular|Bold|ExtraBold)\.ttf$", e["name"])] or wanted
        FONT_DIR.mkdir(exist_ok=True)
        for entry in wanted + [e for e in entries if e["name"] in ("OFL.txt", "LICENSE.txt")]:
            target = FONT_DIR / (entry["name"] if entry["name"].endswith(".ttf") else f"{slug}-{entry['name']}")
            urllib.request.urlretrieve(entry["download_url"], target)
            print(f"İndirildi: {target.name}")
        print(f"stil.json içinde \"font\": \"{args.ad}\" yaz.")
        return
    sys.exit(f"'{args.ad}' indirilemedi. Arial veya Impact kullan, ya da .ttf dosyasını {FONT_DIR} içine koy.")


def main():
    ortak.utf8()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="komut", required=True)
    p = sub.add_parser("hazirla")
    p.add_argument("video")
    p.add_argument("--proje")
    p.add_argument("--model", default="small")
    p.add_argument("--dil", default="tr")
    p = sub.add_parser("render")
    p.add_argument("proje")
    p.add_argument("--stil")
    p = sub.add_parser("kontrol")
    p.add_argument("proje")
    p.add_argument("--surum", type=int)
    p = sub.add_parser("notlar")
    p.add_argument("proje")
    p.add_argument("--surum", type=int)
    p = sub.add_parser("kare")
    p.add_argument("proje")
    p.add_argument("saniye", type=float, nargs="+")
    p.add_argument("--surum", type=int)
    p = sub.add_parser("font")
    p.add_argument("ad")
    args = parser.parse_args()
    ortak.enter_venv()
    globals()[f"cmd_{args.komut}"](args)


if __name__ == "__main__":
    main()

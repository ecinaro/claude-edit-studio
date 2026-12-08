"""Measure reference videos the user likes, so common traits can be turned into rules.

Usage: analiz.py OUT_DIR VIDEO_OR_LINK [VIDEO_OR_LINK ...]
Writes per reference: frame sheets (read them with your eyes) and one analiz.json.
Only the first 90 seconds of each reference are analyzed.
"""
import re
import subprocess
import sys
from pathlib import Path

import ortak
from ortak import probe, run, venv_python, write_json

LIMIT = 90


def download(link, folder):
    py = str(venv_python()) if venv_python().exists() else sys.executable
    if subprocess.run([py, "-m", "yt_dlp", "--version"], capture_output=True).returncode:
        subprocess.check_call([py, "-m", "pip", "install", "--quiet", "yt-dlp"])
    proc = subprocess.run([py, "-m", "yt_dlp", "--no-playlist", "-f", "bv*[height<=1280]+ba/b[height<=1280]/b",
                           "--ffmpeg-location", ortak.ffmpeg(), "--merge-output-format", "mp4",
                           "-o", str(folder / "kaynak.%(ext)s"), "--", link],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    files = sorted(folder.glob("kaynak.*"))
    if proc.returncode or not files:
        print(f"  İndirilemedi: {link}\n  {proc.stderr.strip().splitlines()[-1] if proc.stderr.strip() else ''}")
        return None
    return files[0]


def analyze(video, folder):
    info = probe(video)
    length = min(info["sure"], LIMIT)
    log = run(["-t", length, "-i", video, "-an", "-vf", "scale=320:-2,select='gt(scene,0.09)',showinfo",
               "-f", "null", "-"])
    cuts = []
    for t in (float(x) for x in re.findall(r"pts_time:([\d.]+)", log)):
        if not cuts or t - cuts[-1] > 0.4:  # one change per animation, not one per frame
            cuts.append(round(t, 2))
    run(["-y", "-t", length, "-i", video, "-vf", f"fps=12/{length:.3f},scale=360:-2,tile=4x3",
         "-frames:v", "1", "-update", "1", folder / "genel.jpg"])
    run(["-y", "-t", "3", "-i", video, "-vf", "fps=2,scale=360:-2,tile=6x1", "-frames:v", "1",
         "-update", "1", folder / "ilk-3-saniye.jpg"])
    result = {
        "dosya": str(video), "sure": round(info["sure"], 1), "olculen_sure": round(length, 1),
        "boyut": f"{info['genislik']}x{info['yukseklik']}",
        "gorsel_degisim_sayisi": len(cuts), "ortalama_degisim_araligi_sn": round(length / (len(cuts) + 1), 2),
        "ilk_3_saniyede_degisim": sum(t <= 3 for t in cuts),
    }
    if info["ses"]:
        clip = folder / "ses.wav"
        run(["-y", "-t", length, "-i", video, "-vn", "-ac", "1", "-ar", "16000", clip])
        quiet = ortak.silences(clip, 0.35, length)
        result["sessizlik_orani"] = round(sum(b - a for a, b in quiet) / length, 3)
        words, _ = ortak.transcribe(clip, "small", None)
        result["konusma_kelime_sn"] = round(len(words) / length, 2)
        result["ilk_cumle"] = " ".join(w["k"] for w in words[:20])
        clip.unlink()
    result["kareler"] = [str(folder / "genel.jpg"), str(folder / "ilk-3-saniye.jpg")]
    return result


def main():
    ortak.utf8()
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    ortak.enter_venv()
    out = Path(sys.argv[1]).resolve()
    results = []
    for i, source in enumerate(sys.argv[2:], 1):
        folder = out / f"ornek-{i}"
        folder.mkdir(parents=True, exist_ok=True)
        print(f"Örnek {i}: {source}", flush=True)
        video = download(source, folder) if re.match(r"https?://", source) else Path(source).expanduser().resolve()
        if video is None or not video.exists():
            results.append({"kaynak": source, "hata": "açılamadı"})
            continue
        result = {"kaynak": source, **analyze(video, folder)}
        results.append(result)
        for key, value in result.items():
            print(f"  {key}: {value}")
    write_json(out / "analiz.json", results)
    print(f"Sonuç: {out / 'analiz.json'}")


if __name__ == "__main__":
    main()

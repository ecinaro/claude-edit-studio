"""Engine and editor tests on a generated clip (no personal footage needed).

Usage: python tests/run_tests.py   (set EDIT_ARACLARI_DIR to use a project-local venv)
"""
import json
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGINE = ROOT / "skills" / "edit-stili-olusturucu" / "scripts"
SERVER = ROOT / "skills" / "mini-editor" / "scripts" / "sunucu.py"
sys.path.insert(0, str(ENGINE))
import ortak  # noqa: E402

ortak.enter_venv()
ortak.utf8()


def script(*args, ok=True):
    proc = subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    assert (proc.returncode == 0) == ok, proc.stdout + proc.stderr
    return proc.stdout + proc.stderr


def main():
    # Folder name with spaces and Turkish letters, as real users have.
    work = Path(tempfile.mkdtemp(prefix="edit test ığüşöç "))
    clip = work / "ham çekim.mp4"
    # 2 s tone, 2 s silence, 2 s tone; landscape input, 9:16 output.
    ortak.run(["-y", "-f", "lavfi", "-i", "testsrc2=s=1280x720:r=25:d=6", "-f", "lavfi", "-i",
               "sine=f=300:d=6", "-af", "volume=0:enable='between(t,2,4)'", "-c:v", "libx264",
               "-c:a", "aac", "-shortest", clip])
    project = work / "proje"
    project.mkdir()
    words = [{"k": "Merhaba", "b": 0.2, "s": 0.9}, {"k": "dünya.", "b": 1.0, "s": 1.8},
             {"k": "İkinci", "b": 4.2, "s": 4.9}, {"k": "cümle.", "b": 5.0, "s": 5.8}]
    info = ortak.probe(clip)
    ortak.write_json(project / "proje.json", {"video": str(clip), **info})
    ortak.write_json(project / "dokum.json", {"dil": "tr", "kelimeler": words})
    image = work / "görsel.png"
    music = work / "müzik.wav"
    ortak.run(["-y", "-f", "lavfi", "-i", "color=c=red:s=600x400", "-frames:v", "1", image])
    ortak.run(["-y", "-f", "lavfi", "-i", "sine=f=800:d=2", music])
    plan = {"hook": {"metin": "Deneme {başlığı}"}, "acilis": [4.2, 5.8], "anahtar": ["dünya"],
            "ogeler": [{"tip": "yazi", "bas": 0.5, "bit": 1.5, "metin": "Kart", "konum": "ust"},
                       {"tip": "gorsel", "dosya": str(image), "bas": 4.2, "bit": 5.5},
                       {"tip": "zoom", "bas": 4.0, "bit": 6.0, "miktar": 1.3, "yavas": True},
                       {"tip": "ses", "bas": 1.0, "ad": "pop"}]}
    ortak.write_json(project / "plan.json", plan)

    variants = [
        {"format": "9:16", "kadraj": "doldur", "gecis": {"tip": "flas"}, "efekt": {"gecis_sesi": "whoosh"},
         "muzik": {"dosya": str(music)}, "renk": "sinematik", "altyazi": {"stil": "kutu", "buyuk_harf": True}},
        {"format": "16:9", "kadraj": "sigdir-bulanik", "gecis": {"tip": "siyah"}, "zoom": {"tip": "karisik"},
         "kesim": {"hiz": 1.25}, "hook": {"boyut": 120}, "muzik": {"dosya": str(music), "kisilsin": False}, "renk": "siyah-beyaz",
         "altyazi": {"vurgu": "anahtar", "konum": "ust"}},
        {"format": "9:16", "altyazi": {"vurgu": "kelime-kutu", "boyut": 110.0, "tek_satir": True, "alt_bosluk": 0.14,
                                        "animasyon": "pop"},
         "ses_temizle": True, "ilerleme_cubugu": {"acik": True}, "muzik": {"dosya": str(music)}},
    ]
    for number, style in enumerate(variants, 1):
        ortak.write_json(work / "stil.json", style)
        script(ENGINE / "edit.py", "render", project, "--stil", work / "stil.json")
        chart = ortak.read_json(project / f"v{number}.harita.json")
        out = ortak.probe(project / f"v{number}.mp4")
        assert out["ses"] and abs(out["sure"] - chart["sure"]) < 0.15, (out, chart["sure"])
        assert (out["genislik"], out["yukseklik"]) == ((1920, 1080) if number == 2 else (1080, 1920))
        speed = chart["hiz"]
        # The 2 s silence is gone: teaser 1.6 s + two spoken blocks of about 1.9 s each.
        assert 4.8 / speed < chart["sure"] < 6.0 / speed, chart["sure"]
        text = " ".join(c["metin"] for c in chart["altyazilar"]).upper()
        assert "MERHABA" in text and "KINCI" in text.replace("İ", "I"), text
        print(f"ok  render v{number}: {chart['sure']:.2f} s, {len(chart['segmentler'])} segments")

    out = script(ENGINE / "edit.py", "kontrol", project)
    assert "LUFS" in out and "kart" in out, out
    assert (project / "v3-kontrol.jpg").stat().st_size > 5000
    import kalite
    said = "bu videoda size bu videoda size şey anlatacağım".split()
    found = kalite.inspect_speech([{"k": w, "b": i * 0.5, "s": i * 0.5 + 0.4} for i, w in enumerate(said)])
    assert found["tekrarlar"][0]["ilk_deneme"] == [0.0, 1.5], found
    assert [f["k"] for f in found["dolgu_kelimeler"]] == ["şey"], found
    print("ok  quality check and cut candidates")

    # Mini editor: page, range requests, token check, save, send.
    server = subprocess.Popen([sys.executable, str(SERVER), str(project), "--tarayici-yok"],
                              stdout=subprocess.PIPE, text=True, encoding="utf-8")
    try:
        url = server.stdout.readline().split()[-1]
        page = urllib.request.urlopen(url).read().decode("utf-8")
        token = page.split('"X-Token": "')[1].split('"')[0]
        data = json.load(urllib.request.urlopen(url + "veri"))
        assert data["video"] == "v3.mp4" and data["harita"]["segmentler"]
        part = urllib.request.urlopen(urllib.request.Request(url + "video", headers={"Range": "bytes=0-99"}))
        assert part.status == 206 and len(part.read()) == 100

        def post(body, headers):
            request = urllib.request.Request(url + "kaydet", data=json.dumps(body).encode(), headers=headers)
            try:
                return urllib.request.urlopen(request).status
            except urllib.error.HTTPError as error:
                return error.code

        note = {"notlar": [{"saniye": 2.0, "tepki": "begenmedim", "not": "altyazı küçük"}], "genel_not": "iyi"}
        assert post(note, {}) == 403
        assert post(note, {"X-Token": token, "Host": "evil.example"}) == 403
        assert post(note, {"X-Token": token}) == 200
        assert ortak.read_json(project / "v3.feedback.json")["durum"] == "taslak"
        assert server.poll() is None
        assert post({**note, "gonder": True}, {"X-Token": token}) == 200
        server.wait(timeout=15)
        assert ortak.read_json(project / "v3.feedback.json")["durum"] == "gonderildi"
        print("ok  mini editor")
    finally:
        if server.poll() is None:
            server.kill()

    out = script(ENGINE / "edit.py", "notlar", project)
    assert "altyazı küçük" in out and "kaynak videoda" in out, out
    print("ok  notes mapped to source time")

    # Personal skill generation, self-contained and never overwriting.
    ortak.write_json(work / "stil.json", {"format": "1:1"})
    script(ENGINE / "yeni_skill.py", "--stil", work / "stil.json", "--hedef", work / "skills")
    mine = work / "skills" / "benim-edit-stilim"
    assert ortak.read_json(mine / "stil.json")["format"] == "1:1"
    text = (mine / "SKILL.md").read_text(encoding="utf-8")
    assert "name: benim-edit-stilim" in text and "## Asla" in text
    assert len(list((mine / "referans").glob("*.md"))) == 4
    script(ENGINE / "yeni_skill.py", "--stil", work / "stil.json", "--hedef", work / "skills", ok=False)
    script(mine / "scripts" / "edit.py", "render", project)
    assert ortak.probe(project / "v4.mp4")["genislik"] == 1080
    print("ok  personal skill renders with its own copy")

    time.sleep(0.2)
    shutil.rmtree(work, ignore_errors=True)
    print("ALL TESTS PASSED")


if __name__ == "__main__":
    main()

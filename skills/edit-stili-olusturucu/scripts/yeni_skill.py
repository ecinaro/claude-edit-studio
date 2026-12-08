"""Create the user's personal edit skill from their answers.

Usage: yeni_skill.py --stil stil.json [--ad benim-edit-stilim] [--hedef SKILLS_DIR]
The new skill is self-contained: it gets its own copy of the engine and its own stil.json.
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

from ortak import read_json, utf8, write_json
from edit import DEFAULT_STYLE, merge

HERE = Path(__file__).resolve().parent


def main():
    utf8()
    parser = argparse.ArgumentParser()
    parser.add_argument("--stil", required=True)
    parser.add_argument("--ad", default="benim-edit-stilim")
    parser.add_argument("--hedef", default=str(Path.home() / ".claude" / "skills"))
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", args.ad):
        sys.exit("Skill adı küçük harf, rakam ve tire olmalı (Türkçe karakter yok).")
    answers = read_json(args.stil)
    if answers is None:
        sys.exit(f"Stil dosyası bulunamadı: {args.stil}")
    unknown = sorted(set(answers) - set(DEFAULT_STYLE))
    if unknown:
        sys.exit(f"stil.json içinde bilinmeyen anahtar: {', '.join(unknown)}")
    target = Path(args.hedef).expanduser().resolve() / args.ad
    if target.exists():
        sys.exit(f"Bu skill zaten var: {target}\nÜstüne yazılmadı. Güncellemek için dosyaları düzenle "
                 "ya da --ad ile başka bir isim ver.")
    (target / "scripts").mkdir(parents=True)
    for name in ("ortak.py", "edit.py", "kalite.py", "kurulum.py"):
        shutil.copy(HERE / name, target / "scripts" / name)
    write_json(target / "stil.json", merge(DEFAULT_STYLE, answers))
    template = (HERE.parent / "sablon" / "SKILL.md").read_text(encoding="utf-8")
    (target / "SKILL.md").write_text(template.replace("{{AD}}", args.ad), encoding="utf-8")
    (target / "referans").mkdir()
    for name in ("stil-ve-plan.md", "kurgu-ilkeleri.md", "feedback-sozlugu.md", "kalite-kontrol.md"):
        shutil.copy(HERE.parent / "references" / name, target / "referans" / name)
    print(f"Kişisel edit skill'i hazır: {target}")
    print("Şimdi SKILL.md içindeki 'Kurallarım' bölümünü cevaplara göre doldur.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python
"""
Visual thread 'fitur' Open Lecturer 1080x1350: setiap kartu memakai screenshot asli.
Gaya terang (putih-biru) seperti carousel pertama, bukan gaya gelap/serif.
Jalankan: python scripts/buat-visual-fitur.py
Keluaran: media/fitur-thread-*.jpg
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = Path(r"D:\Manuscript\Publikasi-OL\technical-brief\assets")
FONTS = ASSETS / "fonts"
OUT = ROOT / "media"

W, H = 1080, 1350
M = 88
CONTENT_W = W - 2 * M

NAVY = (10, 24, 46)
BLUE = (27, 95, 245)
MUTED = (75, 88, 118)
FAINT = (139, 150, 172)
LINE = (222, 231, 245)

F_HEAD = str(FONTS / "InterDisplay-Bold.otf")
F_BOLD = str(FONTS / "Inter-Bold.otf")
F_BODY = str(FONTS / "Inter-Regular.otf")


def font(path, size):
    return ImageFont.truetype(path, size)


def background():
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    top, bottom = (255, 255, 255), (232, 239, 251)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    glow = Image.new("L", (1100, 1100), 0)
    ImageDraw.Draw(glow).ellipse([220, 220, 879, 879], fill=42)
    glow = glow.filter(ImageFilter.GaussianBlur(150))
    img.paste(Image.new("RGB", (1100, 1100), BLUE), (W - 520, -430), glow)
    return img


def wrap(draw, text, fnt, max_w):
    lines = []
    for paragraph in text.split("\n"):
        if not paragraph.strip():
            lines.append("")
            continue
        words = paragraph.split()
        current = words[0]
        for word in words[1:]:
            trial = f"{current} {word}"
            if draw.textlength(trial, font=fnt) <= max_w:
                current = trial
            else:
                lines.append(current)
                current = word
        lines.append(current)
    return lines


def spaced(draw, xy, text, fnt, fill, tracking=3):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x


def header(img, text):
    logo = Image.open(ASSETS / "logo.png").convert("RGBA")
    lw = 196
    lh = round(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    img.paste(logo, (M, 76), logo)
    d = ImageDraw.Draw(img)
    spaced(d, (M + 2, 158), text.upper(), font(F_BOLD, 21), BLUE, 3.2)


def headline(d, text, y, size, max_lines=3):
    fnt = font(F_HEAD, size)
    line_h = round(size * 1.12)
    while size > 44:
        lines = wrap(d, text, fnt, CONTENT_W)
        if len(lines) <= max_lines and all(d.textlength(l, font=fnt) <= CONTENT_W + 2 for l in lines):
            break
        size -= 4
        fnt = font(F_HEAD, size)
        line_h = round(size * 1.12)
    for i, line in enumerate(lines):
        d.text((M, y + i * line_h), line, font=fnt, fill=NAVY)
    return y + len(lines) * line_h


def body(d, text, y, size=34, color=MUTED, max_lines=3):
    fnt = font(F_BODY, size)
    line_h = round(size * 1.5)
    lines = wrap(d, text, fnt, CONTENT_W)[:max_lines]
    for i, line in enumerate(lines):
        d.text((M, y + i * line_h), line, font=fnt, fill=color)
    return y + len(lines) * line_h


def screenshot(img, name, x, y, w, h, radius=18):
    shot = Image.open(ASSETS / name).convert("RGB").resize((w, h), Image.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius, fill=255)
    sh = Image.new("RGBA", (w + 140, h + 140), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([70, 74, w + 70, h + 74], radius, fill=(10, 24, 46, 34))
    sh = sh.filter(ImageFilter.GaussianBlur(20))
    img.paste(sh, (x - 70, y - 60), sh)
    img.paste(shot, (x, y), mask)
    ImageDraw.Draw(img).rounded_rectangle([x, y, x + w - 1, y + h - 1], radius, outline=(211, 222, 240), width=1)


def footer(img, index, total, cta=False):
    d = ImageDraw.Draw(img)
    d.line([(M, 1222), (W - M, 1222)], fill=LINE, width=1)
    d.text((M, 1244), "openlecturer.site", font=font(F_BOLD, 30 if cta else 26), fill=BLUE if cta else FAINT)
    label = f"{index} / {total}"
    w = d.textlength(label, font=font(F_BOLD, 26))
    d.text((W - M - w, 1246), label, font=font(F_BOLD, 26), fill=FAINT)


def card(spec, index, total):
    img = background()
    d = ImageDraw.Draw(img)
    header(img, spec["kicker"])
    end = headline(d, spec["headline"], 246, spec.get("size", 66), spec.get("max_lines", 3))
    if spec.get("body"):
        body(d, spec["body"], end + 20, 32, MUTED, 3)
    top = max(end + 130, 640)
    width = 840
    screenshot(img, spec["shot"], (W - width) // 2, top, width, round(width * 0.625))
    footer(img, index, total, spec.get("cta", False))
    return img


CARDS = [
    {"kicker": "Empat ruang kerja", "headline": "Satu ruang kerja, empat pintu masuk.", "body": "Research, Teaching, Writing, Analysis. Semuanya berbagi proyek, referensi, dan studio yang sama.", "shot": "home.png", "size": 66},
    {"kicker": "Tiga studio", "headline": "Tempat hasil diperiksa, bukan hanya dihasilkan.", "body": "LaTeX, Presentation, Scientific Data, dan referensi Zotero membaca berkas dari proyek yang sama.", "shot": "latex.png", "size": 62},
    {"kicker": "20 asisten", "headline": "Peran akademik, bukan satu chatbot serba bisa.", "body": "Rencana riset, tinjauan pustaka, statistik, penulisan, rubrik, presentasi, sampai tanggapan reviewer.", "shot": "assistants.png", "size": 60},
    {"kicker": "Skill", "headline": "Prosedur kerja yang bisa dibaca ulang.", "body": "Instruksi tersimpan sebagai berkas: pola rubrik, protokol tinjauan, sampai pemeriksaan sitasi.", "shot": "skills.png", "size": 62},
    {"kicker": "Tim dan jadwal", "headline": "Brief, spesialis, dan keluaran sebelum mulai.", "body": "Room menyiapkan rencana; sesi tim menampilkan status dan tugas. Jadwal berjalan selama komputer menyala.", "shot": "activity-map.png", "size": 58, "cta": True},
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for i, spec in enumerate(CARDS, start=1):
        img = card(spec, i, len(CARDS))
        path = OUT / f"fitur-thread-{i}.jpg"
        img.save(path, "JPEG", quality=92, optimize=True, progressive=True)
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()

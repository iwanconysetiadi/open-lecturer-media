#!/usr/bin/env python
"""
Visual gelap Open Lecturer 1080x1350 untuk Threads (5 kartu) dan Instagram (6 slide).
Gaya berbeda dari carousel terang: latar navy, tipografi besar, nomor tahap.
Butuh Pillow:  python -m pip install pillow
Jalankan:      python scripts/buat-visual-gelap.py
Keluaran:      media/gelap-thread-*.jpg dan media/gelap-ig-*.jpg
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

INK = (247, 250, 255)
MUTED = (163, 179, 205)
BLUE = (74, 133, 255)
DEEP = (13, 29, 56)
DARK = (8, 18, 36)
WATER = (23, 45, 84)

F_HEAD = str(FONTS / "InterDisplay-Bold.otf")
F_BOLD = str(FONTS / "Inter-Bold.otf")
F_BODY = str(FONTS / "Inter-Regular.otf")


def font(path, size):
    return ImageFont.truetype(path, size)


def background():
    img = Image.new("RGB", (W, H), DARK)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        d.line(
            [(0, y), (W, y)],
            fill=tuple(round(DARK[i] + (DEEP[i] - DARK[i]) * t) for i in range(3)),
        )
    glow = Image.new("L", (1200, 1200), 0)
    ImageDraw.Draw(glow).ellipse([200, 200, 999, 999], fill=52)
    glow = glow.filter(ImageFilter.GaussianBlur(170))
    img.paste(Image.new("RGB", (1200, 1200), (27, 78, 190)), (W - 620, -560), glow)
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


def brand(img):
    d = ImageDraw.Draw(img)
    d.ellipse([M, 100, M + 14, 114], fill=BLUE)
    d.text((M + 28, 88), "Open Lecturer", font=font(F_HEAD, 30), fill=INK)


def headline(d, text, y, size, max_lines=3):
    fnt = font(F_HEAD, size)
    line_h = round(size * 1.1)
    while size > 44:
        lines = wrap(d, text, fnt, CONTENT_W)
        if len(lines) <= max_lines and all(d.textlength(l, font=fnt) <= CONTENT_W + 2 for l in lines):
            break
        size -= 4
        fnt = font(F_HEAD, size)
        line_h = round(size * 1.1)
    for i, line in enumerate(lines):
        d.text((M, y + i * line_h), line, font=fnt, fill=INK)
    return y + len(lines) * line_h


def body(d, text, y, size=38, color=MUTED, max_lines=7):
    fnt = font(F_BODY, size)
    line_h = round(size * 1.52)
    lines = wrap(d, text, fnt, CONTENT_W)[:max_lines]
    for i, line in enumerate(lines):
        d.text((M, y + i * line_h), line, font=fnt, fill=color)
    return y + len(lines) * line_h


def chips(d, items, y):
    x = M
    row_h = 0
    for label, desc in items:
        f1 = font(F_BOLD, 26)
        f2 = font(F_BODY, 22)
        w = max(d.textlength(label, font=f1), d.textlength(desc, font=f2)) + 56
        if x + w > W - M:
            x = M
            y += 132
        d.rounded_rectangle([x, y, x + w, y + 112], 18, fill=(18, 37, 70), outline=(38, 64, 108), width=1)
        d.ellipse([x + 24, y + 30, x + 32, y + 38], fill=BLUE)
        d.text((x + 46, y + 20), label, font=f1, fill=INK)
        d.text((x + 46, y + 56), desc, font=f2, fill=MUTED)
        x += w + 20
        row_h = max(row_h, 112)
    return y + row_h


def footer(img, index, total, cta=False):
    d = ImageDraw.Draw(img)
    d.line([(M, 1218), (W - M, 1218)], fill=(34, 57, 96), width=1)
    d.text((M, 1242), "openlecturer.site", font=font(F_BOLD, 30 if cta else 26), fill=BLUE if cta else MUTED)
    label = f"{index:02d} / {total:02d}"
    w = d.textlength(label, font=font(F_BOLD, 26))
    d.text((W - M - w, 1244), label, font=font(F_BOLD, 26), fill=MUTED)


def card(spec, index, total):
    img = background()
    d = ImageDraw.Draw(img)

    # Nomor besar sebagai latar tipografi.
    if spec.get("num"):
        fn = font(F_HEAD, 300)
        w = d.textlength(spec["num"], font=fn)
        d.text((W - M - w, 800), spec["num"], font=fn, fill=WATER)

    brand(img)
    spaced(d, (M + 1, 176), spec["kicker"].upper(), font(F_BOLD, 21), BLUE, 3.4)

    end = headline(d, spec["headline"], 300, spec.get("size", 96), spec.get("max_lines", 3))
    if spec.get("body"):
        end = body(d, spec["body"], end + 42, spec.get("body_size", 38))
    if spec.get("chips"):
        chips(d, spec["chips"], max(end + 56, 900))
    footer(img, index, total, spec.get("cta", False))
    return img


IG = [
    {"kicker": "Alur kerja artikel", "headline": "Satu artikel, lima tahap.", "body": "Dari catatan literatur sampai berkas submisi. Tiap tahap meninggalkan berkas yang bisa dibuka lagi, bukan percakapan yang hilang.", "size": 96, "chips": [("Research", "catatan dan bukti"), ("Writing", "kerangka dan draf"), ("Analysis", "temuan tinjauan")]},
    {"kicker": "01 · Catatan", "num": "01", "headline": "Catatan yang menyebut halamannya.", "body": "paper-reading menjelaskan isi paper berdasarkan teks, persamaan, gambar, tabel, dan lokasi halaman. literature-mapping menyintesis lintas paper.", "size": 88},
    {"kicker": "02 · Kerangka", "num": "02", "headline": "Kerangka sebelum kalimat.", "body": "Room menyusun struktur dan argumen lebih dulu: bagian mana yang harus ada, klaim apa yang ditopang bukti apa. Hasilnya menjadi dasar draf.", "size": 88},
    {"kicker": "03 · Draf", "num": "03", "headline": "Teks tersimpan sambil Anda mengetik.", "body": "Editor tiga kolom: dokumen, teks, pratinjau. Sitasi Zotero disisipkan sebagai kunci yang tetap dikenali saat diekspor ke LaTeX.", "size": 84},
    {"kicker": "04 · Tinjauan", "num": "04", "headline": "Temuan yang punya lokasi dan bukti.", "body": "Setiap temuan mencatat lokasi, bukti, saran, tingkat keparahan, dan status open atau resolved. Pratinjau sumber tetap terbuka di sampingnya.", "size": 82},
    {"kicker": "05 · Submisi", "num": "05", "headline": "Kompilasi berhasil belum berarti siap kirim.", "body": "LaTeX Studio mengompilasi sumber menjadi PDF. Problems, warnings, dan build log tetap dibaca. Engine TeX dipasang sendiri di komputer Anda.", "size": 80, "cta": True},
]

THREAD = [
    {"kicker": "01 · Catatan", "num": "01", "headline": "Catatan literatur yang menyebut halamannya.", "body": "paper-reading menjelaskan isi paper berdasarkan teks, persamaan, gambar, tabel, dan lokasi halaman. literature-mapping menyintesis lintas paper.", "size": 84},
    {"kicker": "02 · Kerangka", "num": "02", "headline": "Kerangka sebelum kalimat.", "body": "Room menyusun struktur dan argumen lebih dulu. Yang disepakati di sini menjadi dasar draf, bukan percakapan yang hilang saat tab ditutup.", "size": 88},
    {"kicker": "03 · Draf", "num": "03", "headline": "Teks tersimpan sambil Anda mengetik.", "body": "Editor tiga kolom, jumlah kata terlihat, dan sitasi Zotero yang tetap dikenali saat diekspor ke LaTeX.", "size": 88},
    {"kicker": "04 · Tinjauan", "num": "04", "headline": "Temuan, bukan ingatan.", "body": "Lokasi, bukti, saran, tingkat keparahan, dan status. Pratinjau sumber terbuka di samping temuan.", "size": 96},
    {"kicker": "05 · Submisi", "num": "05", "headline": "Kompilasi berhasil belum berarti siap kirim.", "body": "Problems dan build log tetap dibaca. Engine TeX dipasang sendiri di komputer Anda.", "size": 84, "cta": True},
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for i, spec in enumerate(IG, start=1):
        img = card(spec, i, len(IG))
        path = OUT / f"gelap-ig-{i}.jpg"
        img.save(path, "JPEG", quality=92, optimize=True, progressive=True)
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size // 1024} KB")
    for i, spec in enumerate(THREAD, start=1):
        img = card(spec, i, len(THREAD))
        path = OUT / f"gelap-thread-{i}.jpg"
        img.save(path, "JPEG", quality=92, optimize=True, progressive=True)
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()

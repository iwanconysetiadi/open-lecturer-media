#!/usr/bin/env python
"""
Membuat slide carousel Open Lecturer 1080x1350 (4:5) dari screenshot asli aplikasi.
Butuh Pillow:  python -m pip install pillow
Jalankan:      python scripts/buat-carousel.py
Keluaran:      media/carousel-*.jpg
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
WHITE = (255, 255, 255)

F_HEAD = str(FONTS / "InterDisplay-Bold.otf")
F_BOLD = str(FONTS / "Inter-Bold.otf")
F_BODY = str(FONTS / "Inter-Regular.otf")


def font(path, size):
    return ImageFont.truetype(path, size)


def background():
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    top, bottom = (255, 255, 255), (232, 239, 251)
    for y in range(H):
        t = y / (H - 1)
        d.line(
            [(0, y), (W, y)],
            fill=tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3)),
        )
    glow = Image.new("L", (1100, 1100), 0)
    ImageDraw.Draw(glow).ellipse([220, 220, 879, 879], fill=42)
    glow = glow.filter(ImageFilter.GaussianBlur(150))
    img.paste(Image.new("RGB", (1100, 1100), (27, 95, 245)), (W - 520, -430), glow)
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


def footer(img, index, total, cta=False):
    d = ImageDraw.Draw(img)
    d.line([(M, 1222), (W - M, 1222)], fill=LINE, width=1)
    d.text((M, 1244 if cta else 1246), "openlecturer.site", font=font(F_BOLD, 30 if cta else 26), fill=BLUE if cta else FAINT)
    label = f"{index:02d} / {total:02d}"
    w = d.textlength(label, font=font(F_BOLD, 26))
    d.text((W - M - w, 1246), label, font=font(F_BOLD, 26), fill=FAINT)


def headline(d, text, y, size, max_lines=4, color=NAVY):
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
        d.text((M, y + i * line_h), line, font=fnt, fill=color)
    return y + len(lines) * line_h


def body(d, text, y, size=36, color=MUTED, max_lines=8):
    fnt = font(F_BODY, size)
    line_h = round(size * 1.5)
    lines = wrap(d, text, fnt, CONTENT_W)[:max_lines]
    for i, line in enumerate(lines):
        d.text((M, y + i * line_h), line, font=fnt, fill=color)
    return y + len(lines) * line_h


def bullets(d, items, y, size=34):
    fnt = font(F_BODY, size)
    bold = font(F_BOLD, size)
    line_h = round(size * 1.45)
    gap = 20
    for item in items:
        d.ellipse([M + 2, y + size // 2 - 4, M + 10, y + size // 2 + 4], fill=BLUE)
        name, sep, rest = item.partition(" · ")
        if sep:
            w_name = d.textlength(name, font=bold)
            w_rest = d.textlength(sep + rest, font=fnt)
            if w_name + w_rest <= CONTENT_W - 34:
                d.text((M + 30, y), name, font=bold, fill=NAVY)
                d.text((M + 30 + w_name, y), sep + rest, font=fnt, fill=MUTED)
                y += line_h + gap
                continue
        lines = wrap(d, item, fnt, CONTENT_W - 34)
        for i, line in enumerate(lines):
            d.text((M + 30, y + i * line_h), line, font=bold if i == 0 else fnt, fill=NAVY if i == 0 else MUTED)
        y += len(lines) * line_h + gap
    return y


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


def strip(d, items, y):
    col_w = (CONTENT_W - 40) // 2
    for i, (label, desc) in enumerate(items):
        x = M + (i % 2) * (col_w + 40)
        row = i // 2
        cy = y + row * 108
        d.rounded_rectangle([x, cy, x + col_w, cy + 88], 14, fill=(255, 255, 255), outline=(224, 232, 245), width=1)
        d.ellipse([x + 22, cy + 32, x + 32, cy + 42], fill=BLUE)
        d.text((x + 46, cy + 20), label, font=font(F_BOLD, 26), fill=NAVY)
        d.text((x + 46, cy + 52), desc, font=font(F_BODY, 22), fill=MUTED)
    return y + ((len(items) + 1) // 2) * 108


def text_slide(spec, index, total):
    img = background()
    d = ImageDraw.Draw(img)
    header(img, spec["kicker"])
    end = headline(d, spec["headline"], 246, spec.get("size", 96), spec.get("max_lines", 4))
    if spec.get("bullets"):
        bullets(d, spec["bullets"], end + 46)
    elif spec.get("body"):
        end = body(d, spec["body"], end + 44, spec.get("body_size", 36))
    if spec.get("strip"):
        strip(d, spec["strip"], max(end + 56, 900))
    if spec.get("note"):
        d.rectangle([M, 1140, M + 54, 1146], fill=BLUE)
        body(d, spec["note"], 1168, 28, FAINT, 2)
    footer(img, index, total, spec.get("cta", False))
    return img


def shot_slide(spec, index, total):
    img = background()
    d = ImageDraw.Draw(img)
    header(img, spec["kicker"])
    end = headline(d, spec["headline"], 246, spec.get("size", 68), spec.get("max_lines", 3))
    if spec.get("body"):
        body(d, spec["body"], end + 22, 34, MUTED, 2)
    top = max(end + 150, 636)
    width = 840
    screenshot(img, spec["shot"], (W - width) // 2, top, width, round(width * 0.625))
    footer(img, index, total, spec.get("cta", False))
    return img


CAROUSELS = {
    "a": [
        {"kicker": "Ruang kerja akademik", "headline": "Pekerjaan akademik tidak selesai dalam satu percakapan.", "body": "Riset, pengajaran, penulisan, dan tinjauan berjalan lintas sesi, berkas, dan revisi. Satu ruang kerja desktop menyimpannya.", "size": 92, "strip": [("Research", "pertanyaan dan sumber"), ("Teaching", "capaian dan materi"), ("Writing", "draf dan manuskrip"), ("Analysis", "bukti dan temuan")]},
        {"kicker": "Empat ruang kerja", "headline": "Research, Teaching, Writing, Analysis.", "body": "Empat pintu masuk, satu proyek. Tiap ruang kerja punya brief, spesialis, dan keluaran yang jelas.", "shot": "research.png", "size": 72},
        {"kicker": "Yang sering hilang", "headline": "Konteksnya, bukan idenya.", "bullets": ["Catatan literatur di satu folder.", "Kerangka di dokumen lain.", "Keputusan revisi tinggal di percakapan kemarin.", "Besok, semuanya dijelaskan ulang."], "size": 96},
        {"kicker": "Proyek", "headline": "Berkas, percakapan, dan keputusan tetap terhubung.", "body": "Saat proyek dibuka lagi, PDF, slide, dan grafiknya masih punya konteks.", "shot": "home.png", "size": 68},
        {"kicker": "Mulai", "headline": "Mulai dari satu proyek, bukan dari prompt sempurna.", "body": "Desktop untuk Windows, macOS, dan Linux.", "size": 92, "cta": True, "strip": [("Open-source", "fork dan kontribusi"), ("Model-agnostic", "pilih provider sendiri"), ("Human-in-the-loop", "verifikasi oleh Anda"), ("Gratis", "tanpa biaya lisensi")], "note": "Dosen dan peneliti tetap yang memeriksa dan memutuskan."},
    ],
    "b": [
        {"kicker": "Tiga studio", "headline": "Tempat hasil diperiksa, bukan hanya dihasilkan.", "body": "LaTeX, Presentation, Scientific Data, dan referensi Zotero membaca berkas dari proyek yang sama.", "size": 92, "strip": [("LaTeX", "sumber dan PDF"), ("Presentation", "deck dan navigator"), ("Scientific Data", "figure dan report"), ("References", "Zotero dan sitasi")]},
        {"kicker": "LaTeX Studio", "headline": "Kompilasi berhasil belum berarti PDF siap dibaca.", "body": "Problems, warnings, build log, dan output diperiksa satu per satu.", "shot": "latex.png", "size": 68},
        {"kicker": "Presentation Studio", "headline": "Deck yang urutannya bisa Anda periksa.", "body": "Berkas Beamer di folder slides menjadi deck PDF dengan navigator slide.", "shot": "presentation.png", "size": 72},
        {"kicker": "Scientific Data", "headline": "Grafik yang bisa dijelaskan kembali.", "body": "Figure, notebook, dan report disimpan bersama dataset serta pengaturan analisisnya.", "shot": "scientific-data.png", "size": 76},
        {"kicker": "Referensi", "headline": "Klaim tanpa bukti hanyalah kalimat.", "body": "Pustaka Zotero lokal, ekspor BibTeX, dan sitasi bukti ber-offset.\n\nPratinjau PDF masih read-only, jadi penanda halaman disiapkan sendiri.", "size": 88, "cta": True, "strip": [("Zotero lokal", "pustaka proyek"), ("BibTeX", "ekspor sitasi"), ("Bukti ber-offset", "posisi dalam teks"), ("Read-only", "penanda manual")]},
    ],
    "c": [
        {"kicker": "20 asisten", "headline": "Peran akademik, bukan satu chatbot serba bisa.", "body": "Rena untuk perencanaan riset. Lita untuk tinjauan pustaka. Sita untuk statistik.", "size": 84, "strip": [("Rena", "perencanaan riset"), ("Lita", "tinjauan pustaka"), ("Sita", "analisis statistik"), ("Risa", "penulisan akademik")]},
        {"kicker": "Contoh peran", "headline": "Pilih yang sesuai pekerjaan hari ini.", "bullets": ["Rena · proposal dan work package", "Meta · desain dan etika penelitian", "Dita · kualitas dataset", "Kira · rencana perkuliahan", "Vina · rubrik dan asesmen", "Sena · presentasi dan sidang", "Gita · grafik ilmiah", "Reva · tanggapan reviewer"], "size": 88},
        {"kicker": "97 skill", "headline": "Prosedur kerja yang bisa dibaca ulang.", "body": "Skill menyimpan instruksi kerja, misalnya pola penyusunan rubrik.", "shot": "skills.png", "size": 72},
        {"kicker": "Peta aktivitas", "headline": "Rencana yang menyebut siapa dan apa yang dihasilkan.", "body": "Brief, spesialis yang disarankan, dan output terlihat sebelum pekerjaan dijalankan.", "shot": "activity-map.png", "size": 64},
        {"kicker": "Batasnya", "headline": "Yang memutuskan tetap dosen dan peneliti.", "body": "Asisten membantu menjalankan pekerjaan. Ketepatan isi, metode, dan keputusan akhir tetap diperiksa manusia.", "size": 88, "cta": True, "strip": [("Human-in-the-loop", "verifikasi oleh Anda"), ("Windows · macOS · Linux", "aplikasi desktop"), ("Open-source", "kode bisa dibaca"), ("Model-agnostic", "tidak dikunci satu model")], "note": "Jadwal berjalan di komputer Anda, jadi perangkat harus menyala."},
    ],
}


def launch_card():
    img = background()
    d = ImageDraw.Draw(img)
    logo = Image.open(ASSETS / "logo.png").convert("RGBA")
    lw = 500
    lh = round(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    img.paste(logo, ((W - lw) // 2, 190), logo)

    kicker = "PELUNCURAN · VERSI 1"
    fk = font(F_BOLD, 22)
    kw = sum(d.textlength(c, font=fk) + 4 for c in kicker) - 4
    spaced(d, ((W - kw) / 2, 392), kicker, fk, BLUE, 4)

    text = "Ruang kerja akademik untuk mengajar, meneliti, dan menulis."
    fnt = font(F_HEAD, 86)
    lines = wrap(d, text, fnt, CONTENT_W)
    y = 486
    for line in lines:
        w = d.textlength(line, font=fnt)
        d.text(((W - w) / 2, y), line, font=fnt, fill=NAVY)
        y += round(86 * 1.14)

    d.line([(W / 2 - 60, y + 54), (W / 2 + 60, y + 54)], fill=BLUE, width=4)

    sub = "Satu proyek untuk riset, pengajaran, penulisan, dan tinjauan.\nDengan asisten AI yang tetap bisa Anda periksa."
    fs = font(F_BODY, 34)
    sy = y + 108
    for line in sub.split("\n"):
        w = d.textlength(line, font=fs)
        d.text(((W - w) / 2, sy), line, font=fs, fill=MUTED)
        sy += 52

    chips = ["Gratis", "Open-source", "Windows · macOS · Linux"]
    fy = 1080
    widths = [d.textlength(c, font=font(F_BOLD, 24)) + 48 for c in chips]
    total = sum(widths) + 16 * (len(chips) - 1)
    x = (W - total) / 2
    for chip, cw in zip(chips, widths):
        d.rounded_rectangle([x, fy, x + cw, fy + 54], 27, fill=(255, 255, 255), outline=(214, 225, 242), width=1)
        d.text((x + 24, fy + 15), chip, font=font(F_BOLD, 24), fill=NAVY)
        x += cw + 16

    url = "openlecturer.site"
    fu = font(F_BOLD, 34)
    uw = d.textlength(url, font=fu)
    d.text(((W - uw) / 2, 1200), url, font=fu, fill=BLUE)
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    card = launch_card()
    card.save(OUT / "launch-card.jpg", "JPEG", quality=92, optimize=True, progressive=True)
    print(f"media/launch-card.jpg  {(OUT / 'launch-card.jpg').stat().st_size // 1024} KB")
    for key, slides in CAROUSELS.items():
        total = len(slides)
        for i, spec in enumerate(slides, start=1):
            img = shot_slide(spec, i, total) if spec.get("shot") else text_slide(spec, i, total)
            path = OUT / f"carousel-{key}{i}.jpg"
            img.save(path, "JPEG", quality=92, optimize=True, progressive=True)
            print(f"{path.relative_to(ROOT)}  {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()

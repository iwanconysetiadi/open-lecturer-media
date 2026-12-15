#!/usr/bin/env python
"""
Visual LaTeX Open Lecturer 1080x1350 untuk Threads (5 kartu) dan Instagram (6 slide).
Varian ketiga: kertas krem, judul serif, label sans. Basis tetap: logo, Inter, biru.
Butuh Pillow:  python -m pip install pillow
Jalankan:      python scripts/buat-visual-latex.py
Keluaran:      media/latex-thread-*.jpg dan media/latex-ig-*.jpg
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = Path(r"D:\Manuscript\Publikasi-OL\technical-brief\assets")
FONTS = ASSETS / "fonts"
OUT = ROOT / "media"

W, H = 1080, 1350
M = 96
CONTENT_W = W - 2 * M

PAPER = (250, 247, 240)
PAPER_DEEP = (243, 238, 226)
INK = (22, 24, 29)
MUTED = (82, 82, 88)
BLUE = (27, 95, 245)
RULE = (217, 208, 192)
GHOST = (231, 222, 205)

F_HEAD = str(FONTS / "NotoSerifDisplay-Bold.ttf")
F_BOLD = str(FONTS / "Inter-Bold.otf")
F_BODY = str(FONTS / "Inter-Regular.otf")


def font(path, size):
    return ImageFont.truetype(path, size)


def background():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(round(PAPER[i] + (PAPER_DEEP[i] - PAPER[i]) * t) for i in range(3)))
    # tekstur halus seperti kertas
    noise = Image.effect_noise((W, H), 8).convert("L")
    tint = Image.new("RGB", (W, H), (206, 196, 176))
    img = Image.composite(tint, img, noise.point(lambda v: 12 if v > 150 else 0))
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
    logo = Image.open(ASSETS / "logo.png").convert("RGBA")
    lw = 176
    lh = round(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    img.paste(logo, (M, 84), logo)


def headline(d, text, y, size, max_lines=4):
    fnt = font(F_HEAD, size)
    line_h = round(size * 1.2)
    while size > 44:
        lines = wrap(d, text, fnt, CONTENT_W)
        if len(lines) <= max_lines and all(d.textlength(l, font=fnt) <= CONTENT_W + 2 for l in lines):
            break
        size -= 3
        fnt = font(F_HEAD, size)
        line_h = round(size * 1.2)
    for i, line in enumerate(lines):
        d.text((M, y + i * line_h), line, font=fnt, fill=INK)
    return y + len(lines) * line_h


def body(d, text, y, size=36, color=MUTED, max_lines=7):
    fnt = font(F_BODY, size)
    line_h = round(size * 1.55)
    lines = wrap(d, text, fnt, CONTENT_W)[:max_lines]
    for i, line in enumerate(lines):
        d.text((M, y + i * line_h), line, font=fnt, fill=color)
    return y + len(lines) * line_h


def code_block(d, lines, y):
    fnt = font(F_BODY, 26)
    pad = 30
    height = pad * 2 + len(lines) * 40
    d.rounded_rectangle([M, y, W - M, y + height], 10, fill=(255, 255, 255), outline=RULE, width=1)
    d.rectangle([M, y, M + 4, y + height], fill=BLUE)
    for i, line in enumerate(lines):
        d.text((M + pad, y + pad + i * 40), line, font=fnt, fill=(46, 48, 56))
    return y + height


def footer(img, index, total, cta=False):
    d = ImageDraw.Draw(img)
    d.line([(M, 1216), (W - M, 1216)], fill=RULE, width=2)
    d.text((M, 1242), "openlecturer.site", font=font(F_BOLD, 28 if cta else 25), fill=BLUE if cta else MUTED)
    label = f"{index} / {total}"
    w = d.textlength(label, font=font(F_BOLD, 24))
    d.text((W - M - w, 1244), label, font=font(F_BOLD, 24), fill=MUTED)


def card(spec, index, total):
    img = background()
    d = ImageDraw.Draw(img)

    if spec.get("num") and not spec.get("code"):
        fn = font(F_HEAD, 320)
        w = d.textlength(spec["num"], font=fn)
        d.text((W - M - w + 10, 830), spec["num"], font=fn, fill=GHOST)

    brand(img)
    spaced(d, (M, 186), spec["kicker"].upper(), font(F_BOLD, 20), BLUE, 3.6)
    d.line([(M, 232), (M + 64, 232)], fill=BLUE, width=3)

    end = headline(d, spec["headline"], 300, spec.get("size", 84), spec.get("max_lines", 4))
    if spec.get("body"):
        end = body(d, spec["body"], end + 44, spec.get("body_size", 36))
    if spec.get("code"):
        code_block(d, spec["code"], max(end + 60, 900))
    footer(img, index, total, spec.get("cta", False))
    return img


IG = [
    {"kicker": "LaTeX Studio", "headline": "Dari sumber ke PDF, dan yang tetap harus diperiksa.", "body": "Editor sumber, pratinjau, dan hasil kompilasi dalam satu halaman. Setiap perubahan bisa dilihat dampaknya pada dokumen yang sebenarnya.", "size": 82, "code": ["\\documentclass{article}", "\\begin{document}", "  ...", "\\end{document}"]},
    {"kicker": "Compile root", "num": "01", "headline": "Yang dikompilasi selalu dokumen utama.", "body": "Saat menyunting berkas yang disertakan, studio tetap mengompilasi dokumen induknya. Berkas bagian tidak memuat pembukaan lengkap, jadi mengompilasinya sendiri menghasilkan error yang menyesatkan.", "size": 76},
    {"kicker": "Panel build", "num": "02", "headline": "Baca error pertama, bukan yang terpanjang.", "body": "Problems mengumpulkan error, Warnings peringatan, Build log catatan lengkap, Output menampilkan PDF dan berkas bantu. Satu kurung kurawal yang lupa sering memicu rentetan pesan.", "size": 74, "code": ["! Missing $ inserted.", "<inserted text>", "l.42 ... energi $E = mc^2"]},
    {"kicker": "Engine", "num": "03", "headline": "Engine tidak disertakan.", "body": "Kompilasi memakai XeLaTeX, LuaLaTeX, Tectonic, atau latexmk yang terpasang di komputer Anda. Bila engine tidak ditemukan, studio menampilkan petunjuk — pasang, lalu segarkan daftarnya.", "size": 78},
    {"kicker": "Template", "num": "04", "headline": "Gaya dokumen tidak menempel sendiri.", "body": "Registry mengingat lokasi template, tidak menyalin berkasnya. LaTeX Studio mengompilasi proyek apa adanya, jadi berkas gaya perlu disalin ke proyek atau pekerjaan dimulai dari proyek yang sudah memakainya.", "size": 72},
    {"kicker": "Sebelum dikirim", "num": "05", "headline": "Kompilasi berhasil belum berarti PDF siap dibaca.", "body": "Overfull box dan figure yang hilang tetap mungkin muncul. Log dan pratinjau dibaca berdampingan, bukan salah satu saja.", "size": 76, "cta": True},
]

THREAD = [
    {"kicker": "01 · Sumber", "num": "01", "headline": "Kompilasi bukan tujuan. PDF yang benar adalah tujuannya.", "body": "LaTeX Studio menyatukan editor sumber, pratinjau, dan hasil kompilasi. Setiap perubahan bisa langsung dilihat dampaknya.", "size": 74},
    {"kicker": "02 · Compile root", "num": "02", "headline": "Selalu dokumen utama.", "body": "Menyunting berkas bagian tidak mengubah compile root. Berkas itu tidak memuat pembukaan dokumen, jadi dikompilasi sendiri hasilnya error palsu.", "size": 84},
    {"kicker": "03 · Diagnostik", "num": "03", "headline": "Problems, Warnings, Build log, Output.", "body": "Baca error pertama sebelum memperbaiki yang lain. Satu kurung kurawal yang lupa bisa memicu sepuluh pesan.", "size": 78},
    {"kicker": "04 · Template", "num": "04", "headline": "Registry mengingat lokasi, bukan menyalin berkas.", "body": "Tidak ada tombol pakai template sekali klik. Berkas gaya disalin ke proyek, atau mulai dari proyek yang sudah memakainya.", "size": 76},
    {"kicker": "05 · Engine", "num": "05", "headline": "Engine ada di komputer Anda.", "body": "XeLaTeX, LuaLaTeX, Tectonic, atau latexmk. Kalau belum ada, studio memberi petunjuk; yang perlu dipasang engine-nya, bukan mengganti format kerja.", "size": 76, "cta": True},
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for i, spec in enumerate(IG, start=1):
        img = card(spec, i, len(IG))
        path = OUT / f"latex-ig-{i}.jpg"
        img.save(path, "JPEG", quality=92, optimize=True, progressive=True)
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size // 1024} KB")
    for i, spec in enumerate(THREAD, start=1):
        img = card(spec, i, len(THREAD))
        path = OUT / f"latex-thread-{i}.jpg"
        img.save(path, "JPEG", quality=92, optimize=True, progressive=True)
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()

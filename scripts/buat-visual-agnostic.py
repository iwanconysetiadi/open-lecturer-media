#!/usr/bin/env python
"""
Visual thread 'Tidak Terikat Model' Open Lecturer: 15 kartu 1080x1350.
Gaya keempat: biru muda ber-grid, label langkah, blok perintah.
Basis tetap: logo, Inter, biru #1B5FF5, openlecturer.site.
Butuh Pillow:  python -m pip install pillow
Jalankan:      python scripts/buat-visual-agnostic.py
Keluaran:      media/agnostic-thread-01.jpg ... -15.jpg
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
BLUE_SOFT = (232, 240, 255)
MUTED = (72, 86, 116)
LINE = (214, 226, 245)
GRID = (223, 233, 249)

F_HEAD = str(FONTS / "InterDisplay-Bold.otf")
F_BOLD = str(FONTS / "Inter-Bold.otf")
F_BODY = str(FONTS / "Inter-Regular.otf")
MONO_PATH = Path(r"C:\Windows\Fonts\consola.ttf")
F_MONO = str(MONO_PATH) if MONO_PATH.exists() else F_BODY


def font(path, size):
    return ImageFont.truetype(path, size)


def background():
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    top, bottom = (252, 253, 255), (226, 238, 254)
    for y in range(H):
        t = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    # grid halus seperti kertas catatan
    for x in range(0, W, 72):
        d.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 72):
        d.line([(0, y), (W, y)], fill=GRID, width=1)
    glow = Image.new("L", (1100, 1100), 0)
    ImageDraw.Draw(glow).ellipse([220, 220, 879, 879], fill=46)
    glow = glow.filter(ImageFilter.GaussianBlur(150))
    img.paste(Image.new("RGB", (1100, 1100), BLUE), (W - 540, -450), glow)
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


def header(img, d, index, total):
    logo = Image.open(ASSETS / "logo.png").convert("RGBA")
    lw = 190
    lh = round(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    img.paste(logo, (M, 72), logo)
    spaced(d, (M + 2, 152), "UNTUK SEMUA BIDANG", font(F_BOLD, 20), BLUE, 3.2)
    label = f"{index:02d} / {total:02d}"
    w = d.textlength(label, font=font(F_BOLD, 24))
    d.text((W - M - w, 150), label, font=font(F_BOLD, 24), fill=MUTED)


def fit_headline(d, text, size=80, max_lines=4):
    fnt = font(F_HEAD, size)
    while size > 42:
        lines = wrap(d, text, fnt, CONTENT_W)
        if len(lines) <= max_lines and all(d.textlength(l, font=fnt) <= CONTENT_W + 2 for l in lines):
            return fnt, lines, round(size * 1.1)
        size -= 4
        fnt = font(F_HEAD, size)
    lines = wrap(d, text, fnt, CONTENT_W)
    return fnt, lines, round(size * 1.1)


def layout_blocks(d, blocks, y, scale):
    ops = []
    for block in blocks:
        kind = block[0]
        if kind == "p":
            size = round(34 * scale)
            fnt = font(F_BODY, size)
            line_h = round(size * 1.5)
            for line in wrap(d, block[1], fnt, CONTENT_W):
                ops.append(("text", M, y, line, fnt, MUTED))
                y += line_h
            y += round(22 * scale)
        elif kind == "b":
            size = round(34 * scale)
            fnt = font(F_BODY, size)
            line_h = round(size * 1.48)
            for item in block[1]:
                lines = wrap(d, item, fnt, CONTENT_W - 36)
                ops.append(("dot", M + 4, y + round(size * 0.55), None, None, BLUE))
                for i, line in enumerate(lines):
                    ops.append(("text", M + 36, y, line, fnt, MUTED))
                    y += line_h
                y += round(20 * scale)
            y += round(8 * scale)
        elif kind == "rows":
            size = round(31 * scale)
            f_title = font(F_BOLD, round(28 * scale))
            f_desc = font(F_BODY, size)
            line_h = round(size * 1.42)
            for title, desc in block[1]:
                lines = wrap(d, desc, f_desc, CONTENT_W)
                ops.append(("text", M, y, title, f_title, NAVY))
                yy = y + round(44 * scale)
                for line in lines:
                    ops.append(("text", M, yy, line, f_desc, MUTED))
                    yy += line_h
                y = yy + round(16 * scale)
                ops.append(("line", M, y, W - M, None, LINE))
                y += round(18 * scale)
            y += round(8 * scale)
        elif kind == "code":
            f_m = font(F_MONO, round(34 * scale))
            pad_x, pad_y, gap = round(28 * scale), round(20 * scale), round(14 * scale)
            line_h = round(46 * scale)
            height = pad_y * 2 + len(block[1]) * line_h - gap
            ops.append(("codebox", M, y, W - M, y + height, None))
            yy = y + pad_y
            for line in block[1]:
                ops.append(("text", M + pad_x, yy, line, f_m, (24, 44, 84)))
                yy += line_h
            y += height + round(26 * scale)
        elif kind == "pills":
            gap = 22
            w = (CONTENT_W - gap) // 2
            h = round(168 * scale)
            for i, (label, sub) in enumerate(block[1]):
                x = M + i * (w + gap)
                ops.append(("pill", x, y, w, h, i))
                f_l = font(F_BOLD, round(20 * scale))
                f_s = font(F_HEAD, round(40 * scale))
                ops.append(("text", x + 28, y + 30, label, f_l, BLUE))
                ops.append(("text", x + 28, y + 74, sub, f_s, NAVY))
            y += h + round(26 * scale)
    return ops, y


def content_height(blocks, scale):
    probe = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(probe)
    _, end = layout_blocks(d, blocks, 0, scale)
    return end


def card(spec, index, total):
    img = background()
    d = ImageDraw.Draw(img)

    # angka hantu di kanan bawah
    ghost = font(F_HEAD, 300)
    gn = f"{index:02d}"
    gw = d.textlength(gn, font=ghost)
    d.text((W - M - gw + 18, 880), gn, font=ghost, fill=(224, 236, 254))

    header(img, d, index, total)

    # tag pill
    tag = spec["tag"].upper()
    f_tag = font(F_BOLD, 20)
    tw = sum(d.textlength(ch, font=f_tag) + 2.6 for ch in tag)
    pill_w = round(tw + 40)
    d.rounded_rectangle([M, 230, M + pill_w, 280], 25, fill=BLUE_SOFT, outline=(186, 209, 252), width=1)
    spaced(d, (M + 20, 243), tag, f_tag, BLUE, 2.6)

    # headline
    f_head, lines, line_h = fit_headline(d, spec["headline"], spec.get("size", 80), spec.get("max_lines", 4))
    y = 318
    for line in lines:
        d.text((M, y), line, font=f_head, fill=NAVY)
        y += line_h
    y += 46

    # blocks: auto-fit sampai footer (y <= 1186)
    scale = 1.0
    while scale > 0.74 and content_height(spec["blocks"], scale) > 1186 - y:
        scale -= 0.03
    ops, _ = layout_blocks(d, spec["blocks"], y, scale)
    for op in ops:
        kind = op[0]
        if kind == "text":
            _, x, yy, text, fnt, fill = op
            d.text((x, yy), text, font=fnt, fill=fill)
        elif kind == "dot":
            _, x, yy, _, _, fill = op
            d.ellipse([x, yy - 5, x + 10, yy + 5], fill=fill)
        elif kind == "line":
            _, x1, yy, x2, _, fill = op
            d.line([(x1, yy), (x2, yy)], fill=fill, width=1)
        elif kind == "codebox":
            _, x1, y1, x2, y2, _ = op
            d.rounded_rectangle([x1, y1, x2, y2], 16, fill=(255, 255, 255), outline=LINE, width=2)
            d.rectangle([x1, y1 + 10, x1 + 5, y2 - 10], fill=BLUE)
        elif kind == "pill":
            _, x, yy, w, h, i = op
            fill = (255, 255, 255)
            outline = (186, 209, 252) if i == 0 else (196, 206, 226)
            d.rounded_rectangle([x, yy, x + w, yy + h], 20, fill=fill, outline=outline, width=2)
            d.rectangle([x, yy + 24, x + 5, yy + h - 24], fill=BLUE if i == 0 else NAVY)

    # footer
    d.line([(M, 1222), (W - M, 1222)], fill=LINE, width=2)
    cta = spec.get("cta", False)
    d.text((M, 1244), "openlecturer.site", font=font(F_BOLD, 30 if cta else 26), fill=BLUE if cta else MUTED)
    tail = f"{index:02d} / {total:02d}"
    tw2 = d.textlength(tail, font=font(F_BOLD, 24))
    d.text((W - M - tw2, 1246), tail, font=font(F_BOLD, 24), fill=MUTED)
    return img


CARDS = [
    {
        "tag": "Mulai",
        "headline": "Tidak terikat satu AI",
        "blocks": [
            ("p", "Model-agnostic: Anda bebas memilih GPT, Claude, Gemini, DeepSeek, atau layanan lain yang didukung."),
            ("p", "Open Lecturer menyiapkan ruang kerja dan prosedurnya. \"Otak\" AI-nya Anda pilih sendiri."),
        ],
    },
    {
        "tag": "Ibarat",
        "headline": "Ruang kerja tetap sama",
        "blocks": [
            ("rows", [
                ("Model AI", "Orang yang membantu mengerjakan"),
                ("Asisten, skill, berkas", "Ruang kerja dan prosedurnya"),
            ]),
            ("p", "Ganti model, ruang kerjanya tetap. Tidak perlu mulai dari nol."),
        ],
    },
    {
        "tag": "Ganti model",
        "headline": "Kapan saja",
        "blocks": [
            ("b", [
                "Assistants → pilih atau duplikasi asisten → Engine dan Model",
                "Kunci API: Settings → Model · CLI: login di programnya",
                "Perubahan berlaku untuk percakapan baru; percakapan lama tetap",
                "Bisa membandingkan hasil dua model pada tugas yang sama",
            ]),
        ],
    },
    {
        "tag": "Skill",
        "headline": "Tidak milik satu model",
        "blocks": [
            ("b", [
                "Paket instruksi: langkah, urutan, hal yang harus diperiksa",
                "Folder berisi SKILL.md — panduan, bukan program",
                "Skill yang sama bisa dipakai bersama model mana pun",
            ]),
        ],
    },
    {
        "tag": "Skill bawaan",
        "headline": "Cara kerja, bukan isi jurusan",
        "size": 74,
        "blocks": [
            ("b", [
                "Merencanakan riset · membaca paper · memeriksa argumen",
                "Menulis · membuat rubrik · menganalisis data · presentasi · meninjau naskah",
                "Tidak mengandaikan satu bidang tertentu",
            ]),
        ],
    },
    {
        "tag": "Lintas bidang",
        "headline": "Dipakai di bidang apa pun",
        "blocks": [
            ("rows", [
                ("Biologi", "Membaca paper, merancang eksperimen, menilai bukti"),
                ("Hukum", "Menyusun argumen, memeriksa klaim, merevisi tulisan"),
                ("Pendidikan", "Capaian belajar, rubrik, soal, catatan kuliah"),
                ("Ekonomi", "Membaca data, menilai metode, menulis laporan"),
            ]),
        ],
    },
    {
        "tag": "Konteks",
        "headline": "Anda yang membawa bidang",
        "blocks": [
            ("b", [
                "Bawa data, istilah, aturan, gaya jurnal, dan contoh naskah",
                "Skill dan model membantu proses berpikir serta menulis",
                "Keahlian bidang tetap di tangan Anda — periksa hasilnya",
            ]),
        ],
    },
    {
        "tag": "Skill custom",
        "headline": "Aturan bidang ditambahkan",
        "blocks": [
            ("code", ["SKILL.md", "Settings → Skills → Add Skill → Import Skills"]),
            ("b", [
                "Siapkan folder berisi SKILL.md, lalu impor folder atau zip",
                "Bisa juga minta asisten membuatnya lewat chat",
                "Isi: gaya sitasi, urutan bagian, frasa yang dihindari",
            ]),
        ],
    },
    {
        "tag": "Official vs Custom",
        "headline": "Resmi dan milik Anda",
        "blocks": [
            ("rows", [
                ("Official", "Tidak bisa diedit · ikut diperbarui bersama aplikasi"),
                ("Custom", "Bisa diubah · bertahan sampai Anda menghapusnya"),
            ]),
            ("p", "Pasang lewat Assistants → Default Configuration → Skills. Perubahan berlaku untuk percakapan baru."),
        ],
    },
    {
        "tag": "Empat lapisan",
        "headline": "Terpisah, tidak terkunci",
        "blocks": [
            ("rows", [
                ("Model AI", "Siapa yang menjawab pertanyaan"),
                ("Engine", "Program yang menjalankan tugas"),
                ("Skill", "Cara kerja yang diajarkan"),
                ("Asisten", "Peran yang menggabungkan semuanya"),
            ]),
        ],
    },
    {
        "tag": "Untuk kampus",
        "headline": "Akses AI tidak seragam",
        "blocks": [
            ("b", [
                "Ada yang punya akun ChatGPT, Claude, Gemini, atau layanan kampus",
                "Prosedur kerja dan skill tetap sama walau layanan AI-nya berbeda",
                "Satu asisten lintas model — tidak terikat satu vendor",
            ]),
        ],
    },
    {
        "tag": "Catatan",
        "headline": "Bukan berarti semua sama",
        "blocks": [
            ("b", [
                "Model berbeda dalam kualitas, kecepatan, biaya, dan kuota",
                "Yang sama: tempat kerja, skill, dan cara Anda bekerja",
                "Coba model lain untuk tugas yang sama, lalu bandingkan hasilnya",
            ]),
        ],
    },
    {
        "tag": "Akun Anda",
        "headline": "Akun AI tetap milik Anda",
        "blocks": [
            ("b", [
                "Kunci API di Settings → Model, atau akun program CLI yang sudah login",
                "Dipakai sesuai ketentuan layanan masing-masing",
                "Aplikasi menghubungkan dan memakainya di percakapan",
            ]),
        ],
    },
    {
        "tag": "Cek cepat",
        "headline": "Bidang bebas, model bebas",
        "blocks": [
            ("b", [
                "Mau ganti AI? Atur Engine dan Model → mulai percakapan baru",
                "Ingin cara kerja konsisten? Biarkan skill menjaga prosedurnya",
                "Butuh aturan khas bidang? Buat skill custom",
                "Ingin menguji dua model? Gunakan skill yang sama",
            ]),
        ],
    },
    {
        "tag": "Intinya",
        "headline": "Untuk bidang apa pun",
        "cta": True,
        "blocks": [
            ("p", "Open Lecturer menyiapkan ruang kerja dan prosedur yang bisa diperiksa. Anda bebas memilih AI sesuai akun dan bidang Anda."),
            ("p", "Selama pekerjaan bisa dijelaskan, diuji, dan diperiksa, di situlah bantuannya berguna."),
        ],
    },
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for i, spec in enumerate(CARDS, start=1):
        img = card(spec, i, len(CARDS))
        path = OUT / f"agnostic-thread-{i:02d}.jpg"
        img.save(path, "JPEG", quality=92, optimize=True, progressive=True)
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()

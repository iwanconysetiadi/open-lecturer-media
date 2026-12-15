#!/usr/bin/env python
"""
Visual thread 'Panduan Provider' Open Lecturer: 18 kartu 1080x1350.
Gaya keempat: biru muda ber-grid, label langkah, blok perintah.
Basis tetap: logo, Inter, biru #1B5FF5, openlecturer.site.
Butuh Pillow:  python -m pip install pillow
Jalankan:      python scripts/buat-visual-provider.py
Keluaran:      media/provider-thread-01.jpg ... -18.jpg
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
    spaced(d, (M + 2, 152), "PANDUAN PROVIDER", font(F_BOLD, 20), BLUE, 3.2)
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
        "headline": "Dua cara menyambungkan AI",
        "blocks": [
            ("pills", [("CARA 1", "Kunci API"), ("CARA 2", "Program CLI")]),
            ("p", "Dua-duanya resmi. Pilih sesuai akun atau langganan yang sudah Anda punya."),
        ],
    },
    {
        "tag": "Istilah",
        "headline": "Empat istilah, satu gambar",
        "blocks": [
            ("rows", [
                ("Asisten", "Staf dengan tugas tertentu: Nora, Kira, dan lainnya"),
                ("Engine", "Yang menjalankan tugas: staf bawaan aplikasi atau program tambahan"),
                ("Provider", "Layanan yang memberi akses AI: OpenAI, Anthropic, Google"),
                ("Model", "AI-nya sendiri: GPT, Claude, Gemini"),
            ]),
        ],
    },
    {
        "tag": "Cara 1 · Kunci API",
        "headline": "Tanpa pasang apa-apa",
        "blocks": [
            ("b", [
                "Tidak perlu program tambahan",
                "Semua 20 asisten bawaan sudah siap memakai cara ini",
                "Cocok: bayar sesuai pemakaian atau memakai gateway kampus",
                "Semua diatur di Settings → Model",
            ]),
        ],
    },
    {
        "tag": "Cara 2 · Program CLI",
        "headline": "Pakai akun / langganan",
        "blocks": [
            ("p", "CLI = program tambahan yang dijalankan dengan mengetik perintah di terminal."),
            ("b", [
                "OpenCode · Antigravity · Claude Code · Codex CLI · Gemini CLI",
                "Login dengan akun yang sudah ada: ChatGPT, Claude, Google, OpenCode",
            ]),
        ],
    },
    {
        "tag": "Ingat",
        "headline": "Dua tempat, tidak saling isi",
        "blocks": [
            ("rows", [
                ("Settings → Model", "Tempat kunci API"),
                ("Program CLI", "Tempat akun dan login CLI"),
            ]),
            ("b", ["Model tak muncul? Tanyakan dulu: Anda menambahkannya di tempat yang mana?"]),
        ],
    },
    {
        "tag": "Cara 1 · Langkah 1",
        "headline": "Tambah layanan",
        "blocks": [
            ("b", [
                "Settings → Model, lalu Add Model → Add manually",
                "Pilih layanan: OpenAI, Anthropic, Gemini, OpenCode Go, OpenRouter, DeepSeek",
                "Tidak ada di daftar? Pilih Custom (layanan kompatibel)",
            ]),
            ("p", "Alamat layanan sudah terisi otomatis — biarkan. Tombol reset mengembalikannya."),
        ],
    },
    {
        "tag": "Cara 1 · Langkah 2",
        "headline": "Tempel kunci, pilih model",
        "blocks": [
            ("b", [
                "Tempel kunci API dari halaman akun layanan — perlakukan seperti kata sandi",
                "Beberapa kunci cadangan: satu per baris atau dipisah koma",
                "Klik ikon pencarian untuk daftar model, atau ketik nama model dari panduan layanan",
            ]),
            ("p", "Simpan."),
        ],
    },
    {
        "tag": "Cara 1 · Langkah 3",
        "headline": "Nyalakan dan uji",
        "blocks": [
            ("b", [
                "Switch provider menyalakan semua model; buka provider untuk memilih sebagian",
                "Klik health check — titik menunjukkan hasil dan kecepatan",
                "Assistants → Default Configuration → Model",
                "Model harus aktif dan dipilih di asisten agar bisa dipakai",
            ]),
        ],
    },
    {
        "tag": "Cara 1 · Masalah",
        "headline": "Kalau ada kendala",
        "blocks": [
            ("b", [
                "Kuota habis? Pilih model cadangan; pekerjaan tidak hilang",
                "Error 404 atau jawaban aneh? Periksa alamat layanan dan jenis API",
                "Health check gagal? Cek kunci, alamat, dan nama model",
            ]),
            ("p", "Jangan bagikan kunci API ke percakapan, tangkapan layar, atau bahan ajar."),
        ],
    },
    {
        "tag": "Cara 2 · Langkah 1",
        "headline": "Pasang programnya",
        "blocks": [
            ("code", ["opencode --version"]),
            ("b", [
                "Unduh dari situs resmi, pasang, lalu buka terminal baru",
                "Nomor versi muncul = program dikenali komputer",
                "Login di program itu (akun atau kunci API), lalu buka ulang Open Lecturer",
            ]),
        ],
    },
    {
        "tag": "Cara 2 · Langkah 2",
        "headline": "Periksa di Settings → Agents",
        "size": 74,
        "blocks": [
            ("p", "Klik Test Connection pada kartu program Anda."),
            ("rows", [
                ("Online", "Tersambung — belum tentu sudah login"),
                ("Needs Sign-in", "Login dulu lewat programnya"),
                ("Offline", "Gagal tersambung: cek login, internet, proxy"),
                ("Missing", "Tak ditemukan — pasang atau tunjuk lokasi di Configure"),
                ("Unchecked", "Belum diuji"),
            ]),
        ],
    },
    {
        "tag": "Cara 2 · Langkah 3",
        "headline": "Pilih di asisten",
        "blocks": [
            ("b", [
                "Assistants → duplikasi asisten resmi, mis. “Kira — Latihan”",
                "Pilih Engine sesuai program CLI — daftar model ikut program itu",
                "Atur model di Default Configuration, simpan, pastikan Enabled",
                "Mulai percakapan baru; percakapan lama tetap memakai pengaturan lama",
            ]),
        ],
    },
    {
        "tag": "Engine · OpenCode",
        "headline": "OpenCode",
        "blocks": [
            ("code", ["opencode", "/connect", "/models"]),
            ("b", [
                "Jalankan opencode di terminal",
                "Di dalam OpenCode (bukan PowerShell): /connect untuk akun, mis. OpenCode Go",
                "/models untuk memilih model — lalu kirim satu pesan uji",
                "Di Open Lecturer: Engine OpenCode, lalu pilih model yang sama",
            ]),
        ],
    },
    {
        "tag": "Engine · OpenCode Go",
        "headline": "Satu layanan, dua pintu",
        "blocks": [
            ("rows", [
                ("Lewat program", "/connect di OpenCode, lalu /models"),
                ("Lewat kunci API", "Settings → Model → preset OpenCode Go; alamat sudah terisi, tempel kunci"),
            ]),
            ("p", "Pilih salah satu — keduanya tidak saling tersambung."),
            ("p", "OpenCode gratis. OpenCode Go berlangganan opsional dengan batas pemakaian."),
        ],
    },
    {
        "tag": "Engine · Antigravity",
        "headline": "Antigravity (agy)",
        "blocks": [
            ("code", ["agy models"]),
            ("b", [
                "Program CLI: agy, dari Google — pasang lalu login akun Google di dalamnya",
                "Settings → Agents → Test Connection",
                "Pilih Engine Antigravity dan model yang terdeteksi",
                "Mode: Default, Accept Edits, Plan, Full Auto (menjalankan perintah tanpa bertanya — pakai sadar)",
            ]),
        ],
    },
    {
        "tag": "Engine · Claude Code",
        "headline": "Claude Code",
        "blocks": [
            ("b", [
                "Program: claude — pasang, lalu login akun Claude",
                "Atau pakai kunci API Anthropic lewat Configure",
                "Settings → Agents → Test Connection",
                "Di asisten: Engine Claude Code, pilih model dari daftar",
                "Skill .claude/skills · bisa dipakai untuk kerja tim",
            ]),
        ],
    },
    {
        "tag": "Engine · Codex CLI",
        "headline": "GPT lewat Codex CLI",
        "blocks": [
            ("b", [
                "Program: codex — login akun ChatGPT atau kunci API OpenAI",
                "Ketersediaan model GPT mengikuti paket akun Anda",
                "Settings → Agents → Test Connection",
                "Engine Codex CLI → pilih model GPT",
                "Gemini CLI (perintah gemini) bekerja dengan pola yang sama",
            ]),
        ],
    },
    {
        "tag": "Ringkasan",
        "headline": "Cek cepat",
        "cta": True,
        "blocks": [
            ("p", "Cara 1 — Settings → Model → kunci → model → asisten"),
            ("p", "Cara 2 — pasang → login → Settings → Agents → Engine & model"),
            ("b", [
                "Tombol kirim mati → belum ada model aktif",
                "Model tak muncul → salah tempat menambahkannya",
                "Error 404 → alamat atau jenis API keliru",
                "Health check gagal → kunci, alamat, nama model",
            ]),
            ("p", "Uji dulu dengan satu percakapan kecil."),
        ],
    },
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for i, spec in enumerate(CARDS, start=1):
        img = card(spec, i, len(CARDS))
        path = OUT / f"provider-thread-{i:02d}.jpg"
        img.save(path, "JPEG", quality=92, optimize=True, progressive=True)
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()

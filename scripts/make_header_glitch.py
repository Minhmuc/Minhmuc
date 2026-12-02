"""Sinh assets/header-glitch.svg: hiệu ứng glitch kiểu Baffle.js cho dòng chữ đầu README.

GitHub không chạy JavaScript, nên mỗi khung hình của Baffle được dựng sẵn thành
một <text> và bật/tắt bằng SMIL (calcMode="discrete"). Font Fira Code được nhúng
base64 (chỉ gồm các ký tự cần dùng) để hiển thị đúng trong thẻ <img>.

Chạy lại sau khi sửa LINES:  python scripts/make_header_glitch.py
"""

import base64
import html
import random
import re
import urllib.parse
import urllib.request
from pathlib import Path

# ---- Nội dung và style (giữ như readme-typing-svg cũ) ----
LINES = [
    "Hey 👋 Welcome to my Profile!",
    "Full Stack Developer 💻",
    "AI Engineer 🤖",
    "Anonymous Mewing 🥸🗿",
    "Always Learning New Things 🚀",
]
WIDTH, HEIGHT = 940, 50
FONT_SIZE = 32
COLOR = "#A9FEF7"

# ---- Tham số hiệu ứng (mô phỏng baffle.js: speed 50ms, reveal ngẫu nhiên) ----
CHARS = "█▓▒░█▓▒░█▓▒░<>/"  # bộ ký tự xáo kiểu Baffle
STEP = 0.06       # giây mỗi khung hình
SCRAMBLE_IN = 6   # số khung xáo toàn bộ trước khi hiện chữ
REVEAL = 22       # số khung hiện dần chữ thật
HOLD = 2.2        # giây đứng yên ở chữ sạch
SCRAMBLE_OUT = 9  # số khung xáo dần trước khi sang dòng mới
SEED = 7

OUT = Path(__file__).resolve().parent.parent / "assets" / "header-glitch.svg"


def fetch_font(text: str) -> str:
    """Lấy Fira Code woff2 chỉ chứa các ký tự trong `text` từ Google Fonts."""
    url = "https://fonts.googleapis.com/css2?family=Fira+Code&text=" + urllib.parse.quote(text)
    ua = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
    css = urllib.request.urlopen(urllib.request.Request(url, headers=ua)).read().decode()
    font_url = re.search(r"url\((https://[^)]+)\)", css).group(1)
    data = urllib.request.urlopen(urllib.request.Request(font_url, headers=ua)).read()
    return base64.b64encode(data).decode()


def frames_for(line: str, rng: random.Random):
    """Trả về danh sách (chuỗi, thời lượng) cho một dòng."""
    chars = list(line)
    idx = [i for i, c in enumerate(chars) if not c.isspace()]
    scramble = lambda keep: "".join(
        c if (i in keep or c.isspace()) else rng.choice(CHARS) for i, c in enumerate(chars)
    )
    out = []
    for _ in range(SCRAMBLE_IN):
        out.append((scramble(set()), STEP))
    order = idx[:]
    rng.shuffle(order)
    for k in range(1, REVEAL):
        out.append((scramble(set(order[: round(k / REVEAL * len(order))])), STEP))
    out.append((line, HOLD))
    order = idx[:]
    rng.shuffle(order)
    for k in range(1, SCRAMBLE_OUT + 1):
        hidden = set(order[: round(k / SCRAMBLE_OUT * len(order))])
        out.append((scramble(set(idx) - hidden), STEP))
    return out


def main():
    rng = random.Random(SEED)
    frames = [f for line in LINES for f in frames_for(line, rng)]
    total = sum(d for _, d in frames)

    glyphs = "".join(sorted(set("".join(LINES) + CHARS)))
    font_b64 = fetch_font(glyphs)

    parts, t = [], 0.0
    for text, dur in frames:
        a, b = t / total, (t + dur) / total
        if t == 0:
            vals, keys = "visible;hidden", f"0;{b:.5f}"
        elif t + dur >= total - 1e-9:
            vals, keys = "hidden;visible", f"0;{a:.5f}"
        else:
            vals, keys = "hidden;visible;hidden", f"0;{a:.5f};{b:.5f}"
        parts.append(
            f'<text x="50%" y="50%" visibility="hidden">{html.escape(text)}'
            f'<animate attributeName="visibility" values="{vals}" keyTimes="{keys}" '
            f'dur="{total:.2f}s" calcMode="discrete" repeatCount="indefinite"/></text>'
        )
        t += dur

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">
<title>{html.escape(" · ".join(LINES))}</title>
<style>
@font-face {{ font-family: "Fira Code Embed"; src: url(data:font/woff2;base64,{font_b64}) format("woff2"); }}
text {{ font-family: "Fira Code Embed", "Fira Code", monospace; font-size: {FONT_SIZE}px; fill: {COLOR};
  dominant-baseline: middle; text-anchor: middle; white-space: pre; }}
</style>
<g xml:space="preserve">
{chr(10).join(parts)}
</g>
</svg>
"""
    OUT.write_text(svg, encoding="utf-8", newline="\n")
    print(f"{OUT.name}: {len(frames)} khung, chu kỳ {total:.1f}s, {len(svg)//1024} KB")


if __name__ == "__main__":
    main()

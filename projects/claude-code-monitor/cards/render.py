"""인스타 카드뉴스 v3 렌더러 (1080x1350 JPEG) — Pillow만 쓴다(브라우저 불필요).

v3 문법 = 2026-11-30 사용자가 고른 "1·3번 감성 + 대학내일 카피"(6장).
  · 가짜 게시글 UI(아바타·핸들·댓글창·형광펜·스티커·테이프) 없음
  · 표지 = 풀블리드 사진 + 하단 그라데이션 + 작은 알약 칩 + 큰 흰 제목 2줄 + 상단 @earnretech
  · 본문 = 한 장에 한 가지. 화면 캡처는 위에 크게, 글자는 아래 / 사진은 풀블리드 + 스크림
  · 강조는 노랑 한 색만. 박스·화살표·말풍선 장식 없음
  · CTA = 풀블리드 배경 + 큰 흰 카피 + 저장/팔로우 유도
  · 상단 96px 검은 띠: 사진 위에 핸들·장번호가 얹히지 않게

실행:
  python projects/claude-code-monitor/cards/render.py [spec.json] [--out DIR]
  spec 생략 시 content/instagram/ 의 최신 *-instagram.json
  결과: out/01.jpg ~ out/06.jpg + out/card.json(검증된 스펙) + out/contact-sheet.jpg

이미지: cards/images.py가 공식 발표 og:image → Wikimedia(CC) → AI 생성 순으로 모은다.
  스펙의 media/cover.bg/cta.bg 는 파일 경로 문자열도 받는다(로컬 미리보기).
폰트: Noto Sans KR(OFL) 가변폰트. IG_FONT_PATH → cards/assets/ → 없으면 내려받아 캐시.
의존성: pillow, requests
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).parent
ROOT = HERE.parent.parent.parent
sys.path.insert(0, str(HERE.parent))
from cards import images, schema  # noqa: E402

W, H = 1080, 1350
MARGIN = 78

INK = (10, 11, 15)
YELLOW = (255, 208, 54)
SOFT = (225, 229, 238)
MUTED = (158, 164, 178)
HANDLE = schema.HANDLE

HEAD_H = 96           # 상단 검은 띠(핸들·장번호가 사진 위에 얹히지 않게)
SHOT_H = 607          # 화면 캡처 높이(1080x607 = 16:9)
BODY_SIZE = 34
BODY_LH = 52
KICKER_SIZE = 27

ASSETS = HERE / "assets"
FONT_NAME = "NotoSansKR-VF.ttf"
FONT_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/notosanskr/NotoSansKR%5Bwght%5D.ttf"
_FONTS: dict[tuple[int, str], ImageFont.FreeTypeFont] = {}


# ---------------------------------------------------------------- 폰트
def font_file() -> Path:
    """폰트 경로. 없으면 OFL 폰트를 한 번만 내려받아 assets/에 캐시한다."""
    env = os.environ.get("IG_FONT_PATH")
    if env:
        return Path(env)
    path = ASSETS / FONT_NAME
    if path.exists() and path.stat().st_size > 1_000_000:
        return path
    ASSETS.mkdir(parents=True, exist_ok=True)
    import requests

    print(f"[render] 폰트 내려받기: {FONT_NAME} (OFL)", file=sys.stderr)
    r = requests.get(FONT_URL, timeout=120)
    r.raise_for_status()
    tmp = path.with_suffix(".part")
    tmp.write_bytes(r.content)
    tmp.replace(path)
    return path


def font(size: int, weight: str = "Bold") -> ImageFont.FreeTypeFont:
    key = (size, weight)
    if key not in _FONTS:
        f = ImageFont.truetype(str(font_file()), size)
        try:
            f.set_variation_by_name(weight)
        except Exception:  # 가변축이 없으면 기본 굵기로
            pass
        _FONTS[key] = f
    return _FONTS[key]


def is_emoji(ch: str) -> bool:
    o = ord(ch)
    return (0x1F300 <= o <= 0x1FAFF) or (0x2600 <= o <= 0x27BF) or (0x2B00 <= o <= 0x2BFF)


def char_width(d: ImageDraw.ImageDraw, ch: str, f: ImageFont.FreeTypeFont) -> float:
    return f.size * 1.05 if is_emoji(ch) else d.textlength(ch, font=f)


def accent_map(text: str, highlight: str) -> list[bool]:
    """글자별 강조 여부. highlight가 없으면 전부 False."""
    if not highlight or highlight not in text:
        return [False] * len(text)
    i = text.index(highlight)
    return [i <= n < i + len(highlight) for n in range(len(text))]


def wrap(d: ImageDraw.ImageDraw, text: str, f: ImageFont.FreeTypeFont, max_w: int,
         accent: list[bool] | None = None) -> list[list[tuple[str, bool]]]:
    """띄어쓰기 단위로 줄을 나눈다(한국어 단어 중간에서 끊기지 않게). '\\n'은 강제 줄바꿈."""
    flags = accent or [False] * len(text)
    lines: list[list[tuple[str, bool]]] = []
    cur: list[tuple[str, bool]] = []
    cur_w = 0.0
    for i, ch in enumerate(text):
        if ch == "\n":
            lines.append(cur)
            cur, cur_w = [], 0.0
            continue
        cw = char_width(d, ch, f)
        if cur and cur_w + cw > max_w:
            split = len(cur)
            while split > 0 and cur[split - 1][0] != " ":
                split -= 1
            if split == 0:  # 띄어쓰기 없는 긴 덩어리는 글자 단위로 자른다
                lines.append(cur)
                cur, cur_w = [(ch, flags[i])], cw
                continue
            lines.append(cur[:split])
            carry = [(c, a) for c, a in cur[split:] if c != " "]
            cur = carry
            cur_w = sum(char_width(d, c, f) for c, _ in carry)
            if cur_w + cw > max_w:
                lines.append(cur)
                cur, cur_w = [(ch, flags[i])], cw
                continue
        cur.append((ch, flags[i]))
        cur_w += cw
    if cur:
        lines.append(cur)
    return lines


def draw_acc(d: ImageDraw.ImageDraw, xy, chars, f, base=SOFT, acc=YELLOW) -> None:
    """[(글자, 강조여부)] 한 줄을 강조색 섞어 그린다."""
    x, y = xy
    seg, cur = "", base
    for ch, flag in chars:
        want = acc if flag else base
        if want != cur and seg:
            d.text((x, y), seg, font=f, fill=cur)
            x += d.textlength(seg, font=f)
            seg = ""
        cur = want
        seg += ch
    if seg:
        d.text((x, y), seg, font=f, fill=cur)


# ---------------------------------------------------------------- 배경·스크림
def flat_bg() -> Image.Image:
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(20 - 10 * t), int(22 - 11 * t), int(28 - 14 * t)))
    return img


def scrim(img: Image.Image, stops) -> Image.Image:
    """위→아래 그라데이션으로 어둡게. stops: [(y비율, 0~255), ...]"""
    mask = Image.new("L", (1, H), 0)
    px = mask.load()
    for y in range(H):
        t = y / H
        val = 0
        for i in range(len(stops) - 1):
            y0, a0 = stops[i]
            y1, a1 = stops[i + 1]
            if y0 <= t <= y1:
                val = int(a0 + (a1 - a0) * (t - y0) / max(y1 - y0, 1e-6))
                break
        px[0, y] = max(0, min(val, 255))
    mask = mask.resize((W, H))
    return Image.composite(Image.new("RGB", (W, H), (6, 7, 11)), img, mask)


def cover_fill(img: Image.Image) -> Image.Image:
    return ImageOps.fit(img.convert("RGB"), (W, H), Image.LANCZOS, centering=(0.5, 0.5))


def tracked(d, xy, text, f, fill, tracking=1.0) -> float:
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + tracking
    return x


def handle_row(d: ImageDraw.ImageDraw, idx: int | None = None, center: bool = False, y: int = 50) -> None:
    f = font(23, "Medium")
    tw = sum(d.textlength(c, font=f) + 1.4 for c in HANDLE) - 1.4
    x = (W - tw) / 2 if center else MARGIN
    tracked(d, (x, y), HANDLE, f, (232, 236, 245), 1.4)
    if idx is not None:
        label = f"{idx}/{TOTAL}"
        d.text((W - MARGIN - d.textlength(label, font=f), y), label, font=f, fill=(196, 202, 214))


def chip(img: Image.Image, d: ImageDraw.ImageDraw, xy, text: str, size: int = 24) -> tuple[int, int]:
    """작은 알약 칩 — 반투명 검정 + 얇은 흰 테두리 + 흰 글자."""
    f = font(size, "Bold")
    tw = d.textlength(text, font=f)
    pad_x, pad_y = 26, 13
    w, h = int(tw + pad_x * 2), size + pad_y * 2 + 8
    x, y = int(xy[0]), int(xy[1])
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(overlay).rounded_rectangle(
        (0, 0, w - 1, h - 1), radius=h // 2, fill=(8, 10, 14, 120), outline=(255, 255, 255, 235), width=2)
    img.paste(overlay, (x, y), overlay)
    bb = d.textbbox((0, 0), text, font=f)
    d.text((x + pad_x, y + (h - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=(255, 255, 255))
    return w, h


def fit_lines(d, text: str, max_lines: int, sizes, weight: str = "Black", limit: int | None = None):
    """text 안의 '\\n'은 강제 줄바꿈. max_lines·폭 안에 들어가는 가장 큰 크기."""
    limit = limit or (W - 2 * MARGIN - 8)
    f, lines = font(sizes[-1], weight), []
    for s in sizes:
        f = font(s, weight)
        lines = wrap(d, text, f, limit)
        widest = max(sum(d.textlength(c, font=f) for c, _ in line) for line in lines) if lines else 0
        if len(lines) <= max_lines and widest <= limit:
            return f, lines
    return f, lines


def line_h(f: ImageFont.FreeTypeFont, factor: float = 1.16) -> int:
    return int(f.size * factor)


# ---------------------------------------------------------------- 본문 텍스트 블록
def body_block(d, s: dict, top_limit: int, bottom: int = 118) -> dict:
    """kicker → 제목 → 본문을 아래에서부터 쌓는다. 넘치면 콘솔에 경고."""
    f_body = font(BODY_SIZE, "Medium")
    body_lines = wrap(d, s["body"], f_body, W - 2 * MARGIN,
                      accent_map(s["body"], s.get("body_highlight", "")))
    body_h = len(body_lines) * BODY_LH

    f_title, title_lines = fit_lines(d, s["headline"], 2, range(84, 52, -4))
    t_lh = line_h(f_title)
    title_h = len(title_lines) * t_lh

    f_k = font(KICKER_SIZE, "Bold")
    k_gap = 20
    title_gap = 30

    y_body = bottom and (H - bottom - body_h)
    y_title = y_body - title_gap - title_h
    y_kick = y_title - k_gap - f_k.size

    if y_kick < top_limit:
        print(f"  ! {s.get('kicker')}: 텍스트가 위로 넘침 (y={y_kick} < {top_limit})")

    d.rectangle((MARGIN, y_kick + 3, MARGIN + 6, y_kick + f_k.size - 2), fill=YELLOW)
    d.text((MARGIN + 18, y_kick - 2), s["kicker"], font=f_k, fill=YELLOW)

    y = y_title
    for line in title_lines:
        draw_acc(d, (MARGIN, y), line, f_title, base=(255, 255, 255))
        y += t_lh

    y = y_body
    for line in body_lines:
        draw_acc(d, (MARGIN, y), line, f_body, base=SOFT)
        y += BODY_LH

    print(f"  {s.get('kicker')}: 제목 {f_title.size}px·{len(title_lines)}줄, 본문 {len(body_lines)}줄")
    return {"title_size": f_title.size, "title_lines": len(title_lines),
            "body_lines": len(body_lines), "top": y_kick}


def source_note(d: ImageDraw.ImageDraw, text: str) -> None:
    if not text:
        return
    f = font(19, "Medium")
    d.text((W - MARGIN - d.textlength(text, font=f), H - 60), text, font=f, fill=(128, 134, 148))


# ---------------------------------------------------------------- 장별 렌더
TOTAL = 6  # main()이 스펙 장수에 맞춰 바꾼다


def cover(data: dict) -> Image.Image:
    cover_spec = data["cover"]
    img, _ = images.resolve(cover_spec.get("bg"), fallback_prompt=", ".join(cover_spec["title_lines"]))
    img = cover_fill(img)
    img = scrim(img, [(0, 120), (0.14, 34), (0.42, 0), (0.58, 55), (0.72, 140), (0.86, 205), (1, 230)])
    d = ImageDraw.Draw(img)
    handle_row(d, center=True)

    lines = cover_spec["title_lines"]
    f, title_lines = fit_lines(d, "\n".join(lines), 2, range(132, 88, -4), limit=W - 2 * MARGIN - 4)
    t_lh = line_h(f, 1.18)
    bottom = int(cover_spec.get("title_bottom", 1160))
    y0 = bottom - len(title_lines) * t_lh

    chip(img, d, (MARGIN, y0 - 92), cover_spec["chip"])

    y = y0
    for line in title_lines:
        draw_acc(d, (MARGIN, y), line, f, base=(255, 255, 255))
        y += t_lh
    return img


def paste_media(img: Image.Image, block: Image.Image, fade_bottom: int = 0) -> int:
    """상단 띠 아래에 미디어를 붙인다. fade_bottom만큼 아래쪽을 배경에 녹인다."""
    bw, bh = block.size
    if fade_bottom:
        mask = Image.new("L", (1, bh), 255)
        mpx = mask.load()
        start = bh - fade_bottom
        for y in range(bh):
            if y > start:
                mpx[0, y] = max(0, int(255 * (1 - (y - start) / fade_bottom) ** 1.2))
        img.paste(block, (0, HEAD_H), mask.resize((bw, bh)))
    else:
        img.paste(block, (0, HEAD_H))
    return HEAD_H + bh


def _media(s: dict) -> Image.Image:
    img, _ = images.resolve(s.get("media"), fallback_prompt=s.get("headline", ""))
    return img.convert("RGB")


def shot_slide(idx: int, s: dict) -> Image.Image:
    img = flat_bg()
    strip = ImageOps.fit(_media(s), (W, SHOT_H), Image.LANCZOS, centering=(0.5, 0.5))
    media_bottom = paste_media(img, strip)
    d = ImageDraw.Draw(img)
    handle_row(d, idx=idx)
    body_block(d, s, top_limit=media_bottom + 40)
    source_note(d, s.get("source", ""))
    return img


def bleed_slide(idx: int, s: dict) -> Image.Image:
    img = cover_fill(_media(s))
    img = scrim(img, [(0, 150), (0.10, 45), (0.34, 10), (0.50, 60), (0.66, 160), (0.82, 222), (1, 242)])
    d = ImageDraw.Draw(img)
    handle_row(d, idx=idx)
    body_block(d, s, top_limit=300)
    source_note(d, s.get("source", ""))
    return img


def shelf_slide(idx: int, s: dict) -> Image.Image:
    """세로로 긴 화면은 지정한 crop(책 줄)만 16:9 띠로 잘라 쓴다."""
    img = flat_bg()
    im = _media(s)
    box = s.get("crop")
    if box:
        im = im.crop(tuple(box))
    elif im.height > im.width * 1.2:  # crop 미지정: 위쪽 1/3부터 16:9 띠
        h = int(im.width * 9 / 16)
        top = min(int(im.height * 0.3), max(im.height - h, 0))
        im = im.crop((0, top, im.width, min(top + h, im.height)))
    strip = ImageOps.fit(im, (W, SHOT_H), Image.LANCZOS, centering=(0.5, 0.0))
    media_bottom = paste_media(img, strip, fade_bottom=150)

    d = ImageDraw.Draw(img)
    handle_row(d, idx=idx)
    body_block(d, s, top_limit=media_bottom + 10)
    source_note(d, s.get("source", ""))
    return img


def cta_slide(data: dict) -> Image.Image:
    cta = data["cta"]
    img, _ = images.resolve(cta.get("bg"), fallback_prompt=", ".join(cta["lines"]))
    img = cover_fill(img)
    img = scrim(img, [(0, 120), (0.20, 30), (0.46, 20), (0.62, 90), (0.76, 175), (1, 235)])
    d = ImageDraw.Draw(img)
    handle_row(d, idx=TOTAL)

    f, lines = fit_lines(d, "\n".join(cta["lines"]), 3, range(132, 84, -4))
    t_lh = line_h(f, 1.18)
    total = len(lines) * t_lh
    y0 = int(cta.get("title_bottom", 1096)) - total

    f_k = font(KICKER_SIZE, "Bold")
    d.rectangle((MARGIN, y0 - 66, MARGIN + 6, y0 - 66 + f_k.size), fill=YELLOW)
    d.text((MARGIN + 18, y0 - 70), cta["kicker"], font=f_k, fill=YELLOW)

    y = y0
    for line in lines:
        draw_acc(d, (MARGIN, y), line, f, base=(255, 255, 255))
        y += t_lh

    f_sub = font(31, "Medium")
    d.text((MARGIN, y0 + total + 34), cta["sub"], font=f_sub, fill=(236, 239, 246))
    f_foot = font(24, "Medium")
    d.text((MARGIN, y0 + total + 86), cta["foot"], font=f_foot, fill=(176, 182, 196))
    return img


# ---------------------------------------------------------------- 시트
def contact_sheet(paths: list[Path], out: Path) -> None:
    cw, ch, pad, gap = 356, 445, 24, 14
    rows = (len(paths) + 2) // 3
    sheet = Image.new("RGB", (pad * 2 + cw * 3 + gap * 2, pad * 2 + ch * rows + gap * (rows - 1)), (20, 20, 24))
    d = ImageDraw.Draw(sheet)
    for i, p in enumerate(paths):
        x = pad + (i % 3) * (cw + gap)
        y = pad + (i // 3) * (ch + gap)
        with Image.open(p) as im:
            sheet.paste(im.convert("RGB").resize((cw, ch), Image.LANCZOS), (x, y))
        d.rectangle((x, y, x + cw - 1, y + ch - 1), outline=(58, 60, 68), width=1)
        d.text((x + 10, y + 8), f"{i + 1}", font=font(24, "Black"), fill=(255, 255, 255),
               stroke_width=3, stroke_fill=(0, 0, 0))
    sheet.save(out, "JPEG", quality=90)


V3_LAYOUT = {"cover": cover, "cta": cta_slide, "shot": shot_slide, "shelf": shelf_slide, "bleed": bleed_slide}


def render(spec: dict, out_dir: Path) -> list[Path]:
    """검증된 스펙을 1080x1350 JPEG로. 파일 경로 목록을 돌려준다."""
    global TOTAL
    data, problems = schema.validate(spec)
    if problems:
        raise ValueError("카드 스펙이 규격에 맞지 않습니다: " + "; ".join(problems))
    TOTAL = len(data["slides"]) + 2

    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.jpg"):
        old.unlink()
    made: list[Path] = []

    def save(img: Image.Image, name: str) -> None:
        p = out_dir / name
        img.save(p, "JPEG", quality=92, optimize=True, progressive=True)
        made.append(p)

    save(cover(data), "01.jpg")
    for i, s in enumerate(data["slides"], start=2):
        save(V3_LAYOUT[s["mode"]](i, s), f"{i:02d}.jpg")
    save(cta_slide(data), f"{TOTAL:02d}.jpg")
    (out_dir / "card.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    contact_sheet(made, out_dir / "contact-sheet.jpg")
    return made


def latest_spec() -> Path:
    for d in (ROOT / "content" / "instagram", ROOT / "research" / "content"):
        cands = sorted(d.glob("*-instagram.json"), reverse=True)
        if cands:
            return cands[0]
    raise FileNotFoundError("카드 JSON이 없습니다 (content/instagram/*-instagram.json)")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("spec", nargs="?")
    ap.add_argument("--out", default=str(HERE / "out"))
    a = ap.parse_args(argv)
    spec_path = Path(a.spec) if a.spec else latest_spec()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    made = render(spec, Path(a.out))
    print(f"스펙: {spec_path}")
    for p in made:
        print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main())

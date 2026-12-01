"""인스타 카드뉴스 v3 JSON 스펙 검증 + Slack용 마크다운 변환.

v3 = 2026-11-30 사용자가 고른 "1·3번 감성 + 대학내일 카피" 문법(6장).
  · 표지 = 풀블리드 사진 + 작은 알약 칩 + 흰 제목 2줄 (노랑 강조 없음)
  · 본문 = 3~4장. 한 장에 한 가지. 화면 캡처(shot)·띠로 자른 세로 화면(shelf)·사진 풀블리드(bleed)
  · 노랑 한 색만: kicker 막대·kicker 글자·본문 강조어(body_highlight) 하나
  · 가짜 게시글 UI(아바타·핸들·댓글창)·스티커·테이프 없음
  · CTA = 풀블리드 배경 + 큰 흰 카피(최대 3줄) + 팔로우/저장 문구

스키마:
{
  "handle": "@earnretech",
  "cover": {"chip": "AI TOOLS", "title_lines": ["…", "…"],
            "bg": {"kind": "ai", "prompt": "…"}, "title_bottom": 1160(선택)},
  "slides": [
    {"mode": "shot|shelf|bleed", "kicker": "이게 뭐냐면", "headline": "…\\n…",
     "body": "3~4줄 대화체 설명", "body_highlight": "본문 안 구절(선택)",
     "media": {"kind": "official_og|repo_og|owner_avatar|readme_image|wikimedia|url|ai",
               "url"/"repo"/"prompt": "…"},
     "crop": [x0, y0, x1, y1](선택), "source": "출처: …"}
  ],
  "cta": {"kicker": "저장해 두세요", "lines": ["…", "…"], "sub": "…", "foot": "…",
          "bg": {"kind": "ai", "prompt": "…"}},
  "caption": "…", "hashtags": ["#…"]
}
media·bg는 파일 경로 문자열도 받는다(로컬 미리보기용).
말투: `~했다/…습니다` 보고서체는 문제로 돌려준다(0장 규칙, 2026-12-01 사용자 지적 "클로드 같다").
"""
from __future__ import annotations

import re

HANDLE = "@earnretech"
MIN_SLIDES, MAX_SLIDES = 3, 4
SLIDE_MODES = {"shot", "shelf", "bleed"}
COVER_LINE_COUNT = 2
MAX_COVER_LINE = 14
MAX_CHIP = 14
MAX_KICKER = 16
MAX_HEADLINE_LINE = 14
MAX_HEADLINE_LINES = 2
MIN_BODY, MAX_BODY = 45, 190
MAX_CTA_LINE = 14
MAX_CTA_SUB = 40
MAX_CTA_FOOT = 40
MAX_CAPTION = 400
MIN_TAGS, MAX_TAGS = 5, 10

IMAGE_KINDS = {"ai", "official_og", "repo_og", "owner_avatar", "readme_image", "wikimedia", "url"}
REPO_KINDS = {"repo_og", "owner_avatar", "readme_image"}
URL_KINDS = {"official_og", "url"}
REPO_RE = re.compile(r"^[\w.-]+/[\w.-]+$")

# 프롬프트(.claude/agents/content-instagram-writer.md 5장)와 같은 목록.
BANNED_PHRASES = ("혁신적인", "혁신", "놀라운", "주목할 만한", "주목된다", "획기적인", "압도적인",
                  "게임 체인저", "새로운 시대", "패러다임", "가능성을 열", "무조건", "역대급",
                  "완벽", "충격", "화제다", "눈길을 끈다", "시사하는 바가 크다", "라고 할 수 있다")
# 문장 끝이 '~다/…습니다'로 끝나면 보고서체. '였다면' 같은 조건형은 문장이 이어지므로 걸리지 않는다.
SENTENCE_SPLIT = re.compile(r"[.!?…\n]+")


def _s(d: dict, key: str, where: str, problems: list[str], required: bool = True) -> str:
    v = d.get(key)
    if v is None or (isinstance(v, str) and not v.strip()):
        if required:
            problems.append(f"{where}.{key}가 비었습니다")
        return ""
    if not isinstance(v, str):
        problems.append(f"{where}.{key}는 문자열이어야 합니다")
        return ""
    return v.strip()


def report_style_hits(text: str) -> list[str]:
    """문장 끝이 '~했다/…입니다'로 끝나는 구간. 대화체(~해요/~거든요)를 강제한다."""
    hits = []
    for seg in SENTENCE_SPLIT.split(text or ""):
        words = seg.strip().split()
        if not words:
            continue
        last = words[-1].strip("\"'”’)]}」』")
        if re.search(r"[가-힣](다|니다)$", last):
            hits.append(last)
    return hits


def _iter_spots(spec_like: dict):
    """말투·금지어 검사 대상 (라벨, 문자열) 목록."""
    cover = spec_like.get("cover") or {}
    if isinstance(cover, dict):
        yield "표지 제목", " ".join(cover.get("title_lines") or [])
        yield "표지 칩", cover.get("chip") or ""
    for i, s in enumerate(spec_like.get("slides") or [], start=2):
        if isinstance(s, dict):
            yield f"{i}장", f"{s.get('headline', '')} {s.get('body', '')} {s.get('kicker', '')}"
    cta = spec_like.get("cta") or {}
    if isinstance(cta, dict):
        yield "CTA", f"{' '.join(cta.get('lines') or [])} {cta.get('sub', '')} {cta.get('foot', '')}"


def _check_image(value, where: str, problems: list[str]) -> None:
    if isinstance(value, str):  # 로컬 파일 경로(미리보기) — 열 수 있는지는 렌더 때 확인
        if not value.strip():
            problems.append(f"{where}가 비었습니다")
        return
    if not isinstance(value, dict):
        problems.append(f"{where}는 이미지 스펙(객체) 또는 파일 경로여야 합니다")
        return
    kind = value.get("kind")
    if kind not in IMAGE_KINDS:
        problems.append(f"{where}.kind는 {sorted(IMAGE_KINDS)} 중 하나여야 합니다 (지금 {kind!r})")
        return
    if kind == "ai" and not str(value.get("prompt") or "").strip():
        problems.append(f"{where}.prompt가 필요합니다 (kind=ai)")
    if kind in REPO_KINDS and not REPO_RE.match(str(value.get("repo") or "")):
        problems.append(f"{where}.repo는 owner/name 형식이어야 합니다")
    if kind in URL_KINDS:
        url = str(value.get("url") or "")
        if not url.startswith("https://"):
            problems.append(f"{where}.url은 https:// 로 시작해야 합니다")
    if kind == "wikimedia" and not (value.get("url") or value.get("prompt")):
        problems.append(f"{where}: wikimedia는 url 또는 prompt(검색어)가 필요합니다")


def validate(spec) -> tuple[dict, list[str]]:
    """검증 + 정규화. (데이터, 문제 목록) — 문제가 비어야 렌더러에 넘긴다."""
    problems: list[str] = []
    if not isinstance(spec, dict):
        return {}, ["최상위가 JSON 객체가 아닙니다"]

    out: dict = {"handle": HANDLE}

    # ---- 표지
    cover = spec.get("cover")
    if not isinstance(cover, dict):
        problems.append("cover가 없습니다")
        cover = {}
    chip = _s(cover, "chip", "cover", problems)
    if chip and len(chip) > MAX_CHIP:
        problems.append(f"cover.chip이 {len(chip)}자입니다 ({MAX_CHIP}자 이내)")
    title_lines = cover.get("title_lines")
    if not isinstance(title_lines, list) or len(title_lines) != COVER_LINE_COUNT:
        problems.append(f"cover.title_lines는 정확히 {COVER_LINE_COUNT}줄이어야 합니다")
        title_lines = []
    for i, line in enumerate(title_lines, start=1):
        if not isinstance(line, str) or not line.strip():
            problems.append(f"cover.title_lines {i}번째 줄이 비었습니다")
        elif "\n" in line:
            problems.append(f"cover.title_lines {i}번째 줄에 줄바꿈이 있습니다")
        elif len(line.strip()) > MAX_COVER_LINE:
            problems.append(f"cover.title_lines {i}번째 줄이 {len(line.strip())}자입니다 ({MAX_COVER_LINE}자 이내)")
    out_cover = {"chip": chip, "title_lines": [str(x).strip() for x in title_lines]}
    if isinstance(cover.get("title_bottom"), int):
        out_cover["title_bottom"] = cover["title_bottom"]
    _check_image(cover.get("bg"), "cover.bg", problems)
    out_cover["bg"] = cover.get("bg")
    out["cover"] = out_cover

    # ---- 본문
    slides = spec.get("slides")
    if not isinstance(slides, list) or not MIN_SLIDES <= len(slides) <= MAX_SLIDES:
        problems.append(f"slides는 {MIN_SLIDES}~{MAX_SLIDES}장이어야 합니다 "
                        f"(지금 {len(slides) if isinstance(slides, list) else '없음'})")
        slides = []
    out_slides = []
    for i, s in enumerate(slides, start=2):
        if not isinstance(s, dict):
            problems.append(f"{i}장이 객체가 아닙니다")
            continue
        mode = s.get("mode")
        if mode not in SLIDE_MODES:
            problems.append(f"{i}장 mode는 {sorted(SLIDE_MODES)} 중 하나여야 합니다 (지금 {mode!r})")
        kicker = _s(s, "kicker", f"{i}장", problems)
        if len(kicker) > MAX_KICKER:
            problems.append(f"{i}장 kicker가 {len(kicker)}자입니다 ({MAX_KICKER}자 이내)")
        headline = _s(s, "headline", f"{i}장", problems)
        h_lines = headline.split("\n")
        if len(h_lines) > MAX_HEADLINE_LINES:
            problems.append(f"{i}장 headline은 {MAX_HEADLINE_LINES}줄까지입니다")
        for j, line in enumerate(h_lines, start=1):
            if len(line.strip()) > MAX_HEADLINE_LINE:
                problems.append(f"{i}장 headline {j}번째 줄이 {len(line.strip())}자입니다 ({MAX_HEADLINE_LINE}자 이내)")
        body = _s(s, "body", f"{i}장", problems)
        if body and not MIN_BODY <= len(body) <= MAX_BODY:
            problems.append(f"{i}장 body가 {len(body)}자입니다 (3~4줄, {MIN_BODY}~{MAX_BODY}자)")
        hl = _s(s, "body_highlight", f"{i}장", problems, required=False)
        if hl and hl not in body:
            problems.append(f"{i}장 body_highlight({hl!r})가 body 안에 없습니다")
        _check_image(s.get("media"), f"{i}장 media", problems)
        out_s = {"mode": mode, "kicker": kicker, "headline": headline, "body": body, "media": s.get("media")}
        if hl:
            out_s["body_highlight"] = hl
        crop = s.get("crop")
        if isinstance(crop, list) and len(crop) == 4 and all(isinstance(v, int) for v in crop):
            out_s["crop"] = crop
        elif crop is not None:
            problems.append(f"{i}장 crop은 [x0,y0,x1,y1] 정수 4개여야 합니다")
        out_s["source"] = _s(s, "source", f"{i}장", problems, required=False)
        out_slides.append(out_s)
    out["slides"] = out_slides

    # ---- CTA
    cta = spec.get("cta")
    if not isinstance(cta, dict):
        problems.append("cta가 없습니다")
        cta = {}
    lines = cta.get("lines")
    if not isinstance(lines, list) or not 1 <= len(lines) <= 3:
        problems.append("cta.lines는 1~3줄이어야 합니다")
        lines = []
    for i, line in enumerate(lines, start=1):
        if not isinstance(line, str) or not line.strip():
            problems.append(f"cta.lines {i}번째 줄이 비었습니다")
        elif len(line.strip()) > MAX_CTA_LINE:
            problems.append(f"cta.lines {i}번째 줄이 {len(line.strip())}자입니다 ({MAX_CTA_LINE}자 이내)")
    out_cta = {"kicker": _s(cta, "kicker", "cta", problems),
               "lines": [str(x).strip() for x in lines],
               "sub": _s(cta, "sub", "cta", problems),
               "foot": _s(cta, "foot", "cta", problems)}
    if len(out_cta["sub"]) > MAX_CTA_SUB:
        problems.append(f"cta.sub가 {len(out_cta['sub'])}자입니다 ({MAX_CTA_SUB}자 이내)")
    if len(out_cta["foot"]) > MAX_CTA_FOOT:
        problems.append(f"cta.foot가 {len(out_cta['foot'])}자입니다 ({MAX_CTA_FOOT}자 이내)")
    _check_image(cta.get("bg"), "cta.bg", problems)
    out_cta["bg"] = cta.get("bg")
    out["cta"] = out_cta

    # ---- 캡션·해시태그
    caption = _s(spec, "caption", "spec", problems)
    if len(caption) > MAX_CAPTION:
        problems.append(f"caption이 {len(caption)}자입니다 ({MAX_CAPTION}자 이내)")
    out["caption"] = caption
    tags = spec.get("hashtags")
    if not isinstance(tags, list) or not MIN_TAGS <= len(tags) <= MAX_TAGS or not all(
            isinstance(t, str) and t.strip() for t in tags):
        problems.append(f"hashtags는 {MIN_TAGS}~{MAX_TAGS}개 문자열 목록이어야 합니다")
        tags = []
    out["hashtags"] = [t.strip() if t.strip().startswith("#") else "#" + t.strip() for t in tags]

    # ---- 말투(보고서체) + 금지어
    for label, text in _iter_spots(spec):
        hits = report_style_hits(text)
        if hits:
            problems.append(f"{label} 말투: '{hits[0]}' 같은 보고서체 — '~해요/~거든요'로 바꿔 주세요")
    joined = " ".join(t for _, t in _iter_spots(spec)) + " " + caption
    banned = [w for w in BANNED_PHRASES if w in joined]
    if banned:
        problems.append("금지어: " + ", ".join(banned))
    return out, problems


def full_caption(spec: dict, limit: int = 2200) -> str:
    return (str(spec.get("caption", "")).strip() + "\n\n" + " ".join(spec.get("hashtags", [])))[:limit]


def to_markdown(spec: dict) -> str:
    """Slack 스레드·사람 검수용 카드뉴스 대본."""
    cover = spec.get("cover") or {}
    slides = spec.get("slides") or []
    total = len(slides) + 2
    lines = ["# 인스타 카드뉴스 (v3 · 6장)",
             f"- 표지 칩: {cover.get('chip', '-')}",
             f"- 표지 제목: **{' / '.join(cover.get('title_lines') or [])}**"]
    for i, s in enumerate(slides, start=2):
        hl = f" (강조: {s['body_highlight']})" if s.get("body_highlight") else ""
        lines += ["", f"## {i}/{total} [{s.get('mode')}] {s.get('kicker', '')}",
                  f"**{s.get('headline', '')}**{hl}", s.get("body", "")]
        if s.get("source"):
            lines.append(f"_{s['source']}_")
    cta = spec.get("cta") or {}
    lines += ["", f"## {total}/{total} CTA", f"**{' / '.join(cta.get('lines') or [])}**",
              cta.get("sub", ""), cta.get("foot", ""),
              "", "## 캡션", spec.get("caption", ""), "", " ".join(spec.get("hashtags", []))]
    return "\n".join(lines) + "\n"

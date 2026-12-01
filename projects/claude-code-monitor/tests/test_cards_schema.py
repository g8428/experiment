"""v3 카드뉴스 스펙 검증 테스트 (네트워크 없음).

검사하는 것: ① 승인된 v3 샘플(2026-11-30 Papermorph)이 그대로 통과하는지
② 표지 2줄·본문 길이·강조어 위치 같은 v3 문법을 막는지
③ '~했다/…습니다' 보고서체를 잡고 '였다면' 같은 조건형은 통과시키는지
④ 금지어·이미지 스펙·해시태그 검증 ⑤ Slack용 마크다운이 6장 구조로 나오는지.

실행: python3 -m pytest projects/claude-code-monitor/tests -q
"""
from __future__ import annotations

import copy

import pytest

from cards import schema

GOOD = {
    "handle": "@earnretech",
    "cover": {"chip": "AI TOOLS",
              "title_lines": ["PDF 넣었더니", "선생님이 생겼어요"],
              "bg": {"kind": "ai", "prompt": "책상 위 교재가 빛나는 장면"}},
    "slides": [
        {"mode": "shot", "kicker": "이게 뭐냐면", "headline": "읽기만 하던 PDF가\n수업을 해줌",
         "body": "교재 PDF를 넣으면 장면이 움직이고 목소리로 설명해 주는 웹페이지가 나와요. 수식과 그림이 한 단계씩 바뀌고, "
                 "장 끝엔 채점되는 연습문제까지 붙어요. 완성본은 서버도 회원가입도 필요 없는 폴더 하나라서, 올려 두고 주소만 공유하면 돼요.",
         "body_highlight": "주소만 공유",
         "media": {"kind": "official_og", "url": "https://example.com/papermorph"},
         "source": "출처: Papermorph 공식 예시"},
        {"mode": "shelf", "kicker": "어떻게 시작해요", "headline": "준비물은 PDF 하나",
         "body": "컴퓨터에 uv, ffmpeg 같은 프로그램을 깔고 명령 한 줄로 Papermorph를 붙여요. 작업 폴더에서 /papermorph를 치면 "
                 "책 종류를 살펴보고 첫 장을 추천해 줘요. 처음엔 검은 터미널 창 봐야 해서 살짝 쫄리지만요.",
         "media": {"kind": "repo_og", "repo": "DozenTwelve/Papermorph"},
         "source": "출처: Papermorph 공식 사이트"},
        {"mode": "bleed", "kicker": "현실 체크", "headline": "공짜인데,\n다 공짜는 아님",
         "body": "프로그램과 낭독 음성은 무료예요. 일부 목소리와 그림만 유료 서비스 키가 필요하고요. 참고로 그림 많은 물리 단원 하나 "
                 "만들면 모델 사용료가 10~18달러 — 치킨 한 마리 값이에요.",
         "media": {"kind": "ai", "prompt": "밤에 혼자 공부하는 책상"},
         "source": "출처: Papermorph README"},
    ],
    "cta": {"kicker": "저장해 두세요", "lines": ["매주 AI 도구", "한 장씩", "정리해요"],
            "sub": "팔로우하면 매주 한 장씩 올라와요",
            "foot": "필요할 때 다시 꺼내 보기 좋게 모아 둘게요",
            "bg": {"kind": "ai", "prompt": "노란 조명 아래 노트"}},
    "caption": "교재 PDF를 넣으면 장면이 움직이는 웹 교재가 나와요. 무료로 공개된 Papermorph인데, 일부 목소리·그림만 유료 키가 필요해요. "
               "출처: https://github.com/DozenTwelve/Papermorph",
    "hashtags": ["#AI뉴스", "#AI활용", "#Papermorph", "#AI교육", "#업무자동화", "#직장인꿀팁"],
}


def mutate(**changes) -> dict:
    """최상위 키만 바꾼 사본."""
    s = copy.deepcopy(GOOD)
    s.update(changes)
    return s


def mutate_slide(**changes) -> dict:
    s = copy.deepcopy(GOOD)
    s["slides"][0] = {**s["slides"][0], **changes}
    return s


# ---------------------------------------------------------------- 통과
def test_good_spec_passes():
    data, problems = schema.validate(GOOD)
    assert problems == []
    assert data["handle"] == schema.HANDLE
    assert data["cover"]["title_lines"] == ["PDF 넣었더니", "선생님이 생겼어요"]
    assert len(data["slides"]) == 3


def test_conditional_endings_pass():
    """'였다면', '거든요'처럼 문장이 끝나지 않는 형태는 통과해야 한다."""
    assert schema.report_style_hits("매출이 늘었다면 이야기가 달라져요. 지금은 초기 단계거든요.") == []


# ---------------------------------------------------------------- 표지
def test_cover_needs_two_lines():
    s = copy.deepcopy(GOOD)
    s["cover"]["title_lines"] = ["PDF 넣었더니"]
    _, problems = schema.validate(s)
    assert any("title_lines" in p and "2줄" in p for p in problems)


def test_cover_line_too_long():
    s = copy.deepcopy(GOOD)
    s["cover"]["title_lines"] = ["PDF 넣었더니 선생님이 생겼어요", "두 번째 줄"]
    _, problems = schema.validate(s)
    assert any("title_lines 1" in p for p in problems)


def test_chip_required_and_short():
    s = copy.deepcopy(GOOD)
    s["cover"]["chip"] = "AI TOOLS · PRODUCTIVITY"
    _, problems = schema.validate(s)
    assert any("chip" in p for p in problems)


# ---------------------------------------------------------------- 본문
def test_slide_count_bounds():
    s = copy.deepcopy(GOOD)
    s["slides"] = s["slides"] * 2  # 6장 → 3~4장 아님
    _, problems = schema.validate(s)
    assert any("slides는" in p for p in problems)


def test_bad_mode():
    _, problems = schema.validate(mutate_slide(mode="photo"))
    assert any("mode" in p for p in problems)


def test_body_too_short():
    _, problems = schema.validate(mutate_slide(body="PDF를 넣으면 웹 교재가 나와요."))
    assert any("body" in p for p in problems)


def test_body_too_long():
    _, problems = schema.validate(mutate_slide(body=GOOD["slides"][0]["body"] * 2))
    assert any("body" in p for p in problems)


def test_highlight_must_be_in_body():
    _, problems = schema.validate(mutate_slide(body_highlight="없는 구절"))
    assert any("body_highlight" in p for p in problems)


def test_headline_line_too_long():
    _, problems = schema.validate(mutate_slide(headline="아주아주아주아주긴헤드라인한줄"))
    assert any("headline 1" in p for p in problems)


# ---------------------------------------------------------------- 말투·금지어
def test_report_style_hits_sentence_end():
    assert schema.report_style_hits("OpenAI가 전용 AI 없이 단백질을 설계했다.") == ["설계했다"]
    assert schema.report_style_hits("실험실에서 35개가 표적에 결합했습니다.") == ["결합했습니다"]


def test_report_style_in_body_flagged():
    _, problems = schema.validate(mutate_slide(body="OpenAI가 11월 24일 전용 AI 없이 단백질을 설계했다. 실험실에서 35개가 표적에 결합했고 "
                                                "5개 표적 모두 성공했다. 아직 초기 연구라는 점은 분명하다."))
    assert any("말투" in p for p in problems)


def test_report_style_in_cover_title_flagged():
    s = copy.deepcopy(GOOD)
    s["cover"]["title_lines"] = ["PDF 넣었더니", "수업이 나왔다"]
    _, problems = schema.validate(s)
    assert any("표지 제목" in p and "말투" in p for p in problems)


def test_banned_phrase():
    _, problems = schema.validate(mutate(caption="정말 혁신적인 발표예요."))
    assert any("금지어" in p and "혁신" in p for p in problems)


# ---------------------------------------------------------------- 이미지·해시태그·캡션
def test_media_url_must_be_https():
    _, problems = schema.validate(mutate_slide(media={"kind": "official_og", "url": "http://example.com"}))
    assert any("https" in p for p in problems)


def test_media_kind_unknown():
    _, problems = schema.validate(mutate_slide(media={"kind": "screenshot", "url": "https://example.com"}))
    assert any("kind" in p for p in problems)


def test_media_path_string_allowed():
    _, problems = schema.validate(mutate_slide(media="instagram-cardnews-preview/x.jpg"))
    assert problems == []


def test_ai_image_needs_prompt():
    s = copy.deepcopy(GOOD)
    s["cover"]["bg"] = {"kind": "ai"}
    _, problems = schema.validate(s)
    assert any("prompt" in p for p in problems)


def test_hashtags_need_hash_and_count():
    _, problems = schema.validate(mutate(hashtags=["AI뉴스"]))
    assert any("hashtags" in p for p in problems)


def test_caption_too_long():
    _, problems = schema.validate(mutate(caption="가" * 500))
    assert any("caption" in p for p in problems)


# ---------------------------------------------------------------- Slack용 마크다운
def test_markdown_has_all_slides():
    data, _ = schema.validate(GOOD)
    md = schema.to_markdown(data)
    for i in range(2, 6):
        assert f"## {i}/5" in md
    assert "## 캡션" in md and "#AI뉴스" in md
    assert "PDF 넣었더니 / 선생님이 생겼어요" in md


def test_full_caption_appends_hashtags():
    data, _ = schema.validate(GOOD)
    text = schema.full_caption(data)
    assert text.startswith("교재 PDF") and "#Papermorph" in text


@pytest.mark.parametrize("bad", [[], "문자열", None])
def test_non_object_spec(bad):
    data, problems = schema.validate(bad)
    assert data == {} and problems

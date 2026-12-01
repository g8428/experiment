"""generate_content.py의 인스타 카드뉴스(v3 JSON) 경로 테스트 — API 없이 가짜 클라이언트로.

검사하는 것: ① JSON 추출(코드펜스·앞뒤 설명 허용) ② 규격 위반 시 1회 교정 요청 후 저장
③ 두 번 다 위반이면 저장하지 않고 instagram_error만 남김 ④ 블로그가 SKIP이어도 인스타는 계속
⑤ research/content/{날짜}-instagram.json 과 content/instagram/{날짜}-instagram.md를 함께 남김.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

gc = pytest.importorskip("generate_content")

GOOD = {
    "cover": {"chip": "AI NEWS", "title_lines": ["AI가 책을 읽고", "수업을 만들어요"],
              "bg": {"kind": "ai", "prompt": "책상 위 노트북"}},
    "slides": [
        {"mode": "shot", "kicker": "무슨 일이야", "headline": "PDF가 수업이 됨",
         "body": "교재 PDF를 넣으면 장면이 움직이는 웹 교재가 나와요. 장 끝엔 채점되는 연습문제까지 붙고요. "
                 "완성본은 폴더 하나라서 주소만 공유하면 돼요.",
         "body_highlight": "주소만 공유", "media": {"kind": "repo_og", "repo": "DozenTwelve/Papermorph"},
         "source": "출처: Papermorph"},
        {"mode": "bleed", "kicker": "현실 체크", "headline": "공짜인데,\n다 공짜는 아님",
         "body": "프로그램과 음성은 무료예요. 그림 많은 단원 하나에 모델 사용료가 10~18달러 정도 들고요. "
                 "치킨 한 마리 값이에요.",
         "media": {"kind": "ai", "prompt": "밤에 공부하는 책상"}, "source": "출처: README"},
        {"mode": "shot", "kicker": "어디에 써요", "headline": "설명서도 수업이 됨",
         "body": "마케터는 제품 설명서를 짧은 영상 수업으로 바꿀 수 있어요. 자영업자는 신입 매뉴얼을 영상으로 만들면 되고요. "
                 "직장인은 보고서를 움직이는 설명 페이지로 만들면 돼요.",
         "media": {"kind": "official_og", "url": "https://example.com/post"}, "source": "출처: 예시"},
    ],
    "cta": {"kicker": "저장해 두세요", "lines": ["매주 AI 도구", "한 장씩", "정리해요"],
            "sub": "팔로우하면 매주 한 장씩 올라와요", "foot": "필요할 때 다시 꺼내 보기 좋게 모아 둘게요",
            "bg": {"kind": "ai", "prompt": "노란 조명"}},
    "caption": "PDF를 넣으면 움직이는 웹 교재가 나와요. 출처: https://example.com",
    "hashtags": ["#AI뉴스", "#AI활용", "#Papermorph", "#AI교육", "#업무자동화"],
}

BLOG_OK = """---
title: "테스트 글"
slug: test-post
date: 2026-12-01
---

본문. 출처: https://example.com/post
"""


def fenced(data: dict) -> str:
    return "```json\n" + json.dumps(data, ensure_ascii=False) + "\n```"


@pytest.fixture
def dirs(tmp_path, monkeypatch):
    content = tmp_path / "content"
    research = tmp_path / "research"
    research.mkdir()
    monkeypatch.setattr(gc, "ROOT", tmp_path)
    monkeypatch.setattr(gc, "CONTENT_DIR", content)
    monkeypatch.setattr(gc, "BLOG_DIR", content / "blog")
    monkeypatch.setattr(gc, "INSTAGRAM_DIR", content / "instagram")
    monkeypatch.setattr(gc, "RESEARCH_DIR", research)
    monkeypatch.setattr(gc, "RESEARCH_CONTENT_DIR", research / "content")
    (research / "ai-news-2026-12-01.md").write_text("# AI 뉴스\n## 소식\n- 링크: https://example.com/post\n",
                                                    encoding="utf-8")
    (research / "claude-code-trends-2026-12-01.md").write_text("리포트", encoding="utf-8")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")  # 클라이언트 생성만 통과(네트워크 호출은 대체)
    monkeypatch.setattr(gc, "agent_prompt", lambda name: f"프롬프트:{name}")
    return tmp_path


# ---------------------------------------------------------------- 순수 함수
def test_parse_json_text_tolerates_fence_and_chatter():
    assert gc.parse_json_text("네.\n" + fenced(GOOD) + "\n확인하세요.")["cover"]["chip"] == "AI NEWS"
    with pytest.raises(ValueError):
        gc.parse_json_text("SKIP: 사유")


def test_instagram_spec_returns_problems_for_broken_json():
    data, problems = gc._instagram_spec("JSON 아님")
    assert data == {} and problems and "파싱" in problems[0]


# ---------------------------------------------------------------- run 경로
def test_run_saves_json_and_md_when_good(dirs, monkeypatch):
    monkeypatch.setattr(gc, "generate_blog_post", lambda c, s, u: BLOG_OK)
    monkeypatch.setattr(gc, "generate_instagram_post", lambda c, s, u: fenced(GOOD))

    result = gc.run({"top": [{"title": "소식", "url": "https://example.com/post", "major": True}]},
                    dirs / "research" / "claude-code-trends-2026-12-01.md", "2026-12-01", [])

    json_path = dirs / "research" / "content" / "2026-12-01-instagram.json"
    md_path = dirs / "content" / "instagram" / "2026-12-01-instagram.md"
    assert json_path.exists() and md_path.exists()
    assert json.loads(json_path.read_text(encoding="utf-8"))["cover"]["title_lines"][0] == "AI가 책을 읽고"
    assert "## 2/5" in md_path.read_text(encoding="utf-8")
    assert result["instagram_json"].endswith("2026-12-01-instagram.json")
    assert result.get("instagram_error") is None


def test_run_repairs_once_then_saves(dirs, monkeypatch):
    bad = json.loads(json.dumps(GOOD))
    bad["cover"]["title_lines"] = ["한 줄만"]
    replies = [fenced(bad), fenced(GOOD)]
    seen = []

    def fake(c, s, u):
        seen.append(u)
        return replies.pop(0)

    monkeypatch.setattr(gc, "generate_blog_post", lambda c, s, u: BLOG_OK)
    monkeypatch.setattr(gc, "generate_instagram_post", fake)

    result = gc.run({"top": [{"title": "소식", "url": "https://example.com/post"}]},
                    dirs / "research" / "claude-code-trends-2026-12-01.md", "2026-12-01", [])

    assert len(seen) == 2 and "# 고칠 점" in seen[1]
    assert (dirs / "research" / "content" / "2026-12-01-instagram.json").exists()
    assert result["instagram_json"]


def test_run_records_error_without_saving(dirs, monkeypatch):
    bad = json.loads(json.dumps(GOOD))
    bad["cover"]["title_lines"] = ["한 줄만"]
    monkeypatch.setattr(gc, "generate_blog_post", lambda c, s, u: BLOG_OK)
    monkeypatch.setattr(gc, "generate_instagram_post", lambda c, s, u: fenced(bad))

    result = gc.run({"top": [{"title": "소식", "url": "https://example.com/post"}]},
                    dirs / "research" / "claude-code-trends-2026-12-01.md", "2026-12-01", [])

    assert not (dirs / "research" / "content" / "2026-12-01-instagram.json").exists()
    assert result["instagram_error"] and any("title_lines" in p for p in result["instagram_error"])


def test_instagram_continues_when_blog_skips(dirs, monkeypatch):
    """블로그 글감 없음(SKIP)이어도 인스타는 AI 뉴스 입력으로 계속 만든다."""
    monkeypatch.setattr(gc, "generate_blog_post", lambda c, s, u: "SKIP: 이번 주 새 글감 없음")
    monkeypatch.setattr(gc, "generate_instagram_post", lambda c, s, u: fenced(GOOD))

    result = gc.run({"top": [{"title": "소식", "url": "https://example.com/x"}]},
                    dirs / "research" / "claude-code-trends-2026-12-01.md", "2026-12-01", [])

    assert result["skip"] == "이번 주 새 글감 없음"
    assert (dirs / "content" / "2026-12-01-skip.txt").exists()
    assert (dirs / "research" / "content" / "2026-12-01-instagram.json").exists()


def test_instagram_skip_response_writes_nothing(dirs, monkeypatch):
    monkeypatch.setattr(gc, "generate_blog_post", lambda c, s, u: BLOG_OK)
    monkeypatch.setattr(gc, "generate_instagram_post", lambda c, s, u: "SKIP: 카드로 만들 소식 없음")

    result = gc.run({"top": [{"title": "소식", "url": "https://example.com/post"}]},
                    dirs / "research" / "claude-code-trends-2026-12-01.md", "2026-12-01", [])

    assert not (dirs / "content" / "instagram" / "2026-12-01-instagram.md").exists()
    assert "instagram_json" not in result


def test_blog_candidate_filter_uses_ai_news_for_instagram(dirs, monkeypatch):
    """인스타 프롬프트는 ai-news 파일을 입력으로 쓴다(블로그 초안이 아니라)."""
    prompts = []
    monkeypatch.setattr(gc, "generate_blog_post", lambda c, s, u: BLOG_OK)
    monkeypatch.setattr(gc, "generate_instagram_post",
                        lambda c, s, u: prompts.append(u) or fenced(GOOD))

    gc.run({"top": [{"title": "소식", "url": "https://example.com/post"}]},
           dirs / "research" / "claude-code-trends-2026-12-01.md", "2026-12-01", [])

    assert "ai-news-2026-12-01.md" in prompts[0]
    assert "테스트 글" not in prompts[0]  # 블로그 초안은 더 이상 인스타 입력이 아니다

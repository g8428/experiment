"""이미 발행한 글과 겹치는 후보를 거르는 필터 테스트 (2026-11-30 GPT-6 중복 발행 사고).

실제 사고 재현: 2026-11-27 글에 `https://openai.com/index/gpt-6-.../`(끝 슬래시)와
HN 토론 링크가 출처로 들어 있었고, 11-30 latest-top.json 1위는 같은 기사(끝 슬래시 없음)였다.
"""

import json
from pathlib import Path

import pytest

gc = pytest.importorskip("generate_content")

BLOG_11_27 = """---
title: "GPT-6, 단백질까지 설계한다고요?"
keywords:
  main: GPT-6 단백질 설계
  related: [GPT-6, OpenAI 발표]
date: 2026-11-27
---

본문. 출처: [OpenAI](https://openai.com/index/gpt-6-models-demonstrate-intrinsic-protein-design-capabilities/)
[HN 토론](https://news.ycombinator.com/item?id=50634658)
"""

BLOG_11_30 = """---
title: "GPT-6, 단백질까지 설계했다는데 뭔 말?"
keywords:
  main: GPT-6 단백질 설계
date: 2026-11-30
---

본문. 출처: https://openai.com/index/gpt-6-models-demonstrate-intrinsic-protein-design-capabilities
"""

BLOG_OLD = """# Claude Code 생태계, 지금 뭐가 뜨고 있나

| 리포 | 링크 |
|---|---|
| rtk | https://github.com/rtk-ai/rtk |
"""

TOP = {
    "date": "2026-12-01",
    "top": [
        {"id": "feed:https://openai.com/index/gpt-6-models-demonstrate-intrinsic-protein-design-capabilities",
         "title": "[OpenAI 뉴스] GPT-6 models demonstrate intrinsic protein-design capabilities",
         "url": "https://openai.com/index/gpt-6-models-demonstrate-intrinsic-protein-design-capabilities",
         "discussion_url": "https://news.ycombinator.com/item?id=50634658", "score": 76.7, "major": True},
        {"id": "gh:dozentwelve/papermorph", "title": "DozenTwelve/Papermorph",
         "url": "https://github.com/DozenTwelve/Papermorph", "score": 66.3},
        {"id": "gh:google/elephant-goldfish-model", "title": "google/elephant-goldfish-model",
         "url": "https://github.com/google/elephant-goldfish-model", "score": 65.5},
    ],
}


@pytest.fixture
def published_dirs(tmp_path):
    research_content = tmp_path / "research-content"
    blog = tmp_path / "blog"
    research_content.mkdir()
    blog.mkdir()
    (research_content / "2026-11-27-blog.md").write_text(BLOG_11_27, encoding="utf-8")
    (research_content / "2026-11-30-blog.md").write_text(BLOG_11_30, encoding="utf-8")
    (blog / "2026-10-05-claude-code-생태계.md").write_text(BLOG_OLD, encoding="utf-8")
    # 날짜 없는 파일은 발행 글 목록에 넣지 않는다
    (blog / "draft-no-date.md").write_text("# 초안\nhttps://example.com/x\n", encoding="utf-8")
    return (research_content, blog)


def test_norm_url_ignores_protocol_slash_and_tracking():
    a = gc.norm_url("https://openai.com/index/gpt-6/")
    b = gc.norm_url("http://www.openai.com/index/gpt-6?utm_source=hn&ref=x")
    assert a == b == "openai.com/index/gpt-6"
    assert gc.norm_url("HTTPS://OpenAI.com/A/#frag") == "openai.com/a"


def test_published_posts_reads_date_title_keyword_and_urls(published_dirs):
    posts = gc.published_posts(published_dirs)
    by_date = {p["date"]: p for p in posts}
    assert set(by_date) == {"2026-11-30", "2026-10-05"}  # 11-27은 11-30과 같은 기사라 합쳐진다
    assert by_date["2026-11-30"]["title"] == "GPT-6, 단백질까지 설계했다는데 뭔 말?"
    assert by_date["2026-11-30"]["keyword"] == "GPT-6 단백질 설계"
    assert "openai.com/index/gpt-6-models-demonstrate-intrinsic-protein-design-capabilities" \
        in by_date["2026-11-30"]["urls"]
    assert "news.ycombinator.com/item?id=50634658" in by_date["2026-11-30"]["urls"]  # 합친 글의 URL도 남는다
    assert by_date["2026-10-05"]["title"] == "Claude Code 생태계, 지금 뭐가 뜨고 있나"  # 프론트매터 없으면 H1
    assert by_date["2026-10-05"]["keyword"] == ""
    assert all("draft-no-date" not in p["title"] for p in posts)


def test_filter_published_drops_same_article_keeps_others(published_dirs):
    posts = gc.published_posts(published_dirs)
    filtered, removed = gc.filter_published(TOP, posts)
    assert [c["title"] for c in filtered["top"]] == ["DozenTwelve/Papermorph", "google/elephant-goldfish-model"]
    assert len(removed) == 1
    assert removed[0]["url"].startswith("https://openai.com/index/gpt-6")
    # 원본 top dict는 건드리지 않는다
    assert len(TOP["top"]) == 3 and filtered is not TOP


def test_filter_published_all_duplicates_leaves_empty(published_dirs):
    posts = gc.published_posts(published_dirs)
    only_dup = {"date": "2026-12-01", "top": [TOP["top"][0]]}
    filtered, removed = gc.filter_published(only_dup, posts)
    assert filtered["top"] == [] and len(removed) == 1


def test_filter_published_matches_only_discussion_url(published_dirs):
    """url 표기가 달라도 같은 HN 토론을 가리키면 같은 소식으로 본다."""
    posts = gc.published_posts(published_dirs)
    cand = {"id": "hn:50634658", "title": "Some HN story", "url": "https://blog.example.com/post",
            "discussion_url": "http://news.ycombinator.com/item?id=50634658#comment"}
    filtered, removed = gc.filter_published({"top": [cand]}, posts)
    assert filtered["top"] == [] and removed[0]["matched_url"].startswith("news.ycombinator.com")


def test_bare_host_urls_do_not_exclude(published_dirs):
    posts = gc.published_posts(published_dirs)
    cand = {"title": "다른 소식", "url": "https://github.com/other/repo"}
    filtered, removed = gc.filter_published({"top": [cand]}, posts)
    assert len(filtered["top"]) == 1 and removed == []


def test_build_user_prompt_includes_recent_published_and_rule(published_dirs):
    posts = gc.published_posts(published_dirs)
    filtered, _ = gc.filter_published(TOP, posts)
    prompt = gc.build_user_prompt("blog", filtered, "리포트 본문", "2026-12-01",
                                  gc.RESEARCH_DIR / "claude-code-trends-2026-12-01.md", published=posts)
    assert "# 이미 발행한 글" in prompt
    assert "- 2026-11-30 · GPT-6, 단백질까지 설계했다는데 뭔 말? · 키워드: GPT-6 단백질 설계" in prompt
    assert "2026-11-27" not in prompt  # 같은 기사 글은 한 줄로 합쳐 최신만 보여준다
    assert gc.DUPLICATE_SKIP_REASON in prompt
    assert "GPT-6 models demonstrate intrinsic" not in prompt  # 걸러진 후보는 프롬프트에 없다
    assert "DozenTwelve/Papermorph" in prompt


def test_published_block_limits_to_recent_eight(published_dirs):
    posts = [{"date": f"2026-11-{d:02d}", "title": f"글 {d}", "keyword": "", "urls": set()} for d in range(1, 21)]
    block = gc.published_block(sorted(posts, key=lambda p: p["date"], reverse=True))
    assert len(block.splitlines()) == 8


def test_dry_run_skips_when_all_candidates_are_duplicates(published_dirs, tmp_path, monkeypatch, capsys):
    """후보가 전부 이미 발행한 주제면 'SKIP: 이번 주 새 글감 없음(모두 기존 발행 주제와 중복)'으로 끝난다."""
    monkeypatch.setattr(gc, "RESEARCH_CONTENT_DIR", published_dirs[0])
    monkeypatch.setattr(gc, "BLOG_DIR", published_dirs[1])
    monkeypatch.setattr(gc, "CONTENT_DIR", tmp_path / "content")
    dump = tmp_path / "latest-top.json"
    dump.write_text(json.dumps({"date": "2026-12-01", "top": [TOP["top"][0]]}, ensure_ascii=False),
                    encoding="utf-8")
    (tmp_path / "claude-code-trends-2026-12-01.md").write_text("리포트", encoding="utf-8")

    assert gc.main(["--dry-run", "--top", str(dump)]) == 0
    out = capsys.readouterr().out
    assert gc.DUPLICATE_SKIP_REASON in out
    # skip 파일(Slack 문구)은 "이번 주는 글감 없음(모두 기존 발행 주제와 중복)"이 되도록 사유를 짧게 쓴다
    assert "이번 주는 글감 없음(모두 기존 발행 주제와 중복)" in out
    assert "글감 없음(이번 주 새 글감 없음" not in out
    assert not (tmp_path / "content").exists()  # dry-run은 skip 파일도 쓰지 않는다


def test_dry_run_promotes_next_candidate(published_dirs, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(gc, "RESEARCH_CONTENT_DIR", published_dirs[0])
    monkeypatch.setattr(gc, "BLOG_DIR", published_dirs[1])
    dump = tmp_path / "latest-top.json"
    dump.write_text(json.dumps(TOP, ensure_ascii=False), encoding="utf-8")
    (tmp_path / "claude-code-trends-2026-12-01.md").write_text("리포트", encoding="utf-8")

    assert gc.main(["--dry-run", "--top", str(dump)]) == 0
    out = capsys.readouterr().out
    assert "제외한 후보 1개" in out
    assert "DozenTwelve/Papermorph" in out

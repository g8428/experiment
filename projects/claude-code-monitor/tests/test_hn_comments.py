"""해커뉴스 댓글 발췌 테스트 (2026-12-01 추가).

블로그 가이드가 '해커뉴스 실제 반응 1~2줄 인용'을 요구하는데, 모니터가 댓글 내용을 넘겨주지 않으면
글쓴이가 인용할 재료가 없다. 여기서 확인하는 것:
① 토론 링크가 있으면 그 스토리의 최상위 댓글을 발췌한다
② 토론 링크가 없으면 같은 URL의 스토리를 찾아 잇는다
③ 댓글이 없거나 호출이 실패해도 나머지 후보·리포트는 계속된다(예외를 밖으로 던지지 않는다)
"""

import pytest

mon = pytest.importorskip("monitor")


class FakeFetcher:
    """monitor.Fetcher 대신 고정 응답을 돌려주는 가짜. key에 없으면 실제처럼 예외를 낸다."""

    def __init__(self, responses):
        self.responses = responses
        self.calls = []

    def get(self, key, url, params=None, headers=None, text=False):
        self.calls.append(key)
        if key not in self.responses:
            raise RuntimeError(f"fixture 없음: {key}")
        return self.responses[key]


CFG = {"community": {"hn_comment_candidates": 2, "hn_comment_max": 2, "hn_comment_chars": 60}}

STORY = {
    "children": [
        {"type": "comment", "id": 11, "author": "alice",
         "text": "how would you even check one of these without growing it in the lab?"},
        {"type": "comment", "id": 12, "author": "bob", "text": "+1"},
        {"type": "comment", "id": 13, "author": "carol",
         "text": "Someone claims <a href=\"https:&#x2F;&#x2F;ex.com\">a better model</a> in biology<p>Interesting week"},
        {"type": "comment", "id": 14, "author": "dave", "text": "third comment that should be cut by max"},
    ]
}


def test_excerpts_top_level_comments_without_html():
    f = FakeFetcher({"hncomments::42": STORY})
    top = [{"title": "GPT-6", "url": "https://openai.com/x", "discussion_url": "https://news.ycombinator.com/item?id=42"}]
    assert mon.enrich_hn_comments(f, CFG, top) == (None, 1, "1개 후보에 댓글 발췌")

    comments = top[0]["hn_comments"]
    assert [c["author"] for c in comments] == ["alice", "carol"]  # "+1"은 빼고 max 2개
    assert comments[1]["text"] == "Someone claims a better model in biology Interesting week"
    assert comments[0]["url"] == "https://news.ycombinator.com/item?id=11"
    assert top[0]["hn_story_url"] == "https://news.ycombinator.com/item?id=42"


def test_finds_story_by_url_when_discussion_link_missing():
    url = "https://github.com/DozenTwelve/Papermorph"
    f = FakeFetcher({"hnfind::github.com/dozentwelve/papermorph": {
                         "hits": [{"objectID": "7", "url": url}, {"objectID": "8", "url": "https://other.example/x"}]},
                     "hncomments::7": STORY})
    top = [{"title": "Papermorph", "url": url}]
    mon.enrich_hn_comments(f, CFG, top)
    assert top[0]["hn_story_url"] == "https://news.ycombinator.com/item?id=7"
    assert len(top[0]["hn_comments"]) == 2


def test_failure_on_one_candidate_does_not_stop_the_rest():
    ok = {"title": "OK", "url": "https://ex.com/ok", "discussion_url": "https://news.ycombinator.com/item?id=42"}
    broken = {"title": "Broken", "url": "https://ex.com/broken", "discussion_url": "https://news.ycombinator.com/item?id=99"}
    f = FakeFetcher({"hncomments::42": STORY})  # 99는 응답 없음 → RuntimeError
    top = [broken, ok]
    _, found, note = mon.enrich_hn_comments(f, CFG, top)
    assert found == 1
    assert "건너뜀 1" in note
    assert "hn_comments" not in broken
    assert len(ok["hn_comments"]) == 2


def test_comment_excerpt_is_trimmed_to_length():
    long = {"children": [{"type": "comment", "id": 1, "author": "a", "text": "word " * 100}]}
    f = FakeFetcher({"hncomments::5": long})
    top = [{"title": "t", "url": "https://ex.com/a", "discussion_url": "https://news.ycombinator.com/item?id=5"}]
    mon.enrich_hn_comments(f, CFG, top)
    text = top[0]["hn_comments"][0]["text"]
    assert len(text) == 60 and text.endswith("…")

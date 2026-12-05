"""publish_wordpress.py의 이미지·메모 정리 로직 테스트(네트워크 없이 도는 순수 함수만).

실행: python3 -m unittest projects/claude-code-monitor/test_publish_wordpress.py
"""

from __future__ import annotations

import sys
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import publish_wordpress as pw  # noqa: E402

SAMPLE = """---
title: "GPT-6, 단백질까지 설계한다고요?"
meta_description: "요약"
slug: gpt-6-protein-design
tags: [GPT6, OpenAI]
---

GPT-6 단백질 설계 소식이 이번 주 가장 많이 회자됐어요.

## 한 줄 결론

생각하고 코드를 쓰는 방식만으로 설계했다는 발표예요.

## 이게 뭔데요?

단백질은 우리 몸에서 일하는 작은 부품이에요.

[이미지 제안: 전용 도구 여러 개 대신 만능 도구 하나를 쓰는 모습]

## 주의할 점

- 초기 실험 결과예요.

[내부 링크 제안: 일반인이 AI에게 전문 업무를 맡길 때 확인할 것]

## 출처

- [원문](https://example.com)
"""


class NoteCleanupTest(unittest.TestCase):
    def test_markdown_keeps_image_slot_and_drops_link_note(self):
        _, body = pw.split_frontmatter(SAMPLE)
        cleaned = pw.strip_editor_notes(body)
        self.assertIn("[이미지 제안:", cleaned)
        self.assertNotIn("[내부 링크 제안:", cleaned)

    def test_html_cleanup_removes_both_notes(self):
        html = "<p>본문</p>\n<p>[이미지 제안: 어떤 그림]</p>\n<p>[내부 링크 제안: 어떤 글]</p>\n<h2>다음</h2>"
        out = pw.insert_figures(html, [])
        self.assertNotIn("이미지 제안", out)
        self.assertNotIn("내부 링크 제안", out)
        self.assertIn("<p>본문</p>", out)
        self.assertIn("<h2>다음</h2>", out)


class ImageInsertTest(unittest.TestCase):
    def setUp(self):
        _, body = pw.split_frontmatter(SAMPLE)
        self.html = pw.markdown_to_html(pw.strip_editor_notes(body))
        self.fig = pw.figure_html("https://x.test/a.png", "설명", "123")

    def test_figure_replaces_placeholder_in_place(self):
        out = pw.insert_figures(self.html, [self.fig])
        self.assertNotIn("[이미지 제안:", out)
        self.assertIn("<figure class=\"wp-block-image size-large\">", out)
        self.assertIn('class="wp-image-123"', out)
        # '이게 뭔데요?' 절 안, '주의할 점' 소제목보다 앞
        self.assertLess(out.index("<figure"), out.index("주의할 점"))
        self.assertGreater(out.index("<figure"), out.index("이게 뭔데요?"))

    def test_extra_images_go_after_first_paragraph(self):
        second = pw.figure_html("https://x.test/b.png", "둘째", "124")
        out = pw.insert_figures(self.html, [self.fig, second])
        self.assertIn("a.png", out)
        self.assertIn("b.png", out)
        # 첫 문단 바로 뒤에 들어간다
        first_p_end = out.index("</p>")
        self.assertLess(first_p_end, out.index("b.png"))
        self.assertLess(out.index("b.png"), out.index("이게 뭔데요?"))

    def test_no_placeholder_inserts_after_first_paragraph(self):
        html = "<p>첫 문단</p>\n<h2>소제목</h2>\n<p>둘째</p>"
        out = pw.insert_figures(html, [self.fig])
        self.assertLess(out.index("</p>"), out.index("<figure"))
        self.assertLess(out.index("<figure"), out.index("<h2>"))

    def test_placeholder_only_body_gets_image_first(self):
        out = pw.insert_figures("<p>[이미지 제안: 그림]</p>", [self.fig])
        self.assertTrue(out.startswith("<figure"))

    def test_figure_escapes_alt_and_caption(self):
        fig = pw.figure_html("https://x.test/a.png?x=1&y=2", '따옴표 " 위험', None, "<b>설명</b>")
        self.assertIn("&quot;", fig)
        self.assertIn("&lt;b&gt;", fig)
        self.assertIn("&amp;y=2", fig)


class AltTest(unittest.TestCase):
    def test_slot_text_becomes_default_alt(self):
        html = "<p>[이미지 제안: 전용 도구 여러 개 대신 만능 도구 하나]</p>"
        texts = pw.image_slot_texts(html)
        self.assertEqual(texts, ["전용 도구 여러 개 대신 만능 도구 하나"])
        self.assertEqual(pw.default_alt(texts[0], "제목", 0), "전용 도구 여러 개 대신 만능 도구 하나")

    def test_alt_falls_back_to_title_and_truncates(self):
        self.assertEqual(pw.default_alt(None, "글 제목", 0), "글 제목")
        long_alt = pw.default_alt("가" * 300, "제목", 0)
        self.assertLessEqual(len(long_alt), pw.MAX_ALT)


class BuildPostTest(unittest.TestCase):
    def test_build_post_reads_frontmatter(self):
        tmp = Path("/tmp/pw-test-post.md")
        tmp.write_text(SAMPLE, encoding="utf-8")
        post = pw.build_post(tmp)
        self.assertEqual(post["title"], "GPT-6, 단백질까지 설계한다고요?")
        self.assertEqual(post["slug"], "gpt-6-protein-design")
        self.assertEqual(post["tags"], "GPT6, OpenAI")
        self.assertIn("[이미지 제안:", post["markdown"])
        self.assertEqual(post["categories"], [])


class TableStyleTest(unittest.TestCase):
    MD = """| 무료 항목 | 클로바노트 | 다글로 |
|---|---|---|
| 월 무료 시간 | 300분 | 녹음 4시간 |
| 요약 한도 | 월 15회 | 양식 20회 |
"""

    def test_table_is_wrapped_and_cells_padded(self):
        html = pw.markdown_to_html(self.MD)
        self.assertIn('<figure class="wp-block-table"', html)
        self.assertIn("padding:10px 12px", html)
        self.assertIn("border-collapse:collapse", html)
        self.assertEqual(html.count("<figure"), html.count("</figure>"))

    def test_first_cell_of_each_row_keeps_label_nowrap(self):
        html = pw.markdown_to_html(self.MD)
        self.assertEqual(html.count("white-space:nowrap;font-weight:600"), 2)  # 본문 두 행
        self.assertIn("월 무료 시간", html)

    def test_html_without_table_is_untouched(self):
        self.assertEqual(pw.style_tables("<p>본문</p>"), "<p>본문</p>")


class EmphasisStyleTest(unittest.TestCase):
    """테마가 strong을 400으로 리셋해서 가이드의 "결론 한 줄"이 안 보였다(2026-12-05)."""

    MD = """회의가 끝나면 녹음 파일만 남아요.

**클로바노트는 월 300분, 다글로는 녹음 4시간이에요.**

> **한 줄로 먼저 정리하면**
> · 클로바노트: 300분

## 클로바노트 무료 300분이면 회의 몇 번까지 될까

여기서 먼저 걸리는 건 시간이지 **요약 횟수가 아니에요**.
"""

    def test_every_strong_is_bold(self):
        html = pw.markdown_to_html(self.MD)
        self.assertNotIn("<strong>", html)
        self.assertEqual(html.count('<strong style="font-weight:700">'), 3)

    def test_conclusion_paragraph_before_first_h2_gets_size(self):
        html = pw.markdown_to_html(self.MD)
        self.assertIn('<p style="font-size:1.06em', html)
        self.assertEqual(html.count('font-size:1.06em'), 1)

    def test_inline_emphasis_in_body_keeps_plain_paragraph(self):
        html = pw.markdown_to_html(self.MD)
        tail = html.split("<h2", 1)[1]
        self.assertNotIn("font-size:1.06em", tail)

    def test_blockquote_gets_box_style(self):
        html = pw.markdown_to_html(self.MD)
        self.assertNotIn("<blockquote>", html)
        self.assertIn("border-left:3px solid", html)

    def test_without_blockquote_or_lead_is_stable(self):
        self.assertEqual(pw.style_emphasis("<p>본문</p>"), "<p>본문</p>")


class CategoryTest(unittest.TestCase):
    def test_as_name_list_accepts_list_string_and_dedupes(self):
        self.assertEqual(pw.as_name_list(["AI 활용", "업무"]), ["AI 활용", "업무"])
        self.assertEqual(pw.as_name_list("AI 활용, 업무"), ["AI 활용", "업무"])
        self.assertEqual(pw.as_name_list("AI 활용" ), ["AI 활용"])
        self.assertEqual(pw.as_name_list(None), [])
        self.assertEqual(pw.as_name_list([" AI 활용 ", "AI 활용"]), ["AI 활용"])

    def test_merge_categories_keeps_order_and_drops_duplicates(self):
        self.assertEqual(pw.merge_categories(["AI 활용"], ["AI 활용", "업무자동화"]),
                         ["AI 활용", "업무자동화"])
        self.assertEqual(pw.merge_categories(None, []), [])

    def test_build_post_reads_categories_from_frontmatter(self):
        tmp = Path("/tmp/pw-test-cat.md")
        tmp.write_text(SAMPLE.replace("tags: [GPT6, OpenAI]",
                                      "tags: [GPT6, OpenAI]\ncategories: [AI 활용, 업무자동화]"),
                       encoding="utf-8")
        self.assertEqual(pw.build_post(tmp)["categories"], ["AI 활용", "업무자동화"])

    def test_resolve_category_ids_reuses_existing_and_creates_missing(self):
        created = []

        def fake_fetch(token, site):
            return [{"ID": 7, "name": "AI 활용", "slug": "ai"}]

        def fake_create(token, site, name):
            created.append(name)
            return {"ID": 9, "name": name, "slug": "new"}

        with unittest.mock.patch.object(pw, "fetch_categories", fake_fetch), \
                unittest.mock.patch.object(pw, "create_category", fake_create):
            out = pw.resolve_category_ids("t", "s", ["AI 활용", "업무자동화"])
        self.assertEqual(out, [("AI 활용", "7"), ("업무자동화", "9")])
        self.assertEqual(created, ["업무자동화"])

    def test_upload_sends_category_ids_and_omits_when_empty(self):
        sent = []

        class FakeResp:
            status_code = 200
            text = ""

            def json(self):
                return {"ID": 1, "URL": "https://x.test/1"}

        def fake_request(method, url, token, **kwargs):
            sent.append(kwargs.get("data"))
            return FakeResp()

        post = {"title": "t", "html": "<p>b</p>", "slug": "s", "excerpt": "",
                "tags": "", "category_ids": [("AI 활용", "7"), ("업무자동화", None)]}
        with unittest.mock.patch.object(pw, "request", fake_request):
            pw.upload("t", "s", post, "publish")
            pw.upload("t", "s", dict(post, category_ids=[]), "publish")
        self.assertEqual(sent[0]["categories"], "7")
        self.assertNotIn("categories", sent[1])


class DuplicateTest(unittest.TestCase):
    def test_matches_slug_or_title_and_skips_trash(self):
        post = {"slug": "gpt-6-protein-design", "title": "GPT-6, 단백질까지 설계한다고요?"}
        posts = [
            {"ID": 1, "slug": "gpt-6", "title": "다른 글", "status": "publish"},
            {"ID": 2, "slug": "gpt-6-protein-design", "title": "무관", "status": "trash"},
            {"ID": 3, "slug": "other", "title": "GPT-6 단백질까지 설계한다고요", "status": "publish"},
        ]
        self.assertEqual(pw.find_duplicate(posts, post)["ID"], 3)


class ExistingFiguresTest(unittest.TestCase):
    def test_returns_only_figures_with_img(self):
        html = ('<figure class="wp-block-table"><table><tr><td>표</td></tr></table></figure>'
                '<p>문단</p>'
                '<figure class="wp-block-image"><img src="https://x.test/a.png"/></figure>')
        figs = pw.existing_figures(html)
        self.assertEqual(len(figs), 1)
        self.assertIn("a.png", figs[0])

    def test_empty_when_no_image(self):
        self.assertEqual(pw.existing_figures("<p>본문</p>"), [])
        self.assertEqual(pw.existing_figures(""), [])


class RewriteBodyTest(unittest.TestCase):
    MD = """---
title: "제목"
slug: rewrite-test
tags: [a]
---

첫 문단이에요.

## 소제목

[이미지 제안: 회의실 장면]

둘째 문단이에요.
"""

    class Args:
        no_featured_image = True
        image_dir = None

    def _run(self, *, live_content, live_title="제목", dry_run=False):
        tmp = Path("/tmp/pw-rewrite.md")
        tmp.write_text(self.MD, encoding="utf-8")
        post = pw.build_post(tmp)
        post["html"] = pw.markdown_to_html(pw.strip_editor_notes(post["markdown"]))
        sent = []

        def fake_fetch(token, site, post_id):
            return {"ID": post_id, "title": live_title, "slug": "rewrite-test",
                    "content": live_content}

        def fake_update(token, site, post_id, payload):
            sent.append(payload)
            return {"ID": post_id, "status": "publish", "URL": "https://x.test/p"}

        with unittest.mock.patch.object(pw, "fetch_post", fake_fetch), \
                unittest.mock.patch.object(pw, "update_post", fake_update), \
                unittest.mock.patch.object(pw, "upload_media",
                                           side_effect=AssertionError("이미지를 다시 올리면 안 된다")):
            out = pw.rewrite_post_body("t", "s", 7, post, [], args=self.Args(), dry_run=dry_run)
        return out, sent

    def test_sends_content_only_and_reuses_existing_figure(self):
        live = ('<p>옛 글</p><figure class="wp-block-image"><img src="https://x.test/a.png"/></figure>'
                '<p>옛 둘째</p>')
        out, sent = self._run(live_content=live)
        self.assertEqual(len(sent), 1)
        self.assertEqual(list(sent[0].keys()), ["content"])  # 제목·요약·태그는 손대지 않는다
        self.assertIn("https://x.test/a.png", sent[0]["content"])
        self.assertNotIn("이미지 제안", sent[0]["content"])
        self.assertIn("첫 문단이에요", sent[0]["content"])
        self.assertNotIn("옛 글", sent[0]["content"])
        # 제안 자리(소제목 아래)에 그대로 들어간다
        self.assertLess(sent[0]["content"].index("소제목"), sent[0]["content"].index("a.png"))

    def test_slot_is_stripped_when_live_post_has_no_image(self):
        _, sent = self._run(live_content="<p>옛 글</p>")
        self.assertNotIn("이미지 제안", sent[0]["content"])
        self.assertNotIn("<figure", sent[0]["content"])

    def test_dry_run_does_not_update(self):
        out, sent = self._run(live_content="<p>옛 글</p>", dry_run=True)
        self.assertEqual(sent, [])
        self.assertEqual(out["ID"], 7)


if __name__ == "__main__":
    unittest.main()

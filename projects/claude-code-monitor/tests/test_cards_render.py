"""v3 렌더러 스모크 테스트 — 1080x1350 JPEG 6장 + card.json이 나오는지(네트워크 없음).

이미지는 임시 파일(단색 그라데이션) 경로로 넘긴다. 폰트는 cards/assets/에 없으면
Noto Sans KR(OFL)을 한 번 내려받는다(실패하면 이 테스트는 건너뛴다).
"""
from __future__ import annotations

import json

import pytest
from PIL import Image

from cards import render, schema


def solid(path, color=(40, 60, 90), size=(1080, 1350)):
    Image.new("RGB", size, color).save(path, "JPEG", quality=90)
    return str(path)


@pytest.fixture(scope="module", autouse=True)
def font_ready():
    try:
        assert render.font_file().exists()
    except Exception as e:  # 네트워크 없이 폰트가 없으면 렌더 검증은 건너뛴다
        pytest.skip(f"폰트 준비 실패: {e}")


@pytest.fixture
def spec(tmp_path):
    cover = solid(tmp_path / "cover.jpg", (20, 30, 50))
    shot = solid(tmp_path / "shot.jpg", (60, 60, 70), (1280, 720))
    tall = solid(tmp_path / "tall.jpg", (90, 70, 40), (700, 1200))
    bleed = solid(tmp_path / "bleed.jpg", (10, 10, 10))
    cta = solid(tmp_path / "cta.jpg", (30, 30, 35))
    return {
        "cover": {"chip": "AI TOOLS", "title_lines": ["PDF 넣었더니", "선생님이 생겼어요"], "bg": cover},
        "slides": [
            {"mode": "shot", "kicker": "이게 뭐냐면", "headline": "읽기만 하던 PDF가\n수업을 해줌",
             "body": "교재 PDF를 넣으면 장면이 움직이고 목소리로 설명해 주는 웹페이지가 나와요. 수식과 그림이 한 단계씩 바뀌고, "
                     "장 끝엔 채점되는 연습문제까지 붙어요. 완성본은 서버도 회원가입도 필요 없는 폴더 하나예요.",
             "body_highlight": "폴더 하나", "media": shot, "source": "출처: 테스트"},
            {"mode": "shelf", "kicker": "어떻게 시작해요", "headline": "준비물은 PDF 하나",
             "body": "컴퓨터에 프로그램을 깔고 명령 한 줄로 붙여요. 작업 폴더에서 명령을 치면 책 종류를 살펴보고 첫 장을 추천해 줘요. "
                     "처음엔 검은 터미널 창 봐야 해서 살짝 쫄리지만요.",
             "media": tall, "crop": [0, 200, 684, 585], "source": "출처: 테스트"},
            {"mode": "bleed", "kicker": "현실 체크", "headline": "공짜인데,\n다 공짜는 아님",
             "body": "프로그램과 낭독 음성은 무료예요. 일부 목소리와 그림만 유료 키가 필요하고요. 그림 많은 단원 하나 만들면 "
                     "모델 사용료가 10~18달러 — 치킨 한 마리 값이에요.",
             "media": bleed, "source": "출처: 테스트"},
        ],
        "cta": {"kicker": "저장해 두세요", "lines": ["매주 AI 도구", "한 장씩", "정리해요"],
                "sub": "팔로우하면 매주 한 장씩 올라와요", "foot": "필요할 때 다시 꺼내 보기 좋게 모아 둘게요", "bg": cta},
        "caption": "교재 PDF를 넣으면 움직이는 웹 교재가 나와요. 출처: https://example.com",
        "hashtags": ["#AI뉴스", "#AI활용", "#PDF", "#AI교육", "#업무자동화"],
    }


def test_render_writes_six_cards(tmp_path, spec):
    made = render.render(spec, tmp_path / "out")
    assert [p.name for p in made] == ["01.jpg", "02.jpg", "03.jpg", "04.jpg", "05.jpg"]
    for p in made:
        with Image.open(p) as im:
            assert im.size == (1080, 1350) and im.format == "JPEG"
    card = json.loads((tmp_path / "out" / "card.json").read_text(encoding="utf-8"))
    assert card["handle"] == schema.HANDLE and len(card["slides"]) == 3
    assert (tmp_path / "out" / "contact-sheet.jpg").exists()


def test_render_rejects_bad_spec(tmp_path, spec):
    spec["cover"]["title_lines"] = ["한 줄만"]
    with pytest.raises(ValueError, match="title_lines"):
        render.render(spec, tmp_path / "out")


def test_latest_spec_finds_file(tmp_path, monkeypatch):
    d = tmp_path / "content" / "instagram"
    d.mkdir(parents=True)
    (d / "2026-12-01-instagram.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(render, "ROOT", tmp_path)
    assert render.latest_spec().name == "2026-12-01-instagram.json"

# 인스타 카드뉴스 v3 — 워크플로 반영 안내

2026-12-01 카드뉴스 v3 통합 PR에는 **워크플로 파일 변경이 빠져 있다.**
이 저장소에 연결된 GitHub App에 `workflows` 권한이 없어 `.github/workflows/` 파일을 푸시하면 아래처럼 거부되기 때문이다.

```
! [remote rejected] ... (refusing to allow a GitHub App to create or update workflow
  `.github/workflows/claude-code-monitor.yml` without `workflows` permission)
```

카드 렌더·Slack 미리보기·오너 ✅ 승인 후 자동 게시까지 돌리려면 아래 두 파일을 반영해야 한다.
코드(`news_collect.py`, `cards/`, `ig_publish.py`, `slack_notify.py`)는 이미 master에 있으므로 **워크플로만 붙이면 동작한다.**

---

## 방법 A — 로컬 클론에서 패치 적용

```bash
git clone https://github.com/g8428/experiment.git && cd experiment
git apply docs/ig-cards-v3-workflow.patch
git add .github/workflows && git commit -m "ci: 카드뉴스 v3 렌더·Slack 승인 게시 워크플로" && git push
```

(패치는 `git apply --check`로 이 master에 그대로 붙는 것을 확인했다.)

## 방법 B — GitHub 웹에서 직접

### 1) `.github/workflows/claude-code-monitor.yml` — 전체를 아래로 교체

```yaml
name: Claude Code 트렌드 모니터 & 컨텐츠 생성

on:
  schedule:
    # 매주 월요일 오전 9시 KST = UTC 월요일 00:00 (주 1회는 의도된 설정 — 임의로 바꾸지 말 것)
    # 월요일 실행이므로 주간 키워드 감시 리스트 점검(monitor.py)이 매 실행에 포함된다.
    - cron: '0 0 * * 1'
  workflow_dispatch:  # 수동 실행 버튼
    inputs:
      watchlist:
        description: '요일과 무관하게 주간 키워드 감시 리스트 점검 포함'
        type: boolean
        default: false
      skip_content:
        description: '블로그·인스타 생성(Anthropic API) 건너뛰기'
        type: boolean
        default: false

concurrency:
  group: claude-code-monitor
  cancel-in-progress: false

jobs:
  monitor-and-generate:
    runs-on: ubuntu-latest
    timeout-minutes: 45
    permissions:
      contents: write  # 결과 파일 커밋용

    steps:
      - name: 코드 체크아웃
        uses: actions/checkout@v5

      - name: Python 3.11 설정
        uses: actions/setup-python@v6
        with:
          python-version: '3.11'
          cache: 'pip'

      - name: 패키지 설치
        run: pip install requests anthropic "langfuse>=4,<5" opentelemetry-instrumentation-anthropic pillow feedparser

      - name: 소식 수집 (공식·GitHub·커뮤니티)
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}  # Actions 기본 제공
        # 소스 일부가 실패해도 리포트에 '수집 실패'로 적고 계속 진행한다 (monitor.py가 0으로 종료)
        run: python projects/claude-code-monitor/monitor.py ${{ inputs.watchlist && '--watchlist' || '' }}

      - name: AI 뉴스 수집 (인스타 카드 입력, RSS)
        if: ${{ !inputs.skip_content }}
        continue-on-error: true  # 실패해도 블로그 흐름은 계속 (인스타는 Claude Code 리서치로 대체)
        run: python projects/claude-code-monitor/news_collect.py

      - name: 블로그 + 인스타 컨텐츠 생성
        if: ${{ !inputs.skip_content }}
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
          # Langfuse 트레이싱 (Secrets 미설정 시 자동으로 꺼짐)
          LANGFUSE_PUBLIC_KEY: ${{ secrets.LANGFUSE_PUBLIC_KEY }}
          LANGFUSE_SECRET_KEY: ${{ secrets.LANGFUSE_SECRET_KEY }}
          LANGFUSE_BASE_URL: ${{ secrets.LANGFUSE_BASE_URL }}
          LANGFUSE_TRACING_ENVIRONMENT: production
          LANGFUSE_RELEASE: ${{ github.sha }}
        run: python projects/claude-code-monitor/generate_content.py

      - name: 카드뉴스 v3 이미지 수집 + 렌더 (cards/out, 커밋하지 않음)
        if: ${{ !inputs.skip_content }}
        continue-on-error: true  # 렌더 실패가 research 커밋·Slack 보고를 막지 않게
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
          OPENAI_IMAGE_MODEL: ${{ secrets.OPENAI_IMAGE_MODEL }}
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: python projects/claude-code-monitor/cards/render.py

      - name: 카드 아티팩트 업로드 (승인 후 게시용, 7일 보관)
        if: ${{ !inputs.skip_content }}
        uses: actions/upload-artifact@v4
        with:
          name: ig-cards
          path: |
            projects/claude-code-monitor/cards/out/*.jpg
            projects/claude-code-monitor/cards/out/card.json
          retention-days: 7
          if-no-files-found: warn

      - name: 결과 파일 커밋 & 푸시
        # research/ = 리포트 + research/state/(중복 제거·스타 이력 상태) + ai-news + 카드 JSON 스펙.
        # 상태를 커밋해야 다음 실행이 '새 소식'을 구분한다.
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add research/
          git diff --staged --quiet && exit 0
          git commit -m "chore: Claude Code 트렌드·AI 뉴스 리포트 자동 생성 $(TZ=Asia/Seoul date +%Y-%m-%d)"
          git pull --rebase
          git push

      - name: Slack 보고 (#성과보고, Bot Token)
        if: always()
        env:
          SLACK_BOT_TOKEN: ${{ secrets.SLACK_BOT_STAFF1_TOKEN }}
          SLACK_CHANNEL_ID: ${{ secrets.SLACK_CHANNEL_ID }}
          JOB_STATUS: ${{ job.status }}
          GITHUB_RUN_ID: ${{ github.run_id }}
          RUN_URL: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}
        run: python projects/claude-code-monitor/slack_notify.py
```

### 2) `.github/workflows/claude-code-ig-publish.yml` — 새 파일 만들기 (내용 전체)

```yaml
name: 인스타 카드 게시 (Slack 오너 ✅ 승인 후)

on:
  schedule:
    # 월·화 매시 정각: Slack에서 오너가 ✅를 달았는지 확인
    - cron: '0 * * * 1,2'
  workflow_dispatch:

concurrency:
  group: claude-code-ig-publish
  cancel-in-progress: false

jobs:
  publish:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    permissions:
      contents: write  # ig-media 브랜치 푸시 (승인 후에만)
      actions: read    # 월요일 실행의 ig-cards 아티팩트 다운로드

    env:
      SLACK_BOT_TOKEN: ${{ secrets.SLACK_BOT_STAFF1_TOKEN }}
      SLACK_CHANNEL_ID: ${{ secrets.SLACK_CHANNEL_ID }}
      SLACK_OWNER_USER_ID: ${{ secrets.SLACK_OWNER_USER_ID }}

    steps:
      - name: 코드 체크아웃
        uses: actions/checkout@v5

      - name: Python 3.11 설정
        uses: actions/setup-python@v6
        with:
          python-version: '3.11'

      - name: 패키지 설치
        run: pip install requests pillow

      - name: 승인 확인 (Slack만 조회, 게시 없음)
        id: check
        run: python projects/claude-code-monitor/ig_publish.py --check

      - name: 카드 아티팩트 다운로드
        if: steps.check.outputs.approved == 'true'
        uses: actions/download-artifact@v4
        with:
          name: ig-cards
          path: ig-cards
          run-id: ${{ steps.check.outputs.run_id }}
          github-token: ${{ secrets.GITHUB_TOKEN }}

      - name: 인스타 게시
        if: steps.check.outputs.approved == 'true'
        env:
          IG_ACCESS_TOKEN: ${{ secrets.IG_ACCESS_TOKEN }}
          IG_USER_ID: ${{ secrets.IG_USER_ID }}
          GITHUB_REPOSITORY: ${{ github.repository }}
          RUN_URL: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}
        run: python projects/claude-code-monitor/ig_publish.py --cards-dir ig-cards
```

---

## 필요한 Secrets

| Secret | 필수? | 설명 |
|---|---|---|
| `SLACK_OWNER_USER_ID` | 게시에 필수 | 오너 Slack 멤버 ID(`U...`). 이 사람의 ✅만 승인으로 인정 |
| `IG_ACCESS_TOKEN` | 게시에 필수 | Meta 시스템 사용자 토큰 (`instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`) |
| `IG_USER_ID` | 게시에 필수 | 인스타 프로페셔널 계정 ID — `IG_ACCESS_TOKEN=... python projects/claude-code-monitor/ig_whoami.py`로 확인 |
| `OPENAI_API_KEY` | 선택 | 표지·CTA 배경 AI 이미지. 없으면 단색 배경으로 렌더된다 |
| `OPENAI_IMAGE_MODEL` | 선택 | 기본 `gpt-image-1` |
| `SLACK_BOT_STAFF1_TOKEN` | 스코프 추가 | `files:write`(카드 미리보기), `reactions:read`(✅ 확인), `channels:history`(표식 조회). 추가 후 앱 재설치 |

`ANTHROPIC_API_KEY`·`SLACK_CHANNEL_ID`는 이미 쓰고 있다.

---

## 반영 확인

1. Actions → "Claude Code 트렌드 모니터 & 컨텐츠 생성" → Run workflow (`skip_content` 체크 해제)
2. 실행 로그에 `news_collect.py` → `generate_content.py` → `cards/render.py` 스텝이 보이고, 아티팩트 `ig-cards`에 `01.jpg`~`06.jpg`가 있는지 확인
3. `#성과보고` 스레드에 카드 6장 + 캡션 + "✅ 반응을 달면 인스타에 게시합니다"가 올라오는지 확인
4. 그 메시지에 오너 계정으로 ✅를 달면, 다음 정시(월·화)에 "인스타 카드 게시" 워크플로가 돌아 `✅ 인스타 게시 완료: <링크>`를 회신한다

로컬에서 렌더만 미리 보려면:

```bash
pip install pillow requests
python projects/claude-code-monitor/cards/render.py projects/claude-code-monitor/cards/sample-v3.json --out /tmp/cards
```

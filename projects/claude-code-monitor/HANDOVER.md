# Claude Code 소식 모니터 인수인계서 (HANDOVER.md)

> CLAUDE.md는 "지금 어떻게 돌리는가", 이 파일은 "왜 이렇게 됐는가"를 적는다. 결정이 바뀌면 아래 이력에 날짜와 함께 추가한다.

## 1. 용어

| 용어 | 뜻 |
|---|---|
| 리포트 | `research/claude-code-trends-YYYY-MM-DD.md`. 매주 월요일 생성, 봇이 master에 커밋 |
| 상태 파일 | `research/state/claude-code-monitor.json`. 항목별 처음 등장일·스타 이력·보도 여부. **이게 없으면 매번 전부 '신규'가 된다** |
| 상위 목록 | `research/state/latest-top.json`. 핵심 3줄·상위 N개·수집 실패. 컨텐츠 생성과 Slack 보고의 입력 |
| 기준선(baseline) | 상태 파일이 비어 있는 첫 실행. 공식 목록·문서 링크는 이때 저장만 하고 다음 실행부터 '새 항목'을 잡는다 |
| 재부상 | 이미 리포트에 실었던 항목인데 스타·언급이 급증해서 다시 싣는 경우 |
| 감시 리스트 | `config.json`의 `watchlist.keywords`. 월요일(KST)마다 바깥 반응을 점검. v2.1부터 키워드에 걸린 항목은 후보 풀에 올려 가산(승격) |
| 글감 가치(value) / 글감급 | `config.json` `value_rules`로 매기는 "블로그 글감이 되는가" 점수. `min_value` 이상이면 글감급 → 후보 자격. 순위 = 중요도 점수 + value |
| 릴리스 묶음 | 이번 주기에 처음 본 Claude Code 릴리스·CHANGELOG를 하나로 묶어 bullet 한 줄씩 판정한 것. 글감급 줄만 후보 |
| SKIP | 블로그 에이전트가 글감이 약하다고 보고 글 대신 출력하는 `SKIP: <사유>` 한 줄. Slack에 "이번 주는 글감 없음(사유)" |

## 2. 파일 역할

```
monitor.py          수집(공식·GitHub·커뮤니티) → 분류 → 점수 → 중복 제거 → 리포트/상태 저장
config.json         수집 범위·쿼리·카테고리·점수 가중치·감시 키워드 (코드 수정 없이 범위 조정)
generate_content.py latest-top.json → 블로그/인스타 초안. 규칙은 .claude/agents/*.md 본문을 그대로 사용. 블로그 사본은 research/content/에도 저장
publish_wordpress.py research/content/의 그 주 글 → 워드프레스 공개 발행(중복 방지). 기본이 publish(사용자 선택)
slack_notify.py     #성과보고에 핵심 3줄·수집 실패·감시 경고 + 초안 스레드
fixtures/           --dry-run 검증용 가짜 응답 (실제 소식 아님)
blog/               새 블로그 형식 완성 예시
```

## 3. 결정 이력

### 2026-10-14 — v2 개편: 수집 범위 확대 + 점수제 + 쉬운 블로그

**계기 (사용자 불만 2가지)**
1. "클로드 코드로 영상(모션그래픽)을 만든다, Remotion 공식 스킬이 나왔다" 같은 큰 소식을 모니터가 못 잡았다.
2. 블로그 초안이 너무 어렵다. IT 모르는 일반인용 쉬운 소개글 + SEO가 필요하다.

**v1에서 놓친 원인 (근거)**

| # | 원인 | 근거 |
|---|---|---|
| 1 | 수집원이 GitHub 레포 검색 하나뿐. 공식 릴리스·CHANGELOG·Anthropic 뉴스·공식 스킬 목록·커뮤니티를 전혀 안 봤다. "공식 스킬 출시"는 레포 스타 순위로는 잘 안 보이는 종류의 소식이다 | v1 `monitor.py` 20~26줄 `SEARCH_QUERIES` 5개, 40~46줄 `/search/repositories`만 호출 |
| 2 | 쿼리당 스타순 상위 20개만 받아서 이미 큰 레포만 남는다. 새로 뜨는 레포, Claude 단어가 없는 외부 레포(예: Remotion 쪽 스킬 저장소)는 들어오기 어렵다 | v1 28줄 `TOP_N = 20`, 43줄 `"sort": "stars"`. 10-05·10-12 리포트 상위가 27만~14만 스타 대형 레포 |
| 3 | 이전 실행 기록(`history.json`)이 커밋되지 않아 매번 전 레포가 '신규 진입'으로 찍히고, '스타 급등' 섹션은 한 번도 나오지 않았다. 변화 감지가 사실상 꺼져 있었다 | v1 워크플로가 `git add research/`만 함, `git ls-files`에 history.json 없음. 10-05 리포트 93개, 10-12 리포트 94개 전부 '🆕 신규 진입', 두 리포트 차이는 5개 내외. 두 리포트 모두 '🚀 스타 급등' 섹션 없음 |
| 4 | 영상 관련 신호가 있어도 묻혔다. 카테고리·중요도 없이 스타순 나열이라 | `feicaiclub/video-spec-builder`(영상 분镜 대본→렌더링, ⭐1,020)가 10-05·10-12 리포트 84번째 줄에 있었지만 아무 표시 없음. `remotion`은 research/ 전체에서 0건 |
| 5 | 시작 시점 문제. 파이프라인은 2026-09-27 생겼고 Remotion 공식 스킬 보도는 2026년 1월이다. 변화만 보는 구조라 그 전부터 있던 큰 흐름은 원래 잡을 수 없었다 | 첫 커밋 `99ba3c3`(2026-09-27). 이를 막으려고 주간 감시 리스트를 추가 |

추가로, 블로그가 어려웠던 이유: Actions에서 쓰는 `generate_content.py`가 에이전트 파일(`.claude/agents/content-blog-writer.md`)을 읽지 않고 자체 프롬프트("한국 개발자 커뮤니티용 기술 블로그", 리포트 전체를 소재로 3~5개 아이템)를 썼다. 에이전트 파일을 고쳐도 자동 결과물은 안 바뀌는 구조였다.

**바꾼 것과 이유**

- 수집원 확대 (새 시크릿 없이 `GITHUB_TOKEN`과 공개 API만): Claude Code 릴리스·CHANGELOG, 공식 스킬/플러그인 폴더 목록 비교, Anthropic 뉴스·공식 문서 목차(llms.txt) 링크 비교, GitHub 최근 생성/토픽 검색(claude-code, agent-skills, remotion, mcp-server 등), Hacker News(Algolia API), Reddit 공개 JSON.
- 중복 제거 + 재부상: 상태 파일을 `research/state/`에 둬서 기존 봇 커밋 범위(`research/`) 안에서 저장된다. 브랜치 규칙상 봇은 결과물 폴더에만 직접 커밋하므로 `projects/` 아래 대신 여기 둠.
- 점수제: 공식 35 + 스타 증가(7일, 로그) 최대 25 + 언급 최대 20 + 일반 사용자 영향(영상 15·디자인/문서 12·자동화 10…) + 신규/재부상 5. 상위 10개만 싣고 맨 위에 "오늘의 핵심 3줄". 일반 사용자 영향 가중치는 "일반인 블로그 소재"라는 이 파이프라인의 목적을 반영한 것. 가중치는 `config.json`에서 조정.
- 안전장치: 수집 실패는 리포트 상단 "⚠️ 수집 실패"와 Slack에 그대로 표시(조용히 빠지지 않게). 월요일마다 감시 키워드(remotion, video, motion graphics, slides, pptx, google workspace, design, excel) 점검, 바깥 반응이 있는데 최근 7일 리포트에 없으면 ⚠️.
- 스케줄: 주 1회(월) 유지. 사용자가 의도한 설정이다. (개편 때 매일로 바꿨다가 사용자 요청으로 되돌림, 2026-10-14. 사용자 승인 없이 스케줄을 바꾸지 말 것.) 새 소식이 없으면 컨텐츠 생성은 건너뛴다(API 비용 절감).
- 블로그: 독자를 "IT 모르는 30~50대 직장인"으로 바꾸고 한 글 = 한 소식, 6단 구성, SEO 규칙, 사실 확인 규칙을 `content-blog-writer.md`에 넣었다. `generate_content.py`는 이 파일 본문을 시스템 프롬프트로 그대로 읽는다(규칙의 단일 원본).

**버린 대안**
- X(트위터)·유튜브 수집: API 키·유료 플랜이 필요해 보류 (CLAUDE.md "필요한 시크릿" 참고).
- 블로그 글감 선택을 코드로 고정: 일반인 체감 판단은 모델이 더 잘해서, 상위 5개 후보를 주고 에이전트 규칙으로 1개를 고르게 했다.

**확인 못 한 것 (첫 실행 후 확인)**
- (2026-10-14 테스트 실행 run 38508748996에서 실제 호출 확인됨. 'Claude 플랫폼 문서 목차'는 링크 0개, Reddit은 403으로 실패 표시됨)
- 실제 외부 호출은 한 번도 안 해 봤다(작업 환경에 네트워크·시크릿 없음). 검증은 `--dry-run --fixtures`의 가짜 응답으로만 했다.
- `anthropics/claude-plugins-official` 레포, `code.claude.com/docs/llms.txt`, `docs.claude.com/llms.txt`, anthropic.com/news의 링크 형식이 실제와 맞는지. 틀리면 리포트 '수집 상태'에 실패로 찍힌다.
- Reddit 공개 JSON이 GitHub Actions IP에서 막히는지(막히면 실패로 표시됨 → OAuth 앱 필요).
- 첫 실행은 기준선 저장이라 공식 목록 '새 항목'이 0개로 나오는 게 정상이다.

### 2026-10-14 — v2.1: 글감 선별 기준 (사소한 릴리스가 핵심 3줄을 독식하던 문제)

**계기 (테스트 실행 Actions run 38508748996 결과)**
- 오늘의 핵심 3줄이 전부 anthropics/claude-code 릴리스(v2.1.286, v2.1.299, v2.1.292)였고, 상위 10개도 전부 릴리스였다.
- 블로그 글감으로 "확인창에 '5개 중 2개' 숫자가 표시된다"(v2.1.286 첫 줄 "Added a count such as "2 of 5" to the permission prompt")가 뽑혔다.
- 반대로 감시 키워드 remotion·motion graphics·pptx·google workspace·excel은 바깥 반응이 잡혔는데 "⚠️ 리포트 미반영"으로만 끝났다. 상태 파일에 `Vincentwei1021/video-shotcraft`(Remotion 영상 스킬, ⭐11,772) 같은 항목이 있었지만 상위에 못 올라왔다.
- 사용자 기준 문장: **"단순히 화면 개편 이런 건 너무 별로다. 대대적인 기능 업데이트도 아니고 혁신적인 스킬이 나온 것도 아니다."**

**원인 (근거)**
| # | 원인 | 근거 |
|---|---|---|
| 1 | 공식 +35점이 내용과 무관하게 붙었다. 사소한 릴리스도 35+α로 시작해 GitHub 소식을 이겼다 | 리포트 상위 10개 점수 근거가 전부 "공식 +35, 일반 사용자 영향 +10~15, 신규 +5" |
| 2 | 릴리스 본문 전체로 카테고리를 매겨서 한 줄이라도 'video'·'design'이 있으면 영상/디자인 가산(+15/+12)을 받았다 | v2.1.286이 [영상/자동화/에이전트/연동/코딩]으로 태깅, 55점 1위 |
| 3 | 릴리스가 버전별로 따로 올라가 12개 버전이 상위 10칸을 다 차지했다 | 상위 10개 = v2.1.286~v2.1.299 |
| 4 | 감시 리스트는 경고만 하고 점수·후보에는 아무 영향이 없었다 | v2 `watchlist_check()`가 상위 목록이 정해진 *뒤* 실행 |

**바꾼 것**
- `config.json` `value_rules`: 글감 가치(value)를 규칙으로 판정. positive(업무에 새로 쓸 수 있는 일 +10, 자동화·연동 +8, 스킬·플러그인 출시 +8, 새 기능 표현 +5, 요금·모델·정책 +15) / negative(화면 표시·문구·단축키·알림 −12, 설정·환경변수·옵션 −10, 버그 수정·안정성·소폭 성능 −15, 내부·개발자 전용 −10). 출처 가산(공식 스킬 폴더 새 항목·Anthropic 뉴스 +12), 인기 가산(7일 스타 +1000 → +12 등). **value ≥ `min_value`(10)인 항목만 후보**(상위 목록·핵심 3줄·블로그 후보). 순위 = 중요도 + value.
- 릴리스 묶음: 이번 주기에 처음 본 릴리스(+CHANGELOG)를 하나로 묶어 What's changed bullet 한 줄씩 판정, 글감급 줄만 후보(최대 3줄, 핵심 3줄에는 1칸까지 — 다른 글감이 모자라면 채움). 글감급이 없으면 리포트·Slack에 "이번 주 릴리스: 글감급 변경 없음(사소한 개선 N건)" 한 줄만. 이미 판정한 릴리스 태그는 상태 파일 `releases_seen`에 남겨 다음 주에 다시 세지 않는다.
- 감시 키워드 승격: 키워드에 걸린 항목은 가산(+10, 뜻이 넓은 design +4·video +8), 감시 검색에서 처음 나온 레포도 후보 풀에 넣는다. 인지도(스타 300·7일 +100·언급 50 중 하나)가 모자라거나 설명이 짧으면 "확인 필요" 표시 + 순위 감점(−8). 감시 키워드에 안 걸린 비공식 항목은 인지도 미달이면 탈락.
- 블로그·인스타 에이전트: 글감이 사소하면 글 대신 `SKIP: <사유>` 한 줄. `generate_content.py`가 감지해 파일을 안 만들고 인스타 호출도 생략, `content/YYYY-MM-DD-skip.txt` → Slack "이번 주는 글감 없음(사유)". 사실 고정 규칙(소스에 없는 위치·날짜·수치·동작 금지, 날짜는 소스 발표일만), 이미지는 `[이미지 제안: …]`, 인스타는 블로그 초안을 함께 받아 같은 예시·수치를 쓴다.
- 새 LLM 호출·모델·스케줄·워크플로 입력·Slack 전송 방식은 바꾸지 않았다 (사용자 설정).

**버린 대안**
- *LLM으로 글감 가치를 따로 판정*: 정확하겠지만 새 유료 호출(비용 구조 변경)이라 사용자 승인 사항. 규칙 기반 1차 거르기 + 기존 블로그 호출 안의 SKIP 판단으로 대신했다.
- *공식 가산점(+35)만 낮추기*: 사소한 릴리스가 덜 이기긴 하지만, "Haiku 새 모델·요금" 같은 큰 공식 변경까지 같이 묻힌다. 내용(줄 단위)으로 가르는 쪽을 택했다.
- *릴리스를 통째로 수집에서 제외*: 요금·모델·새 기능 같은 ④·① 글감이 릴리스 노트에서 나온다. 묶어서 줄 단위로 거르는 쪽을 택했다.
- *감시 키워드 항목을 무조건 핵심 3줄에 고정*: 'design'·'video'처럼 넓은 키워드는 엉뚱한 레포도 걸린다. 가산점 + 글감 판정을 똑같이 통과해야 오르게 했다.

**오프라인 재평가 (오늘 실제 데이터, 근사)**
- 상태 파일·latest-top.json에는 릴리스 본문이 300자까지만, 레포는 생성일·언급 수 없이 남아 있어 근사치다(스타 증가량 0으로 둠).
- 결과: 릴리스 12개 → 글감급 2줄(Claude Haiku 5.5 새 기본 모델·요금, Claude Mods), 사소한 개선 13줄. 확인창 "2 of 5"는 −12로 탈락.
- 새 핵심 3줄: ① Claude Haiku 5.5 (릴리스 v2.1.293) ② Vincentwei1021/video-shotcraft (Remotion 영상 스킬) ③ rehan-remade/universal-modder. 상위 10개에 OpenMontage·motion-video-kit·googleworkspace/cli·frontend-slides 등 영상·문서 소식이 들어온다.

**확인 못 한 것**
- 규칙은 영어 릴리스 노트 문구 기준으로 만들었다. 새 표현이 나오면 `value_rules` 패턴에 추가해야 한다(리포트 "글감 미달로 뺀 항목"에서 확인).
- 실제 실행에서 감시 검색 결과가 후보에 몇 개나 들어오는지, `min_value` 10이 적당한지는 다음 월요일 실행 결과로 조정해야 한다.

### 2026-10-27 — v2.2: 대형 발표 우선 + 업계 소식 수집 + 짧은 글

**계기 (사용자 피드백)**
1. "블로그 글이 너어무 길다. 카드뉴스도 줄여."
2. "주제가 너무 쓰잘데기 없다. 한 가지 큼직한 주제에 집중해야 한다." 2026-10-26 리포트 핵심 3줄이 lemo-opuscar·huashu-motion·RuView(중국어 영상 레포 등)였다.
3. "지난주 Claude Duet이 나왔다고 경쟁 계정들이 다 같이 홍보하는데 여기선 1도 없었다. GPT Terra 나온 것도 못 발견했다."

**원인 (근거)**
| # | 원인 | 근거 |
|---|---|---|
| 1 | Anthropic 뉴스 수집이 처음부터 기사를 하나도 못 읽고 있었다. anthropic.com/news는 기사 목록이 href가 아니라 페이지 안 JSON(`"slug":{"current":...}`)에 있어서, href 패턴은 메뉴·분류 링크 26개만 잡았다 | 10-26 리포트 '수집 상태' "Anthropic 뉴스 성공 0건, 전체 26개". 상태 파일 `links.anthropic_news` 26개가 전부 /news/policy, /news/product 같은 메뉴 링크. 같은 페이지 JSON에는 기사 88개(제목·발표일·분류 포함) |
| 2 | 신제품 출시 글은 anthropic.com/news 기사 목록에 없을 수 있다. Duet은 10-21 공개됐는데 그 페이지 JSON 기사 목록엔 없고, 사이트 메뉴에 `claude.com/product/claude-duet` 링크로만 있었다 | 2026-10-27 페이지 확인. 최근 기사는 연구·정책 글뿐 |
| 3 | 경쟁사(OpenAI·Google) 소식을 보는 수집원이 아예 없었다. HN 키워드도 claude code·anthropic·remotion 등 5개뿐 | config.json `community.hn_keywords` |
| 4 | 순위가 "스타 급증 + 영상 카테고리" 점수라 스타 많은 레포가 공식 발표(35점)를 이겼다 | 10-26 상위 10개 전부 GitHub 레포, 85~89점 |

GPT Terra: 확인해 보니 실제 공개된 건 GPT-5.6 Terra(2026-07)다. 파이프라인 시작(09-27) 전이라 원래 잡을 수 없었다. GPT-6 Terra는 2026-10-27 기준 공식 발표를 찾지 못했다(소문 단계). 다만 원인 3 때문에 앞으로의 경쟁사 신모델도 못 잡는 구조였던 건 맞다.

**바꾼 것**
- `collect_articles`: anthropic.com/news의 JSON 기사 목록(제목·발표일·분류)을 읽는다. 최근 `lookback_days` 안 + `articleType` news만(연구 논문 제외).
- `claude_products` 링크 감시: 사이트 메뉴의 `claude.com/product/*`에 새 페이지가 생기면 신제품. **첫 실행은 기준선이라 Duet은 소급해서 잡히지 않는다.**
- `industry_feeds`: OpenAI 뉴스·Google AI 블로그·DeepMind 블로그 RSS. 제목이 대형 발표 패턴(introducing·launch·새 모델·출시 등)에 맞는 글만.
- HN `hn_major_keywords`(claude·openai·chatgpt·gpt·gemini): 300점 이상만 → 출처 `hackernews_major`.
- `value_rules.major`: 위 출처의 대형 발표는 +30이고, **순위에서 점수와 무관하게 맨 위**(select_top 정렬 키 `(major, score)`). 리포트·Slack에 🔥대형 발표 표시.
- `fold_launch_coverage`: 새 제품 페이지와 같은 이름을 다룬 HN·업계 글은 한 항목으로 합친다(한 소식이 핵심 3줄 두 칸을 먹지 않게).
- 블로그: 1,500~2,500자 → **700~1,100자**, 섹션 ⑥ 한 줄 요약 삭제, FAQ 3→2, 이미지 제안 1~2개. 주제 고르는 기준을 "① 대형 발표(경쟁사 포함) ② 공식 기능·스킬 ③ 유명 오픈소스(대형 발표 없을 때만)"로 바꿨다.
- 인스타: 최대 10장 → **5~6장**, 슬라이드 35자, 캡션 300자, 해시태그 6~8개.
- `generate_content.py`: max_tokens 6000/3000 → 3000/2000(짧아진 글 기준, 비용 감소). 프롬프트에 major 우선·길이 한 줄.
- 회귀 케이스 ④ `fixtures/case4_big_launch_vs_repos.json` 추가. case1·dry_run_sample은 새 수집원 키(page::claude_products, feed::, JSON 기사)를 넣었다(기대 결과는 그대로).

**버린 대안**
- *Google News RSS로 "경쟁 계정들이 다루는 화제" 직접 측정*: 같은 소식이 매체 수만큼 중복으로 들어와 묶는 로직이 따로 필요하다. 이번엔 공식 블로그 RSS + HN 고득점으로 대신했다. 그래도 놓치면 다음 후보.
- *X·유튜브·인스타 경쟁 계정 직접 감시*: 유료 API·키가 필요(사용자 승인 사항).
- *대형 발표에 점수만 크게 주기*: 스타 점수 상한과 계속 줄다리기가 된다. 정렬 우선순위로 분리했다.

**같은 날 추가 (사용자 "다 해")**
- `collect_articles`를 정규식 → JSON 객체 통째 읽기로 바꿨다. 출시 글(예: "Introducing Claude Opus 5.5")은 필드 순서가 알파벳순이라 정규식이 놓쳤다. 88개 → 110개. 놓쳤던 것 중에 "Anthropic files S-1 with the SEC for proposed IPO"(10-26), "Donating Agent Skills to the Agentic AI Foundation"(10-22)이 있었다. 출시 글은 `/claude-opus-5-5`처럼 루트 경로라 페이지 안 링크로 경로를 정한다.
- `source_bonus.anthropic_news` 12 → 0: 기사 수집을 고치니 사무소 개소·이사 선임 같은 회사 소식이 2주에 7개 들어와 후보를 채웠다. 출시·새 모델·상장(IPO) 글만 major로 +30.
- `enrich_majors`: 상위 대형 발표(최대 3개)에 ① 원문 페이지 발췌 1,500자(`detail`) ② Google 뉴스 한국어 RSS로 최근 7일 국내 기사 수(`kr_news`, 1건당 +1점, 최대 +20)를 붙인다. ①은 블로그가 "공식 페이지에서 확인하세요"로만 채워지던 문제, ②는 "경쟁 계정들이 다 같이 다루는 소식"을 재는 신호다. 대형 발표끼리는 국내 기사가 많은 쪽이 먼저.
- `generate_content.py` 사실 범위에 detail을 소스로 추가, kr_news는 본문에 숫자로 쓰지 않게 했다.

**이 브랜치 실제 실행 결과 (2026-10-30, Actions run 40989617677, watchlist=true)**
- 핵심 3줄: ① GPT-6.1 Terra(국내 기사 58건) ② Gemini 4 Carbon(16건) ③ Anthropic S-1(IPO). 10-26의 중국어 영상 레포 3줄과 비교하면 경쟁 계정들이 다루는 주제로 바뀌었다.
- 수집 상태: OpenAI RSS(글 1,337개)·DeepMind RSS·Google AI 블로그·Google 뉴스 RSS·Anthropic 기사(107개) 모두 성공. 원문 발췌는 openai.com이 HTTP 오류로 실패, 나머지 성공.
- 카드뉴스는 6장·캡션 약 270자·해시태그 7개로 새 기준에 맞았다. 원문 발췌 덕에 공식 수치가 들어갔다.
- **문제 2개를 찾아 고쳤다**: (1) 같은 소식이 출처별로 따로 올라감 — GPT(HN+RSS), Gemini(HN+DeepMind+벤치마크 기사)가 상위 10칸 중 5칸. → `fold_same_story`로 일반화(기준 항목 우선순위 `fold_anchor_order`, 이름 포함 또는 같은 URL이면 합침). (2) OpenAI 고객 사례 글("CodeRabbit helps… with GPT-6.1")이 모델 이름 패턴에 걸려 6~9위. → `major.exclude_patterns`. 회귀 케이스 ⑤ `case5_competitor_models_dedup.json`이 이 상황을 재현한다.
- 실행이 브랜치에 남긴 봇 커밋(리포트·상태)은 revert했다. 머지되면 월요일 정기 실행이 이 소식들을 '이미 다룸'으로 건너뛰기 때문이다.

**확인 못 한 것**
- (해결) 업계 RSS·Google 뉴스 주소는 위 실제 실행에서 모두 성공 확인.
- 블로그 초안 전체 길이는 Slack에 앞부분만 올라가서 확인하지 못했다. 다음 실행에서 content/blog 파일 길이를 확인할 것.
- anthropic.com/news JSON 구조는 2026-10-27 실제 페이지로 확인했다. 구조가 바뀌면 "기사 0개" 실패로 찍힌다.
- 원문 발췌는 HTML 글자를 그대로 잘라 쓴다. JS로만 그려지는 페이지면 발췌가 메뉴 글자 위주일 수 있다.

### 2026-11-26 — 6주 연속 실패한 수집원 2개 + thinking 실패 수정

**계기**
- 사용자 요청: "트렌드모니터 관련 에러와 막힌 소스를 미리 손봐 달라". 10-14부터 11-23까지 일곱 번의 리포트에 매번 같은 두 소스가 실패로 찍혀 있었고, 11-02 실행은 컨텐츠 생성 단계에서 워크플로가 죽었다.

**원인 (근거)**

| # | 증상 | 원인 | 근거 |
|---|---|---|---|
| 1 | `Claude 플랫폼 문서 목차` — `RuntimeError: 링크 0개` (10-14, 10-19, 10-26, 11-02, 11-09, 11-16, 11-23) | 개발자 문서가 `docs.claude.com` → `platform.claude.com`으로 이전. `docs.claude.com/llms.txt`는 여전히 200으로 응답하지만 안의 링크가 전부 `platform.claude.com/docs/en/*.md`라서 옛 패턴(`\((https://docs\.claude\.com/[^)\s]+)\)`)이 한 개도 못 잡았다 | 2026-11-26 실제 응답 확인: 109KB, 링크 966개(영어 965 + `llms-full.txt` 1), `docs.claude.com` 링크 0개 |
| 2 | `Reddit` — `HTTPError: 403 Client Error: Blocked for url: https://www.reddit.com/r/ClaudeAI/top.json` | Reddit이 데이터센터 IP를 네트워크 단위로 막는다. UA·엔드포인트 문제가 아니다 | 403 본문이 "You've been blocked by network security. To continue, log in to your Reddit account or use your developer token". 프로젝트 UA와 브라우저 UA, `www`/`old`/`api.reddit.com`, `.json`/`.rss` 모두 403 또는 429 |
| 3 | 11-02 실행: `RuntimeError: 응답에 text 블록이 없습니다. content types: ['thinking']` → 워크플로 실패 | `claude-opus-5`는 adaptive thinking이 기본 켜짐이고 끌 수 없다. thinking 토큰도 `max_tokens`에 포함되므로, 한도(3,000)를 thinking이 다 쓰면 text 블록 없이 `stop_reason: max_tokens`로 끝난다 | 응답 47초 만에 종료된 traceback, `stop_reason` 미기록. Anthropic 문서 "Thinking"·"Troubleshooting thinking"의 `stop_reason: max_tokens` 항목 |

**바꾼 것**
- `config.json` `link_watch.claude_docs`: URL `https://platform.claude.com/llms.txt`, 패턴 `\((https://(?:platform|docs)\.claude\.com/docs/en/[^)\s]+)\)`(영어 문서만). 2026-11-26 실제 수집 965개 확인. **첫 실행은 기준선 저장이라 그 주에는 '새 페이지' 0개가 정상**이다.
- `collect_links` 이름 규칙: `.md`를 떼고, `overview`·`quickstart`·`home`·`intro` 같은 흔한 이름은 상위 폴더를 붙인다(`…/agent-skills/overview.md` → `Agent Skills / Overview`). claude_code_docs도 같은 규칙이라 제목이 `example-new-page` → `example new page`로 보인다(항목 id는 URL이라 중복 제거에 영향 없음).
- Reddit OAuth(선택): `REDDIT_CLIENT_ID`·`REDDIT_CLIENT_SECRET`이 있으면 `www.reddit.com/api/v1/access_token`(client_credentials)로 토큰을 받아 `oauth.reddit.com/r/{sub}/top`을 쓴다. 없으면 지금처럼 공개 JSON을 시도하고, 401/403/429면 "Reddit이 이 실행 환경의 IP를 막았습니다 … 시크릿을 넣으면 OAuth로 수집합니다 (r/… HTTP 403)"로 적는다. **아직 할 일:** Actions에서 쓰려면 ① 저장소 시크릿에 두 값 추가 ② `.github/workflows/claude-code-monitor.yml` monitor 스텝 `env`에 `REDDIT_CLIENT_ID`·`REDDIT_CLIENT_SECRET` 두 줄 추가. ②는 이때 연결된 GitHub App에 `workflows` 권한이 없어 커밋하지 못했다(권한을 주면 다음에 같이 커밋할 수 있다).
- `generate_content.py`: `thinking={"type":"adaptive","display":"omitted"}` 명시(본문만 받는다), `max_tokens` 블로그 16,000·인스타 12,000, `stop_reason: max_tokens`이거나 text 블록이 없으면 한도를 두 배(최대 32,000)로 1회 재시도. 두 번째도 잘리면 `ResponseError`로 명확히 실패해 반쪽 글을 저장하지 않는다. `extract_text`는 text 블록만 이어붙이고(기존 유지) 진단에 `stop_reason`을 넣는다.
- `Fetcher.get`이 `self.session`을 쓰도록 바꿨다(기본값 `requests` 모듈 → 동작 동일). OAuth 경로를 가짜 세션으로 테스트하기 위해서다.
- fixtures `dry_run_sample`·`case1`의 `page::claude_docs`·상태 링크를 새 URL 형식으로 갱신(패턴이 되돌아가면 fixture에서 바로 드러난다).

**버린 대안**
- *Reddit을 RSS(`top/.rss`)로 전환*: 429(레이트리밋)였고 RSS에는 점수·selftext가 없어 `reddit_min_score`(100) 필터와 키워드 집계가 약해진다. 게다가 같은 IP 차단 계열이라 Actions에서 될 보장이 없다.
- *UA 위장·공개 미러(pullpush 등)*: 브라우저 UA로도 403이었고 pullpush.io도 403(Cloudflare). Reddit이 공식적으로 안내하는 경로는 로그인/개발자 토큰뿐이다.
- *`max_tokens`만 낮추기/올리기*: 낮추면 더 자주 잘리고, 올리기만 하면 재시도 없이 같은 실패가 남는다. 잘림 감지 + 재시도를 같이 넣었다. `effort`를 낮춰 thinking을 줄이는 방법은 글 품질·비용 기준을 바꾸는 일이라 사용자 판단으로 남겼다.

**검증 (2026-11-26, 로컬)**
- `py_compile` 통과. fixtures ①~⑤ + dry_run_sample 6개 모두 exit 0, 수정 전 출력과 diff는 문서 제목 한 줄(`example new page`)뿐.
- 실제 네트워크로 `claude_docs` 수집: 965개, 전부 `platform.claude.com/docs/en/…md`. 새 링크 1개만 남긴 상태로 '새 페이지' 감지·제목 규칙 확인.
- Reddit: 자격증명 없이 실제 403 → 안내 메시지 확인. OAuth 경로는 가짜 세션으로 토큰 발급→`oauth.reddit.com`→Bearer 헤더→항목·키워드 집계까지 확인.
- `generate_content.py`: thinking만 온 응답→재시도→정상, 두 번 다 잘림→에러, text 여러 블록→thinking 제외, tool_use만→재시도 불가 에러. (`--dry-run` 프롬프트·SKIP 경로도 확인)

**확인 못 한 것**
- 실제 Reddit OAuth 호출(자격증명 없음), 실제 Anthropic 호출(API 키 없음). 16,000이 적정한지는 다음 실행 로그의 "응답 N자 (출력 토큰 N)"으로 확인할 것.
- Reddit을 계속 쓸지 여부는 사용자 결정(앱 생성 + 시크릿 2개). 넣지 않으면 리포트에 실패 한 줄이 계속 남는다(의도된 표시).

### 2026-11-26 — 확인만 하고 고치지 않은 것
- **월요일 리포트가 두 번 생성된다.** 같은 날짜 리포트를 ①클라우드 세션(커밋 작성자 `Claude <noreply@anthropic.com>`, 09:09~09:12 KST)과 ②GitHub Actions(예정 09:00 KST, 실제 13:19~16:10 KST)가 각각 만든다. Actions 스케줄 실행이 cron(00:00 UTC)보다 4~7시간 늦게 시작해서(00:00 UTC는 GitHub 스케줄이 가장 몰리는 시각) ②가 ①의 결과·상태 파일을 덮어쓴다. Anthropic API 호출도 두 번이다. ①이 무엇으로 도는지(파이 스케줄 태스크·Cowork 등)는 이 레포 밖이라 확인하지 못했다. 스케줄 변경은 사용자 승인 사항이라 손대지 않았다.
- **원격 브랜치 3개**: `claude/charming-tesla-cypq91`은 master에 완전히 포함, `claude/agent-dev-references`(PR #2)·`claude/cc-monitor-big-news`(PR #1)는 내용이 master에 squash 머지됨. 셋 다 지워도 되는 상태지만 삭제는 사용자 결정.

### 2026-11-27 — Reddit 제거, Hacker News로 교체

**계기**
- 사용자 요청: "Reddit 대신 Hacker News로 채워봐". 2026-11-26에 Reddit OAuth(선택)를 넣어 두었지만, 쓰려면 사용자가 직접 ① Reddit 앱 생성 ② 저장소 시크릿 2개 추가 ③ 워크플로 env 2줄 추가(workflows 권한 필요)를 해야 했다. 도구 하나 때문에 사용자에게 계속 관리 부담이 남고, 시크릿을 넣지 않으면 리포트에 실패 한 줄이 영원히 남는다.
- Hacker News는 Algolia 공개 API(`hn.algolia.com/api/v1/search`, `search_by_date`)라 키가 필요 없고, 2026-10-27 이후 `hackernews_major`(업계 300점 이상)로 이미 잘 동작하고 있었다.

**바꾼 것**
- Reddit 수집을 전부 걷어냈다: `collect_reddit()`, `Fetcher`의 `reddit_client_id/secret`·`reddit_token()`·`reddit_oauth`, `REDDIT_UA`/`REDDIT_BLOCK_HINT`, `main()`의 `REDDIT_*` env 전달, 감시 표의 `Reddit(주간 상위)` 열과 `row["reddit"]`(경고 신호에서도 뺐다), `config.json` `reddit_subs`/`reddit_min_score`, fixture의 `reddit::*` 키.
- `collect_hn` 확장 — Reddit이 하던 '서브레딧별 인기 글' 자리를 HN이 대신하도록:
  - 최근 7일 창을 ① 최신순(`search_by_date`, 100건) ② 인기순(`search`, 100건) 두 번 본다. ①의 `nbHits`는 예전처럼 '이번 주 그 키워드 글 수'(키워드 급증·감시 판정용)로 쓰고, ②는 인기순 목록에 밀린 고득점 글을 보탠다.
  - **포인트 `hn_min_points`(50)와 댓글 `hn_min_comments`(10)을 둘 다 넘은 글만** 후보. 댓글 기준을 둔 이유: 댓글 0개짜리 링크는 '토론'이 아니다. Algolia `numericFilters`로 한 번, 코드에서 한 번 더 건다.
  - 같은 글이 두 경로·여러 키워드에 걸려도 **한 번만** 센다(수집기 안에서 `objectID` 기준 합치, mentions를 두 번 더하지 않는다).
  - 항목에 `points`·`comments`·`discussion_url`을 넣고, 커뮤니티 글 요약을 `HN N점 · 댓글 M개`로 바꿨다(예전 `HN 토론: <url>`).
- `judge_value`의 '설명 부족(확인 필요)' 판정에서 HN 글(`kind=community`)은 뺐다. 예전 요약이 `HN 토론: <url>`로 30자를 넘겼는데 `HN 400점 · 댓글 120개`로 줄자 HN 글이 전부 '확인 필요'로 찍혔다. HN 글은 제목이 곧 내용이라 요약 길이는 근거가 아니다.
- 리포트: Reddit 열이 빠진 감시 표 자리에 **"커뮤니티 반응 (Hacker News, 최근 7일)"** 섹션(포인트 순 상위 5개, 링크는 HN 토론)을 넣었다. 항목 상세에는 `HN 반응: 포인트 N · 댓글 M개`. `latest-top.json`의 top 항목에 `points`·`comments`·`discussion_url` 추가(기존 키는 그대로라 `generate_content.py`·`slack_notify.py`는 손대지 않았다).
- 워크플로 파일은 **바꾸지 않았다**. Reddit env 2줄은 master에 들어가지 않았고(workflows 권한), 이제 필요도 없다. 로컬에 미커밋으로 남아 있던 그 2줄도 되돌렸다.

**검증 (2026-11-27, 로컬)**
- `py_compile` 통과. fixture 6종(dry_run_sample ①~⑤) 전부 exit 0. 2026-11-26 버전과 출력 diff는 의도한 것만: Reddit 3건이 빠지고 HN 인기순 글 2건이 들어오면서 상위 6 → 5개, HN 요약 문구, 새 HN 섹션, 문구(HN/Reddit → Hacker News).
- 실제 네트워크 `--dry-run`(GITHUB_TOKEN 없이): **실패 소스 0개, 수집 297건, Hacker News 36건 수집**(키워드 10개 · 포인트 50+/댓글 10+, 건수는 실행 시점에 따라 달라진다). HN이 상위 10개 중 4건(Anthropic IPO·GPT-6/6.2 관련)과 새 '커뮤니티 반응' 섹션 상위 5개를 채웠다.
- `--dry-run --watchlist`로 감시 표 5열(Reddit 열 빠짐) 렌더링 확인.

**확인 못 한 것**
- Actions(인증된 `GITHUB_TOKEN`)에서의 실행은 못 돌렸다. 로컬에서는 `gh auth token` 값이 GitHub API에 401로 거절되고 익명 호출만 통과해, GitHub 검색 15개 중 6개가 레이트리밋으로 실패했다(레이트리밋이지 코드 문제가 아니다 — Actions에서는 토큰이 붙어 정상).
- 50포인트·10댓글이 적정한지는 몇 주 돌려 봐야 한다. 후보가 너무 적으면 `config.json` `community.hn_min_points`/`hn_min_comments`를 내리면 된다.
- 남은 품질 이슈(이번에 고치지 않음): 같은 소식이 HN과 OpenAI RSS에 동시에 올라와 상위에 두 칸을 차지하는 경우가 있다(예: `GPT-6 models demonstrate intrinsic protein-design capabilities`). `fold_same_story`는 제목에서 제품·모델 이름(4단어 이내)을 뽑아 합치는데, 긴 문장형 제목은 이름이 안 뽑혀 합쳐지지 않는다. URL이 같은 경우까지 합치도록 넓히는 게 다음 후보.

### 2026-11-27 — 워드프레스 자동 발행 (글이 실제 블로그에 올라감)

**계기**
- 사용자 요청: "이제 자동으로 수집해서 블로그 글 쓰는 거를 올려봐". 지금까지 블로그 초안은 `content/blog/`에만 생기고 Slack 스레드로 전달될 뿐, 블로그에는 사람이 직접 복사해 붙여야 했다.

**사용자가 정한 것 / 내가 판단한 것**
- **사용자 결정: "바로 공개하고"** — 자동 발행의 기본 상태는 `publish`(공개). 내가 제안한 기본값은 `draft`(초안)였고, 사용자가 공개를 택했다. `--status draft`는 수동용으로 남겨 뒀다. 공개로 돌리면 그 주 글이 사용자 확인 없이 블로그에 올라가고, 검색·구독자에게 노출된다는 점은 이 결정에 포함된 것으로 본다.
- 내 판단 ① 업로드는 **Pickle 예약 액션**(`📮 주간 블로그 글 워드프레스 발행`)이 맡는다. 워크플로 안에서 올리는 쪽이 더 단순하지만, 이 환경의 GitHub App에 `workflows` 권한이 없어 ① 워크플로 파일 수정(스텝 추가)이 remote에서 거부되고 ② `actions/secrets` 등록도 403(`Resource not accessible by integration`)이다. 사용자가 github.com 웹에서 시크릿 등록 + YAML 붙여넣기를 해야 하는 방식은 "자동으로 되게 해"라는 요구와 맞지 않아, **사용자가 아무것도 하지 않아도 되는** 예약 액션 쪽으로 정했다.
- 내 판단 ② 예약 실행은 **발행 전용 클론**(`/workspace/repos/experiment-publish`)만 `git fetch && git reset --hard`로 되돌린다. 작업 사본(`/workspace/repos/experiment`)을 되돌리면 그때 다른 작업 중인 변경이 날아가기 때문. `git clean`은 쓰지 않는다.
- 내 판단 ③ 자동 발행은 **최근 8일 안의 글만** 대상으로 한다(`--max-age-days`, 기본 8). 이 제한이 없으면 Actions가 SKIP인 주에 10월 글 같은 옛 글이 뒤늦게 공개될 수 있다.

**바꾼 것**
- `publish_wordpress.py` 신규: 프론트매터(title·slug·meta_description·tags) 파싱 → 마크다운 HTML 변환(`markdown`) → WordPress REST `posts/new` 업로드. `--dry-run`, `--status draft|publish`(기본 publish), `--file`, `--max-age-days`. 토큰은 `WORDPRESS_ACCESS_TOKEN` 우선, 없으면 토큰 파일(기본 `/workspace/.pickle-secrets/wordpress-earninsu.json`). 토큰은 로그에 찍지 않는다.
- 중복 방지: 업로드 전 `/sites/{site}/posts/?status=any`로 최근 글을 받아 **같은 슬러그 또는 같은 제목**이면 건너뛴다(휴지통은 제외). 월 19:00·화 08:00 두 번 돌아도 한 번만 올라간다.
- `generate_content.py`: 블로그 글을 `content/blog/`에 쓰면서 같은 내용을 `research/content/{날짜}-blog.md`에도 저장. 워크플로가 `git add research/`만 하므로 이 사본이 커밋되어 발행 입력이 된다(동시에 주간 글의 커밋 기록).
- `requirements.txt`에 `markdown` 추가. `scripts/publish_latest.sh`(워크스페이스, 레포 밖)는 발행 전용 클론을 최신 master로 맞추고 스크립트를 호출한다.

**검증 (2026-11-27, 로컬)**
- `py_compile` 통과. `monitor.py --dry-run`(fixture 전체)·`generate_content.py --dry-run` 회귀 확인.
- 예시 글(2026-11-16 인스타 카드뉴스 원문, 제목에 `[테스트]`)으로 **실제 공개 발행**: ID 48 → `https://earninsu.wordpress.com/2026/11/27/test-wp-auto-publish-check/`. 같은 파일로 다시 실행 → "건너뜀: 이미 올린 글입니다 (ID 48…)" 확인. 확인 후 휴지통으로 옮겼다(status `trash`, 그 URL은 바로 404) — 블로그에 테스트 글이 남지 않게 했다.
- **Actions 엔드투엔드 확인 (2026-11-27 수동 실행)**: `gh api -X POST repos/g8428/experiment/actions/workflows/claude-code-monitor.yml/dispatches -f ref=master`가 **403이 아니라 성공**했다(run 45856468147, 머지 커밋 d92771d, 모든 스텝 success). 그 실행이 `research/content/2026-11-27-blog.md`를 커밋한 것을 확인(`generate_content.py` 사본 저장이 Actions에서도 동작). 이어서 예약 액션이 쓰는 경로(`bash /workspace/scripts/publish_latest.sh`)로 **실제 공개 발행**: ID 50, `https://earninsu.wordpress.com/2026/11/27/gpt-6-protein-design/` (제목 "GPT-6, 단백질까지 설계한다고요?", 태그 6개·발췌 반영). 다시 실행하면 "건너뜀(중복)", 올릴 글이 없을 때는 "올릴 새 글 없음" + exit 0 확인.
- **알아 둘 것: 블로그 사이트가 아직 공개 전(coming soon) 상태다** — API 기준 `is_coming_soon: true`, `launch_status: "unlaunched"`, `blog_public: 0`. 그래서 글이 publish 상태여도 방문자에게는 "곧 공개됩니다" 화면이 보인다. 사이트 공개(Launch)는 사용자 결정이라 건드리지 않았다.
- `--dry-run`은 업로드 없이 대상·중복 여부만 출력하고 exit 0.

**확인 못 한 것 / 남은 것**
- 스케줄(월 19:00·화 08:00 KST)이 실제로 그 시각에 도는지는 이번 실행으로 확인할 수 없다(정의만 준비, 등록은 메인 에이전트가 한다).
- Actions가 13~16시로 밀려 도는 주에 월요일 19:00 실행이 그 주 글을 못 잡으면 화요일 08:00이 잡는다. 둘 다 그 전에 끝나지 않은 주는 다음 주에 잡힌다(최근 8일 제한 때문에 옛 글이 뒤늦게 올라가지는 않는다).
- 나중에 워크플로 권한이 생기면 "블로그 + 인스타 컨텐츠 생성" 스텝 뒤에 `pip install markdown && python projects/claude-code-monitor/publish_wordpress.py --status publish` 스텝과 `WORDPRESS_ACCESS_TOKEN` 시크릿을 넣어 Actions 안에서 바로 발행할 수 있다(스크립트는 그대로 쓴다).

### 2026-11-27 — 같은 뉴스가 상위 두 칸을 먹지 않게 (중복 합치기 확장)

**계기**
- 사용자 요청: "중복없도록 해줘". 2026-11-27 리포트 상위 10개에서 #2(Hacker News)·#4(OpenAI 뉴스)가 같은 'GPT-6 단백질 설계' 글이었다.

**원인 (근거)**
| # | 원인 | 근거 |
|---|---|---|
| 1 | 기존 `fold_same_story`는 **제목에서 제품·모델 이름을 뽑아**(`major_name()`, 4단어 이내) 이름이 겹치는 글만 합췄다. 문장형 제목은 이름이 안 뽑혀(7단어) 두 항목 다 기준(anchor)이 되지 못했다 | 두 항목 모두 `major_name()` → `None`. `is_major_title()`은 `\bgpt-?\d` 패턴에 걸려 True |
| 2 | 같은 기사 판별이 anchor 안에서만 돌았다. URL 비교(`norm_url`)는 anchor가 있을 때만 쓰이고, 끝 슬래시만 다른 URL(`...capabilities/` vs `...capabilities`)은 anchor가 없으면 비교조차 안 됐다 | 2026-11-27 리포트 #2 `openai.com/index/...capabilities/`, #4 `...capabilities` |
| 3 | 상태 파일은 항목 `id` 기준이라, 같은 글이 두 `id`(`hn:50634658`, `feed:...`)로 들어오면 둘 다 '신규'로 판정되고 둘 다 상위에 올랐다 | `research/state/claude-code-monitor.json`에 두 id가 모두 reported |

**바꾼 것**
- `fold_same_story()`를 2단계로 나눴다: **① `fold_same_article()`** (같은 기사) → **② `fold_same_major()`** (같은 모델을 다룬 다른 기사). 기사 단위로 먼저 합쳐야 ②에 남는 후보가 줄어든다.
- `fold_same_article()` — 이름 추출 없이 같은 기사를 합친다.
  - 정규화 URL이 같음: `norm_url()`이 http/https·`www.`/`m.`·`#조각`·추적 파라미터(`utm_*`, `ref`, `fbclid` …)·끝 슬래시를 지운다.
  - 제목이 사실상 같음: `story_key()`가 출처 라벨(`[OpenAI 뉴스]`)·문장부호·대소문자를 지우고 비교(2단어·12자 이상만).
  - 한 제목이 다른 제목을 통째로 품음: 짧은 쪽 4단어 이상 & 단어 다중집합이 부분집합(예: 사이트 이름·설명이 붙은 재보도).
  - 합치는 건 `kind`가 `community`/`industry`/`official`인 항목만(레포·릴리스 줄은 기사가 아니다).
- `_fold_into()`로 합치기 로직을 하나로 모았다. 남길 항목은 `_keeper_key()` 순: `fold_anchor_order`(공식 → 업계 블로그 → HN) → 언급 많은 쪽 → 공식 표시. 합친 뒤에도 **HN 포인트·댓글·토론 링크를 남기므로**(`points`/`comments`/`discussion_url`) 공식 링크가 남아도 "HN 반응" 줄과 '커뮤니티 반응' 표에서 그 토론을 볼 수 있다. 같은 기사(URL·제목이 같음)를 합칠 때는 요약에 '관련 보도' 문구를 붙이지 않는다(같은 글이라 중복 표기).
- `fixtures/case6_same_article_sentence_title.json` 추가 — 2026-11-27 실제 제목·URL로 같은 상황을 재현. 같은 주의 다른 GPT-6.2 소식 2건(코드골프 벤치마크·사용량 제한)과 Shirudo(`utm_*`만 다른 HN 링크)도 같이 넣어, 안 합쳐져야 할 것이 안 합쳐지는지 본다.

**검증 (2026-11-27, 로컬)**
- `py_compile` 통과. fixture 7종 전부 exit 0.
- 새 fixture를 **이전 코드(HEAD 8156930)와 비교**: 이전엔 '단백질 설계'가 #1·#4, Shirudo가 #2·#6으로 6개 → 지금은 4개(각 소식 한 칸, 공식 링크 유지). 코드골프·사용량 제한은 그대로 따로 남는다.
- 기존 케이스 회귀: case1·2·3+`dry_run_sample` 출력 변화 없음. case4·case5는 의도한 차이만 — 같은 기사로 합쳐질 때 '관련 보도' 문구가 빠지고, 대신 합쳐진 항목에 "HN 반응"(포인트·댓글·토론 링크) 줄과 '커뮤니티 반응' 표 줄이 생겼다(전에는 HN 쪽 정보가 사라졌다).
- **실제 네트워크 `--dry-run`**(GITHUB_TOKEN 없이): 수집 282건, 실패 소스 0건. 상위 10개에 '단백질 설계'가 **1칸**(공식 링크 + HN 반응 356점·댓글 97)으로 줄었다. 같은 실행에 합치기 추적을 걸어 보니 **합쳐진 쌍은 이 1건뿐** — 다른 소식을 잘못 합치지 않았다.

**확인 못 한 것**
- Actions 실행은 이번에 안 돌렸다(다음 월요일 09:00 KST 정기 실행 또는 수동 dispatch로 확인). `GITHUB_TOKEN`이 붙어도 합치기 로직은 네트워크와 무관해 결과는 같아야 한다.
- 문장은 다르고 뜻만 같은 재보도(예: 제목을 완전히 바꿔 쓴 국내 기사)는 여전히 합치지 않는다. 억지로 합치면 다른 소식을 지울 위험이 커서, 이름이 겹치는 경우(`fold_same_major`)까지만 본다.

### 2026-11-27 — 블로그 글에 이미지·썸네일 자동 첨부

**계기**
- 사용자 요청: "블로그글이 텍스트밖에 없는데 gpt이미지든 무료소스 이미지든 관련글을 올리거나 인스타 카드뉴스 썸네일을 같이 쓰거나 하도록 해줘". 첫 발행 글(ID 50)에는 이미지가 0개였고, 본문에 `[이미지 제안: …]`·`[내부 링크 제안: …]` 메모가 그대로 남아 공개됐다.

**바꾼 것 (`publish_wordpress.py`)**
- `--image <파일>`(별칭 `--featured-image`): WordPress REST `POST /sites/{site}/media/new`로 미디어에 올려 `ID`·`URL`을 받고, 첫 이미지를 대표 이미지(`featured_image`)로 건다. 여러 번 주면 순서대로 `[이미지 제안: …]` 자리를 치환한다.
- `--image-prompt "<영어 프롬프트>"`: 셸의 `images` 명령으로 먼저 이미지를 만들어(기본 `downloads/blog-{날짜}-{슬러그}.png`) `--image`와 같게 쓴다. 프롬프트 번역·작성은 부르는 쪽(예약 액션)이 맡는다.
- `--image-alt` / `--image-caption`: 이미지 순서대로. 대체텍스트 기본값은 `[이미지 제안: …]` 문구 → 글 제목.
- `[이미지 제안: …]`, `[내부 링크 제안: …]` 작성자 메모는 발행 시 지운다(마크다운 단계 + HTML 단계 두 번).
- `[이미지 제안: …]`가 없으면 첫 문단 뒤(=첫 소제목 앞)에 넣는다. 남는 이미지는 같은 자리에 이어 붙인다.
- `--update-post-id <ID>`: 이미 올라간 글의 본문을 **읽어서** 메모만 지우고 이미지 자리에 그림을 넣는다(글자는 건드리지 않음). `--image` 없이 쓰면 메모 정리만.
- `--fill-missing-image`: 중복이라 건너뛸 글이 대표 이미지 없이 올라가 있으면, 그 글에만 이미지를 채운다(새 글은 만들지 않음).
- 미디어 `attrs[]`(media/new)는 WP.com에서 무시돼(alt·title이 빈 채로 올라감) → 업로드 직후 `POST /sites/{site}/media/{ID}`로 title·alt를 한 번 더 맞춘다. 실패해도 본문·대표 이미지는 정상이므로 경고만 찍는다.
- 상태 파일(`/workspace/state/wordpress-published.json`)에 `featured_image`와 업로드한 이미지(id·url·file)를 남긴다. `action`(publish/update/fill-image)도 기록.
- 테스트: `python3 -m unittest projects/claude-code-monitor/test_publish_wordpress.py` (11개, 네트워크 없음).

**검증 (2026-11-27, 실제 블로그)**
- 글 ID 50(`https://earninsu.wordpress.com/2026/11/27/gpt-6-protein-design/`) 수정: `images`로 만든 16:9 일러스트를 media 52로 올리고, 본문 `[이미지 제안: …]` 자리에 `<figure>` 삽입 + 대표 이미지 설정 + `[내부 링크 제안: …]` 제거. 공개 페이지에서 `og:image`, `wp-post-image`(썸네일), 본문 이미지 모두 확인.
- 새 글 경로 엔드투엔드: 테스트 초안(ID 55, `--status draft`)으로 발행 → 대표 이미지·본문 이미지·메모 제거 확인 후 글은 휴지통, 테스트 이미지는 삭제.
- 중복 글에 이미지 옵션을 주면 여전히 "건너뜀"만 하고, 대표 이미지가 없을 때만 `--fill-missing-image` 안내를 찍는다.

**남은 것**
- 워크플로(Actions) 안에서는 이미지 생성(`images`)을 못 쓴다. 이미지가 붙는 것은 Pickle 예약 액션이 이미지를 만들어 `--image`로 넘길 때다.

### 2026-11-30 — 이미 발행한 주제를 다시 쓰지 않게 (중복 주제 제외 필터)

**계기**
- 사용자 요청: "제외하는 필터걸어줘". 2026-11-27에 발행한 `GPT-6, 단백질까지 설계한다고요?`(출처 `https://openai.com/index/gpt-6-models-demonstrate-intrinsic-protein-design-capabilities`)가 2026-11-30 실행에서 같은 기사(1위, 76.7점)로 다시 뽑혀 `research/content/2026-11-30-blog.md`에 거의 같은 글이 또 생성됐다.
- 원인: `monitor.py`의 7일 수집 창과 상태 파일은 "이번 주에 새로 본 소식"만 보므로, 3일 뒤 같은 기사가 다시 화제가 되면 그대로 후보 1위가 된다. `generate_content.py`에는 발행 이력을 보는 코드가 아예 없었다(워드프레스 중복 방지는 슬러그·제목이 같아야 걸러서 다른 제목의 이번 글은 통과했다).

**바꾼 것 (`generate_content.py`)**
- 후보를 고르기 전에 **발행 이력과 출처 URL을 비교해 코드 레벨에서 뺀다**. 대상은 `research/content/*-blog.md`(워크플로가 커밋하는 발행 사본)와 `content/blog/*.md`(생성 원본).
  - URL 비교는 `monitor.py`의 `norm_url`과 같은 규칙(프로토콜·www./m.·#조각·추적 파라미터·끝 슬래시 제거, 소문자). 후보의 `url`·`discussion_url`·`id`(=`feed:<url>`)를 본다. 끝 슬래시만 다르거나 HN 토론 주소만 같아도 같은 소식으로 잡힌다.
  - 경로 없는 사이트 주소(`https://github.com` 등)는 오탐이라 비교에서 뺀다.
- 프롬프트에도 **최근 발행 글 8편의 날짜·제목·main 키워드**와 "같은 사건·같은 발표·같은 제품은 고르지 않는다" 규칙을 넣어 이중 방어한다(URL이 달라도 같은 주제인 경우). 같은 기사를 쓴 다른 날짜의 글은 한 줄로 합쳐 최신 글만 보여준다.
- 후보가 전부 걸러지면 `SKIP: 이번 주 새 글감 없음(모두 기존 발행 주제와 중복)`으로 끝내고 `content/{날짜}-skip.txt`에 같은 사유를 남긴다(Slack은 "이번 주는 글감 없음(사유)"로 보고). dry-run은 파일을 쓰지 않는다.
- 실행 로그에 뺀 후보와 맞닿은 발행 글 출처를 찍는다(`이미 발행한 글과 같은 소식이라 제외한 후보 N개`).

**검증 (2026-11-30, 로컬)**
- 단위 테스트 `projects/claude-code-monitor/tests/test_published_dedup.py` 10개: URL 정규화, 발행 글 파싱(프론트매터 없는 글은 H1), 사본·같은 기사 합치기, url/토론 URL 매칭, 전부 중복일 때 SKIP, `--dry-run` 엔드투엔드(전부 중복 → SKIP, 2위 승격).
- `python3 -m pytest projects/claude-code-monitor/tests -q` 10 passed, `python3 -m pytest -q --ignore=projects/deepcoin_bot` 21 passed, `python3 -m unittest projects/claude-code-monitor/test_publish_wordpress.py` 11 OK. (`projects/deepcoin_bot` 테스트는 이 환경에 pandas가 없어 수집 단계에서 실패 — 이번 변경과 무관)
- 실제 `research/state/latest-top.json`으로 `--dry-run`: 후보 10개 중 1위 GPT-6만 제외(`openai.com/index/gpt-6-…` = 발행 글 11-27 출처) → 2위 `DozenTwelve/Papermorph`부터 5개가 프롬프트에 들어간다.

**남은 것**
- 2026-11-30에 이미 생성된 `research/content/2026-11-30-blog.md`(중복 글)는 이 작업에서 건드리지 않았다. 19:00 발행 예약이 그대로 돌면 중복 글이 블로그에 올라간다(슬러그가 달라 워드프레스 중복 방지에도 안 걸림) — 별도 처리 필요.
- 제목·키워드만 비슷하고 출처 URL이 다른 소식은 코드가 아니라 프롬프트 규칙에 기댄다. 같은 주제가 반복되면 발행 글의 `keywords.main`을 후보 제목·요약과 비교하는 규칙을 추가할 수 있다.

### 2026-12-01 — 인스타 카드뉴스 v3를 master에 통합 (PR #11 + #12 + v3 문법)

**계기**
- 사용자 요청: "카드뉴스 변경점은 확인했고 깃허브 반영해줘". 2026-11-30에 승인한 v3 초안(`instagram-cardnews-preview/out-2026-11-30-papermorph-v3/`, `render_papermorph_v3.py`, `sample-2026-11-30-papermorph-v3.json`)은 작업 환경에만 있었고 레포에는 없었다.
- 열려 있던 PR #11(`claude/cc-monitor-instagram-aggro`, 대화체·보고서체 차단 검증)과 #12(`claude-code-monitor/ig-autopost-v2`, RSS 수집·Playwright 렌더·Slack ✅ 승인 게시)는 둘 다 master와 충돌(`CONFLICTING`, merge base 없음)이었고 서로 설계가 달랐다.

**정한 것 (왜 이 조합인가)**
- **게시 파이프라인은 PR #12 설계를 따른다**: `news_collect.py`(AI 뉴스 RSS → `research/ai-news-{날짜}.md`) → 카드 JSON → 렌더 → Slack 미리보기 + `ig-run:` 표식 → 오너 ✅ → `ig_publish.py`가 `ig-media`(orphan) 브랜치에 JPEG를 올리고 Graph API 캐러셀 게시. 승인 전 이미지는 커밋하지 않는다는 원칙도 그대로다.
- **검증 로직은 PR #11의 것을 v3에 맞춰 이식**: `~했다/…습니다` 보고서체 차단 + 규격 위반 시 1회 교정 요청. 다만 판정 방식을 바꿨다 — PR #11은 정규식 `[가-힣]{1,8}다(?=공백|문장부호|끝)`로 문장 어디서든 잡았는데, `가다 보면`·`였다면` 같은 연결형을 오탐할 수 있었다. 지금은 `cards/schema.py`의 `report_style_hits()`가 문장부호·줄바꿈으로 나눈 **각 문장의 마지막 낱말**만 본다.
- **렌더러는 Playwright(HTML) 대신 Pillow로 v3를 그대로 옮겼다**(`cards/render.py`). v3는 사용자가 픽셀 단위로 확인한 결과물이라 재현이 목표였고, 브라우저 설치(Playwright chromium) 없이 도는 편이 Actions에서 가볍다. 폰트는 Noto Sans KR(OFL) 가변폰트를 `cards/assets/`에 한 번 내려받아 캐시한다(`IG_FONT_PATH`로 대체 가능, gitignore).
- **이미지 수집은 PR #12의 `cards/images.py`를 그대로 재사용**하되, 카드 스펙이 파일 경로 대신 이미지 스펙(`{"kind": "official_og", "url": ...}`)을 받도록 `resolve()`를 추가했다. 순서는 공식 발표 og:image → Wikimedia(CC·퍼블릭 도메인만, 작성자·라이선스 표기) → AI 생성, 언론사 기사 사진 금지.
- **인스타 입력은 블로그가 아니다**(PR #12 설계). 블로그가 `SKIP`이어도 인스타는 AI 뉴스로 계속 만들고, 인스타 생성이 실패해도 `instagram_error`만 남기고 research 커밋·Slack 보고는 진행한다(PR #11 방식 — 워크플로를 죽이지 않는다).
- v3 JSON은 6장을 기본으로 하되 본문 3~4장을 허용하고, 페이지 번호는 장수에 맞춰 계산한다.

**바꾼 것**
- `.claude/agents/content-instagram-writer.md`: v3 문법으로 다시 씀 — 칩 + 흰 제목 2줄(각 14자), 본문 3~4장(shot/shelf/bleed), `body_highlight` 한 곳만(노랑 한 색), **현실 체크 장 필수**, 대화체 3~4줄, 이미지 스펙 규칙, 금지어·이모지·가짜 UI 금지, 출력 JSON 고정 스키마.
- `cards/schema.py`(신규): v3 스펙 검증(표지 2줄·칩·본문 45~190자·강조어 위치·이미지 스펙·해시태그), 말투·금지어 검사, `to_markdown()`, `full_caption()`.
- `cards/render.py`(신규): v3 렌더러. `01.jpg`~`06.jpg` + `card.json` + `contact-sheet.jpg` 출력(v3 TOTAL은 장수에 따라).
- `cards/images.py`(신규, PR #12에서 가져와 `resolve()` 추가), `cards/sample-v3.json`(신규).
- `generate_content.py`: 인스타를 JSON 경로로 교체(검증+1회 교정), 입력을 `ai-news`로, 저장을 `research/content/{날짜}-instagram.json`(커밋) + `content/instagram/{날짜}-instagram.md`(Slack용)로. 블로그 SKIP이 인스타를 막지 않게 바꿈. `published_posts()` 기본값이 임포트 시점 경로에 고정돼 있던 버그도 고쳤다(`test_dry_run_promotes_next_candidate` 실패 원인).
- `news_collect.py`·`ig_publish.py`·`ig_whoami.py`(신규, PR #12), `slack_notify.py`(카드 미리보기 + `ig-run:` 표식, 업로드 실패는 워크플로를 실패시키지 않음).
- `.gitignore`: `cards/out/`(승인 전 이미지)·`cards/assets/`(폰트 캐시).
- `docs/ig-cards-v3-workflow.md`·`docs/ig-cards-v3-workflow.patch`: **워크플로 파일은 이 환경에서 푸시할 수 없어**(GitHub App `workflows` 권한 없음 — 실제로 거부되는 것을 확인) 붙여 넣을 내용을 문서로 남겼다.

**검증 (2026-12-01, 로컬 — 네트워크·API 없이)**
- **스타일 보존**: 승인된 v3 샘플을 새 렌더러로 다시 뽑아 `out-2026-11-30-papermorph-v3/01~06.jpg`와 픽셀 비교 → 6장 모두 평균 차이 0.00, 최대 차이 0 (완전 동일). 즉 이전에 보여준 카드와 같은 결과가 나온다.
- 이미지 스펙 경로 확인: `cards/sample-v3.json`을 실제 렌더 → `repo_og`(GitHub og:image) 수집 성공, AI 이미지는 `OPENAI_API_KEY`가 없어 단색 배경으로 폴백(경고 출력). 6장 + card.json + contact-sheet 생성 확인.
- 테스트: `python3 -m pytest projects/claude-code-monitor/tests -q` → **81 passed**(기존 21 + 스키마 29 + 렌더 3 + 인스타 경로 8 + ig_publish 11 + 뉴스 9 등), `python3 -m unittest projects/claude-code-monitor/test_publish_wordpress.py` 11 OK.
- 워크플로 패치: `git apply --check` 통과 + 적용 후 YAML 파싱 확인(카드 렌더 스텝 10개, 게시 워크플로 6스텝).

**확인 못 한 것**
- 실제 Anthropic 호출로 v3 JSON이 나오는 것 — 이 환경에 API 키가 없어 가짜 응답으로만 검증했다(`tests/test_generate_instagram.py`). 다음 정기 실행(월 09:00) 또는 수동 dispatch로 확인해야 한다.
- 실제 인스타 게시(Graph API) — `IG_ACCESS_TOKEN`·`IG_USER_ID`가 없고, 워크플로도 아직 반영 전이다.
- `news_collect.py`의 피드 목록 — 이 환경에서 외부 RSS를 모두 열어 보지 못했다. 실패한 피드는 리포트에 `실패(...)`로 남고 나머지로 진행한다.

**남은 것**
- 사용자가 `.github/workflows/` 두 파일을 반영해야 카드 렌더·Slack 미리보기·자동 게시가 돈다(패치·붙여 넣기 내용은 `docs/ig-cards-v3-workflow.md`).
- Slack 봇 스코프(`files:write`, `reactions:read`, `channels:history`/`groups:history`) 추가 후 앱 재설치.

### 2026-12-01 (2) — 블로그 글 가이드: 고정 틀을 풀고 '사람이 쓴 글' 규칙으로 (PR #17)

**계기**
- 사용자: "블로그글도 지금 가이드에서 좀 더 실제 블로그 같이 바꿀 수 있나?" → 개선안 4가지를 제시했고 "고쳐봐봐"로 승인.
- 11-27·11-30 두 글을 나란히 놓으니 섹션 7개 순서, 질문형 소제목 3개, `마케터/자영업자/직장인` 3줄이 동일했고, 한 문단에서 `~했습니다`·`~해요`가 섞였으며, 도입이 "이번 주 가장 많이 회자됐어요" 같은 기사 요약투였다. 가이드가 고정 틀을 강제한 결과다.

**정한 것 (왜 이렇게)**
- **분량은 700~1,100자 → 1,200~1,500자로 올렸다.** 10-27에 "너무 길다"는 피드백으로 줄였던 것을 되돌리는 결정이라 근거를 남긴다: 애드센스 체류시간과 검색 노출에는 짧은 요약문보다 읽을 거리가 있는 글이 유리하고, 틀을 푼 만큼 장면·반응·비교를 넣을 자리가 필요하다. 길이를 늘리는 대신 "같은 말 두 번 금지"와 "섹션 곁가지 삭제"는 그대로 뒀다.
- **`한 줄 결론`·`자주 묻는 질문`은 선택으로 내렸다.** 빈칸을 채우려고 쓰는 문단이 가장 'AI 요약문'처럼 보였다. 넣을 내용이 없으면 빼는 쪽을 기본으로 정했다.
- **말투는 `~해요`체 하나.** 섞이면 사람이 쓴 글이 아니라 보고서처럼 읽힌다(인스타 v3에서 이미 같은 원칙을 적용했다).
- **실제 반응은 지어내지 않는다.** `experience:`가 없을 때 인용할 재료가 없으면 지어내는 대신 문단을 빼도록 했다. 재료를 주기 위해 모니터가 HN 댓글을 발췌해 넘긴다(아래).
- 10-14에 정한 "직업별 예시 수치는 '예를 들어'로 시작" 규칙은 폐기하지 않고, 직업 3줄 나열을 없앤 자리에 그대로 적용했다.

**바꾼 것**
- `.claude/agents/content-blog-writer.md`: 4장 구성을 도입 1문단 + 소제목 2~3개 + 주의 + 출처로 다시 썼고, 4-1(말투)·4-2(리듬)·4-3(구체성)·4-4(사람 시선)를 새로 넣었다. 1장 문장 길이, 3장 존댓말, 5장 FAQ, 6장 사실 소스(`hn_comments`·`experience`), 7장 프론트매터(`experience`), 9장 체크리스트를 맞춰 고쳤다.
- `generate_content.py`: `build_user_prompt()`의 "본문은 700~1,100자로 짧게 쓴다" 하드코딩을 새 기준으로 바꾸고, `FACT_RULE`에 `hn_comments`(인용만, 원문 뜻 유지)와 "이번 호출에는 experience가 없다"를 넣었다.
- `monitor.py`: `enrich_hn_comments()` 추가 — 상위 `hn_comment_candidates`(기본 3)개 후보에 HN 최상위 댓글을 `hn_comment_max`(3)개까지 발췌해 `hn_comments`·`hn_story_url`로 붙인다. 후보에 토론 링크가 없으면 같은 URL의 스토리를 Algolia `restrictSearchableAttributes=url`로 찾아 잇는다. HTML은 평문으로, 20자 미만 댓글은 버린다. 실패한 후보는 건너뛰고 상태표에만 남긴다(리포트·워크플로를 죽이지 않는다). `top_json` 키에 `hn_comments`·`hn_story_url` 추가.
- `config.json`: `community.hn_comment_candidates`·`hn_comment_max`·`hn_comment_chars`(180) + 설명.
- `CLAUDE.md` 요약표 갱신, `tests/test_hn_comments.py`(신규 4개) 추가.

**검증 (2026-12-01, 로컬)**
- `pytest projects/claude-code-monitor -q` → **85 passed**(기존 81 + HN 댓글 4).
- `python3 -m unittest projects/claude-code-monitor/test_publish_wordpress.py` → 11 OK.
- `generate_content.py --dry-run` → exit 0. user 프롬프트에 "본문은 1,200~1,500자로 쓴다", `hn_comments`·`experience` 규칙이 실제로 들어가는 것을 확인.
- `monitor.py --dry-run --fixtures` 7종 전부 exit 0. fixture에 HN 댓글 응답이 없으면 후보별로 건너뛰고(런타임 오류 없음) 리포트·상태표는 그대로 나온다.
- 실제 네트워크 확인: 11-30 `latest-top.json` 상위 후보 3개에 돌려 2개 후보에 댓글 발췌가 붙었다(GPT-6 스토리 3개, `google/elephant-goldfish-model` — 토론 링크가 없던 GitHub 레포를 URL로 찾아 연결). Papermorph는 HN 스토리가 없어 건너뜀.

**확인 못 한 것**
- 실제 Anthropic 호출로 새 가이드가 1,200~1,500자·해요체 글을 쓰는지 — 이 환경에 API 키가 없어 프롬프트까지만 확인했다. 다음 정기 실행(월 09:00) 결과가 첫 표본이다.
- HN 댓글 발췌가 붙은 후보가 실제로 블로그 글감으로 뽑히는지 — 댓글은 후보 3개에만 붙고, 그 주 1위가 대형 발표가 아니면 인용 재료 없이 글이 나간다(가이드대로 반응 문단을 뺀다).

### 2026-12-02 — 블로그 글: AI 회의록 무료 정리(클로바노트·다글로 + 프롬프트) + 발행 스크립트 카테고리 지원

**계기**
- 사용자가 블로그 글감으로 "월 0원 AI 회의록 자동 정리(클로바노트·다글로 + 프롬프트)"를 골랐다. 11-30 글까지 6개 글이 모두 `Uncategorized`로 올라가 있었고, `publish_wordpress.py`에는 카테고리를 지정하는 인자가 아예 없었다(페이로드에 `categories` 키 없음).

**정한 것 (왜 이렇게)**
- **글은 `research/content/2026-12-02-blog.md`에 둔다.** 워크플로가 커밋하는 사본과 같은 자리라 `publish_wordpress.py --file`로 그대로 올릴 수 있고, 중복 주제 필터(`generate_content.py`)도 이 경로를 발행 이력으로 읽는다.
- **카테고리는 이름으로 지정하고, 없으면 만든다.** 프론트매터 `categories: [AI 활용]`와 `--category` 둘 다 받는다. 실제 글 업로드에는 **카테고리 ID**를 넘긴다(WP.com v1.1 `categories`는 ID/슬러그를 받는데, 한글 이름에서 생성되는 슬러그는 퍼센트 인코딩이라 슬러그로 넘기면 매칭이 흔들린다).
- **카테고리 때문에 발행이 죽지 않게 했다.** 목록 조회·생성 실패는 경고만 남기고 카테고리 없이 올린다(예전 동작과 같아진다). `--dry-run`은 카테고리를 만들지 않고 "만들 예정"만 출력한다.
- **본문 분량 1,300자 이상 유지.** 가이드 상한(1,500자)에 맞추려 곁가지를 덜어냈고, 최종 발행 본문은 이미지·내부링크 메모를 뺀 약 1,590자다(표·프롬프트 인용 포함). 4개 섹션 요구(전사/요약 분리 이유, 도구 비교, 4칸 프롬프트, 주의점)를 다 담으면서 1,500자 안으로 줄이면 프롬프트나 비교표가 잘려나가서, 사용자가 지정한 "최소 1,300자" 기준을 우선했다.

**바꾼 것**
- `projects/claude-code-monitor/publish_wordpress.py`: `as_name_list`·`merge_categories`·`fetch_categories`·`create_category`·`resolve_category_ids` 추가, `build_post`가 프론트매터 `categories`를 읽고, `upload()`가 카테고리 ID를 실어 보내고, `--category` 인자 추가.
- `projects/claude-code-monitor/test_publish_wordpress.py`: 카테고리 테스트 5개 추가(파싱·합치기·기존 재사용/신규 생성·업로드 페이로드).
- `research/content/2026-12-02-blog.md`: 새 글.

**검증 (2026-12-02)**
- `python3 -m unittest projects/claude-code-monitor/test_publish_wordpress.py` → **16 OK**(기존 11 + 카테고리 5).
- `python3 -m pytest projects/claude-code-monitor/tests -q` → **74 passed**.
- `publish_wordpress.py --file research/content/2026-12-02-blog.md --image ... --dry-run` → 슬러그·중복 없음·카테고리 "AI 활용" 생성 예정·이미지 alt까지 정상 출력.
- 사실 확인: 클로바노트 개인 무료 300분/월·AI 요약 15회·1회 180분·화자 자동 식별은 Business부터(`clovanote.naver.com/plan-guide`), 다글로 Free 녹음 4시간·파일 4시간·보이스매칭 1명·자동 요약 수동(`daglo.ai/d/ko/pricing`), 무료 챗봇 3종의 텍스트 대화 무료(`chatgpt.com/ko-KR/pricing`, `claude.com/ko/pricing`, Gemini 고객센터).

**남은 것**
- 정기 워크플로(`generate_content.py`)는 이제 글을 쓰지만 카테고리를 프론트매터에 넣지 않는다. 예약 발행이 새 글을 올릴 때도 `AI 활용`을 붙이려면 `generate_content.py`의 프론트매터 출력 규칙에 `categories`를 추가해야 한다(이번 작업 범위 밖).

### 2026-12-05 — 블로그 문체·목차를 사람 글처럼 다시 쓰고, 가이드에서 AI 소제목 패턴을 막음 (PR #21)

**계기**
- 사용자: "제목 내용 seo 고려된건 좋은데 문체가 너무 ai 출력 같아 목차 형태도 그렇고" (12-03에 SEO용으로 다시 쓴 12-02 회의록 글, 포스트 ID 106).
- 원인은 두 가지였다: ① 소제목이 `~하는 이유`·`(무료 시간, 요약 한도)`·`~그대로 쓰기`·`~주의할 점 3가지`·`자주 묻는 질문`이라는 AI SEO 템플릿 그대로였고, ② 문단이 1~2문장마다 끊기고 모든 문장이 `~해요`로 끝나며 "받아쓰기는 녹음한 말을 글자로 옮기는 일이에요" 같은 교과서식 정의가 들어갔다. 12-01에 4-1~4-4로 말투 규칙을 넣었지만, 목차 틀과 문단 쪼개기는 가이드에 금지 규칙이 없어 그대로 남았다.

**정한 것 (왜 이렇게)**
- **제목·메타 설명·슬러그·태그·표·프롬프트·출처 URL은 그대로 뒀다.** 사용자가 "seo 고려된건 좋은데"라고 한 부분이라 손대지 않고, 본문 글자와 소제목만 바꿨다.
- **`자주 묻는 질문`은 섹션째 없애고 내용은 본문으로 옮겼다.** 300분을 다 쓰면 갱신되는 시점·개인용은 시간 구매 불가·다글로 수동 요약과 Pro 플랜 자동 요약은 비교 문단의 문장으로 녹였다. 검색 의도는 남기고 목차만 AI 티를 없애는 쪽.
- **그림은 다시 올리지 않았다.** `--update-post-id`는 본문을 워드프레스에서 읽어 오기 때문에 초안 글자로 바꿀 수 없었고, 새로 올리면 미디어 라이브러리에 같은 그림이 두 장이 된다. 그래서 본문에 이미 있는 `<figure>`를 `[이미지 제안: ...]` 자리에 그대로 다시 쓰는 경로를 만들었다.
- **분량은 1,586자 → 1,372자(공백 포함, 소제목·출처 제외).** FAQ를 빼고 문단을 합치면서 줄었지만, 12-02에 정한 최소 1,300자는 지켰다. 가이드 범위(1,200~1,500자) 안이다.

**바꾼 것**
- `research/content/2026-12-02-blog.md`: 본문 재작성. 소제목 5개(FAQ 포함) → 4개 + 출처.
  - 전: `AI 회의록 무료 정리, 받아쓰기와 요약을 나누는 이유` / `클로바노트 무료·다글로 무료 비교 (무료 시간, 요약 한도)` / `챗GPT 회의록 요약 프롬프트 그대로 쓰기` / `회의 녹음 정리할 때 주의할 점 3가지` / `자주 묻는 질문`(H3 2개)
  - 후: `AI 회의록 무료로 쓰려면 받아쓰기와 요약을 나눠요` / `클로바노트 무료랑 다글로 무료, 뭐가 다를까요` / `챗GPT에 회의록 정리시킬 때 쓰는 프롬프트` / `회의 녹음 시작하기 전에 정해 둘 것`
- `projects/claude-code-monitor/publish_wordpress.py`: `existing_figures()` 추가, `rewrite_post_body()` 추가, `--update-post-id`에 `--file`을 같이 주면 그 초안의 본문 글자로 교체(제목·요약·태그·슬러그는 그대로, 본문 그림은 재사용). `fetch_post()` fields에 `excerpt`·`tags` 추가(수정 뒤 확인용).
- `projects/claude-code-monitor/test_publish_wordpress.py`: `existing_figures` 2개, `rewrite_post_body` 3개 테스트 추가(표 figure는 그림으로 세지 않음, content만 보냄, 그림 재사용, 그림 없는 글은 자리만 지움, dry-run은 안 보냄).
- `.claude/agents/content-blog-writer.md`:
  - 4장 템플릿에서 `자주 묻는 질문`을 기본값에서 뺐고, `주의할 점` 자리를 `[확인할 것·조심할 것]`으로 바꿔 "번호 목록 대신 문단으로" 적었다.
  - AI 소제목 패턴 금지(`~하는 이유`, `~주의할 점 N가지`, `~그대로 쓰기`, 괄호 항목 나열)를 새 항목으로 넣고, 12-03에 예시로 썼던 `## 회의 녹음 정리할 때 주의할 점 3가지`·`## 클로바노트 무료로 쓰는 이유`를 금지 예시에서 걷어냈다.
  - 4-1: `~해요` 일변도 대신 `~거든요`·`~더라고요`·`~편이에요`·`~죠`를 문맥에 맞게 섞도록 하고(보고서체 금지는 유지), 교과서식 개념 정의를 금지했다.
  - 4-2: 문단은 3~4문장이 기본, 1~2문장짜리 문단을 줄줄이 늘어놓는 요약체 금지. "한 문장짜리 문단 최소 1개"는 "1~2곳에만"으로 바꿨다(이전 규칙이 문단 쪼개기를 부추겼다).
  - 5장 FAQ 항목, 9장 체크리스트, 하지 말 것 목록을 위 내용에 맞춰 고쳤다.
- `projects/claude-code-monitor/CLAUDE.md`: 서브에이전트 요약표와 실행 예시에 새 규칙·`--file` 조합 반영.

**검증 (2026-12-05, 로컬 + 실제 발행)**
- `python3 -m pytest projects/claude-code-monitor -q` → **98 passed**.
- `python3 -m unittest projects/claude-code-monitor/test_publish_wordpress.py` → **24 OK**.
- `publish_wordpress.py --update-post-id 106 --file research/content/2026-12-02-blog.md` → "이미지: 본문에 있던 그림 1장을 제자리에 다시 씀 — 새로 올리지 않음", "글 수정 완료: ID 106 · publish".
- 발행 뒤 REST로 다시 읽어 확인: 제목·슬러그·메타 설명·태그 8개·대표 이미지 그대로, 본문 H2 5개(본문 4 + 출처), 표 1개, 프롬프트 인용 1개, 본문 그림 1장, `주의할 점`·`자주 묻는 질문` 섹션 없음.
- 라이브 화면 확인: https://earninsu.blog/2026/12/02/ai-meeting-notes-free-clovanote-daglo/ — 문단이 3~5문장으로 이어지고 표 칸 구분이 유지된다. 전체 화면 캡처 `downloads/ai-meeting-notes-natural-live.png`.

**확인 못 한 것 / 남은 것**
- 다음 정기 실행(`generate_content.py`)이 새 가이드대로 쓰는지 — 이 환경에 API 키가 없어 프롬프트까지만 확인했다. 12-08(월) 결과가 첫 표본이다.
- 11-27·11-30 글은 같은 AI 목차 틀을 그대로 쓰고 있다. 이번 범위는 12-02 글과 가이드였으므로, 필요하면 같은 방식(`--update-post-id --file`)으로 다시 쓸 수 있다.

### 2026-12-05 (2) — 네이버 상위 글 6개를 본문까지 열어 확인하고 가이드·106을 다시 씀 (PR #22)

**계기**
- 사용자: **"아 진짜 도움안되네 네이버 블로그 상위포스트 글 보면서 싹 학습해"** (같은 날 오전 PR #21로 문체·소제목을 고친 직후).
- 12-01(사람 글 규칙), 12-05 오전(AI 소제목 금지)까지 했는데도 같은 지적이 나온 이유를 찾으려고, 요약 스니펫이 아니라 **네이버 블로그 탭 상위 글의 본문 전체**를 모바일 뷰로 열어 비교했다.

**확인한 것 (직접 열어본 글 6개)**
- 공략하는 파블로 `blog.naver.com/9413life/224498406663`, 주목 뼈발라 IT 연구소 `shanyastory/224488258170`, Miren's 잡동사니 `gsaver123/224504904261`, AI 생산성 노트 `ki787/224490587968`, 미로@ `namuragemao/224501317942`, 이슈킹 `dyy9191/224499901844`(재테크 교차 확인).
- 원문 인용과 대조표는 `research/references/naver-top-blog-grammar-2026-12-05.md`에 남겼다.

**결론: AI 티는 문장이 아니라 배치에서 났다**
| 항목 | 우리 글(개정 전) | 상위 글 |
|---|---|---|
| 도입 | 상황 한 줄 → 바로 소제목 | 상황(숫자) → "저도 예전에" → "오늘은 ~ 정리해 드릴게요" 3단, 한 줄씩 띄움 |
| 결론 | 소제목 안에 숨김 | 소제목이 아니라 **굵은 한 줄**로 도입 뒤에 |
| 소제목 | `~해요`/`~까요` 문장 4개가 전부 제품명으로 시작 → 목차처럼 읽힘 | 기호·번호·이모지 + 짧은 말, **숫자·기간이 들어감** |
| 문단 | 전부 3~4문장 덩어리 | 1문장 문단과 5문장 문단이 섞임 |
| 정보 순서 | 표 → 항목 설명 → 주의 | 표 → **그래서 나는** → 계산 → 조작 순서 → 실패 지점 |
| 숫자 | 공식 수치 나열 | 독자 생활 단위로 환산("1분에 20원꼴", "3분 컷") |
| 마무리 | "잊지 마세요" + 출처 | 독자에게 묻는 질문(구매 링크 건 글 0개) |

**바꾼 것**
- `.claude/agents/content-blog-writer.md`: 4장을 실측 기준으로 다시 씀.
  - 4-0(확인한 문법 표), 4-1(도입 3~5줄 3단), 4-2(결론은 굵은 한 줄), 4-3(소제목: 3~5개, 숫자·기간, 금지 패턴 확장), 4-4(문단 1~5문장 혼합, 1문장 문단 3~5곳 — 이전 "3~4문장 기본" 규칙을 폐기), 4-5(표→판단→계산→조작→실패 지점 순서), 4-6(말투, 평가 형용사 금지 해제), 4-7(1인칭 허용/금지 표 — 체험 날조는 금지, 판단·태도는 허용), 4-8(마무리 질문), 4-9(분량 2,000~3,200자로 상향).
  - 분량을 올린 이유: 상위 글이 대개 2,500~4,000자이고, 사용자가 지적한 "도움 안 됨"은 정보 밀도 부족이었다. 늘어난 분량은 숫자·계산·조작·판단으로만 채우게 했다(10-27 "너무 길다" 지적과 충돌하지 않도록 "그래서 뭐?"에 답하지 않는 문단은 지우는 규칙을 함께 넣음).
- `research/references/naver-top-blog-grammar-2026-12-05.md`: 실측 근거(글 6개 목록·인용·대조표) 신규.
- `research/content/2026-12-02-blog.md`: 106 본문 전면 재작성. 제목·메타 설명·슬러그·태그 8개는 유지.
  - H2 5개+출처, 도입 4줄, 굵은 결론 1줄, 요약 상자(불릿 4), 표 2개(제품별), 이미지 2장(공식 요금 페이지 캡처 + 출처 캡션), 프롬프트 상자, 1단계~3단계 조작 순서, 실패 지점(180분 컷·차감 시점), 마무리 질문.
  - 사실 보강: 클로바노트 갱신일(가입일 다음 날 자정)·차감 시점(변환 시작)·추가 300분(동의 시 600분·빠른 변환)·개인용 유료 없음, 다글로 1회 500MB·템플릿 20회·다글로챗 50회 — 2026-12-05 공식 페이지에서 직접 확인.
- `projects/claude-code-monitor/publish_wordpress.py`: `style_emphasis()` 추가.
  - 계기: 이 테마는 본문 `<strong>`을 font-weight 400, `<p>`를 300으로 리셋한다(계산값 확인). 그래서 가이드의 "굵은 결론 한 줄"이 화면에서 보통 굵기로 나왔다.
  - 그래서 발행 HTML에 인라인 서식을 넣는다 — `<strong>`에 700, 첫 H2 앞의 "굵은 줄 하나짜리 문단"은 1.06em, `<blockquote>`는 옅은 배경+왼쪽 선. 테마·CSS는 건드리지 않았다(이 사이트는 인라인 style을 보존 — 확인).
- `projects/claude-code-monitor/test_publish_wordpress.py`: `EmphasisStyleTest` 5개 추가.
- `projects/claude-code-monitor/CLAUDE.md`: 에이전트 요약표 갱신.

**검증**
- `python3 -m pytest projects/claude-code-monitor -q` → **103 passed** (기존 98 + 신규 5).
- `publish_wordpress.py --update-post-id 106 --file research/content/2026-12-02-blog.md` → "글 수정 완료: ID 106 · publish".
- 발행 뒤 REST 재확인: H2 6개(본문 5+출처), 표 2, blockquote 2, img 2, 본문 그림 캡션 2, 태그 8, 슬러그·제목·대표 이미지 유지, `<strong>` 4개 전부 700.
- 라이브 화면: https://earninsu.blog/2026/12/02/ai-meeting-notes-free-clovanote-daglo/ — 전체 캡처 `downloads/ai-meeting-notes-naver-style-live.png`(기사 칼럼만 세로로 이어 붙임).

**확인 못 한 것 / 남은 것**
- 정기 실행(`generate_content.py`)이 새 가이드를 그대로 따르는지는 12-08(월)이 첫 표본이다.
- `--update-post-id --file`로 본문만 갈아 끼울 때, 초안의 이미지 자리 수와 본문 그림 수가 다르면 그림 순서가 어긋날 수 있었다(이번에 한 번 섞여서 그림 2장을 손으로 다시 붙였다). `insert_figures`가 자리 수·그림 수 불일치를 경고하도록 보강할 여지가 있다.
- 11-27·11-30 글은 아직 이전 문법이다. 필요하면 같은 방식으로 다시 쓸 수 있다.

### 2026-12-06 — 블로그를 "장황함 제거 + 비용·기능 비교·손해 방지"로 재정리 (PR 미머지)

**계기**
- 사용자(포스트 106을 보고): **"그리고 블로그글 봤는데 전반적으로 좀 장황해 사람들이 궁금해하는 비용비교나 기능비교나 아님 같은 돈 쓰고 손해보고 있던것들 꿀팁알려주거나 그런쪽으로 좀 정리해봐"**
- 12-05에 글 길이 기준을 2,000~3,200자로 올린 것이 직접 원인이었다. 늘린 자리를 숫자·계산이 아니라 설명과 반복(요약 상자, 배경 설명, 같은 말)으로 메웠다.

**정한 것**
- **분량 기준을 1,100~1,500자로 내린다.** 기준은 길이가 아니라 밀도 — 읽는 사람이 1~2분 안에 비용 차이·기능 차이·손해 방지 팁을 하나씩 가져가면 된다. 늘린 자리는 이제 없다.
- **글의 축을 셋 중 하나로 고정:** ① 비용 비교 ② 기능 비교 ③ 같은 돈·같은 무료 한도로 손해 보던 지점과 꿀팁. 셋 다 아니면 `SKIP`.
- **중복 금지:** 결론 굵은 한 줄 아래에 같은 내용을 불릿 상자로 다시 쓰지 않는다(12-05 글의 "한 줄로 먼저 정리하면" 상자를 뺐다). 도입은 2~3줄.
- **팩트 정정:** 브리프에는 "변환을 시작하면 취소해도 시간이 날아간다"로 적혀 있었지만, 클로바노트 고객센터(2026-12-06 확인)는 "파일 업로드 중 취소는 차감되지 않는다 / 차감은 텍스트 변환이 시작되는 시점"이라고만 말한다. 그래서 "업로드 중 취소는 차감 없음, 변환을 시작하면 그 회의 시간만큼 이미 차감, 잘못 올려 다시 돌리면 두 번 차감"으로 팩트에 맞게 썼다.

**바꾼 것**
- `.claude/agents/content-blog-writer.md`
  - 4장 머리에 **글의 축 3종**(비용·기능·꿀팁)과 `SKIP` 조건, 금지 항목(감정적 서론·배경 설명·같은 말 반복)을 넣었다.
  - 4-0: 네이버 상위 글의 일곱 자리를 다 채우면 장황해진다고 못 박고, 표→판단→실패 지점→마무리 네 자리부터 채우게 했다.
  - 4-1: 도입 3~5줄 → **2~3줄**. "저도 처음엔" 자백은 사실일 때만.
  - 4-2: 결론은 한 줄, **아래 불릿 상자 금지**.
  - 4-4: 문단 1~5문장 → **1~3문장**, 한 문장 문단 2~4곳.
  - 4-5: 여섯 항목을 다 넣지 말고 3~4개만. 6번을 "주의할 것"에서 **"손해 방지 꿀팁"**(①·②·③ 표시, 각 1~3문장)으로 바꿨다.
  - 4-9: **1,100~1,500자**(표·프롬프트 제외). 12-05 상향을 되돌린 이유를 함께 적었다.
  - 2장 글감 기준에 "비용·기능 비교나 꿀팁으로 풀 수 없는 소식은 글이 약하다" 추가, 8장 작업 흐름·9장 체크리스트·하지 말 것 갱신.
- `projects/claude-code-monitor/generate_content.py`: `build_user_prompt()`의 분량 하드코딩을 1,100~1,500자로 바꾸고, 글의 축·분량 채우기 금지 문장을 넣었다.
- `projects/claude-code-monitor/CLAUDE.md`: 에이전트 요약표의 분량·새 규칙 반영.
- `research/content/2026-12-02-blog.md`: 106 본문 재작성.
  - **본문 2,705자 → 1,208자**(공백 포함, 표·프롬프트·출처 제외). 프롬프트 포함 1,367자.
  - H2 4개 + 출처: `클로바노트·다글로 무료 비용 비교` / `기능 비교: 녹음이면 클로바노트, 파일이면 다글로` / `클로바노트 무료 300분, 600분으로 늘리는 설정` / `챗GPT 회의록 요약 프롬프트`.
  - 표 1개(무료 양·1회 한도·요약·유료로 늘리면), 이미지 2장(클로바노트·다글로 공식 요금 페이지), 프롬프트 인용 1개, 마무리 질문.
  - 꿀팁 4개: 동의 시 300→600분(민감한 달은 끄기) / 업로드 취소는 차감 없음·변환 시작 시 차감(두 번 차감 주의) / 180분 컷 / 다글로 녹음 4시간+파일 4시간 합산 8시간.
  - 제목·슬러그·태그 8개·대표 이미지는 유지. 프론트매터 `meta_description`은 라이브 요약문과 달라서 **라이브 값으로 맞췄다**(발행은 요약문을 건드리지 않음).

**검증**
- `python3 -m pytest projects/claude-code-monitor -q` → **103 passed**.
- `publish_wordpress.py --update-post-id 106 --file research/content/2026-12-02-blog.md` → "이미지: 본문에 있던 그림 2장을 제자리에 다시 씀", "글 수정 완료: ID 106 · publish". HTML 11,151자 → 7,958자.
- 발행 뒤 REST 재확인: 제목·슬러그·태그 8개·카테고리(AI 활용) 유지, H2 5개(본문 4+출처), 표 1, 그림 2, blockquote 1, 굵은 결론 1, `600분`·`180분`·`확인 필요` 문구 반영, 대표 이미지(`blog-2026-12-02-ai-meeting-notes.png`) 유지.
- 라이브 화면: https://earninsu.blog/2026/12/02/ai-meeting-notes-free-clovanote-daglo/ — 전체 캡처 `downloads/ai-meeting-notes-tight-live.png`(기사 칼럼만 1,030px 폭으로 세로로 이어 붙임). 표 칸 구분, 프롬프트 상자의 줄바꿈, 이미지 캡션 정상.

**확인 못 한 것 / 남은 것**
- 정기 실행(`generate_content.py`)이 1,100~1,500자·새 축을 그대로 따르는지는 12-08(월)이 첫 표본이다(이 환경에 API 키가 없다).
- 클로바노트·다글로 요금·한도는 2026-12-06에 공식 페이지를 다시 열어 확인했다. 이후 요금이 바뀌면 글의 확인 날짜와 표를 갱신해야 한다.
- 11-27·11-30 글은 아직 이전 문법(분량 상한 3,200자 기준)이다.

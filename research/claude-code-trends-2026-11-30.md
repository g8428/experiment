# Claude Code·AI 도구 소식 모니터 (2026-11-30)

> 공식 발표 · 업계(OpenAI·Google) 발표 · GitHub 신규/급상승 · 커뮤니티(Hacker News 인기 글·토론)를 모아 글감 가치 판정을 통과한 것만 상위 10개 싣는다. 🔥대형 발표(새 제품·새 모델 출시)는 점수와 무관하게 맨 위, 나머지는 점수순. 릴리스 노트는 이번 주기분을 묶어 줄 단위로 판정한다. 이미 다룬 소식은 반응이 급증한 경우(재부상)만 다시 싣는다.

## 오늘의 핵심 3줄

1. [문서·오피스/자동화/에이전트] AgriciDaniel/claude-seo — Universal SEO skill for Claude Code. 26 sub-skills + 19 sub-agents covering technical SEO…
2. [영상/디자인/에이전트] Vincentwei1021/video-shotcraft — AI video skill for Claude Code & Codex — cinematic, editable product promos with Remotion…
3. [영상/에이전트/연동(MCP)] nexu-io/openmotion — The open-source Claude Motion & CapCut alternative. Turn a reference video into editable …

## ⚠️ 수집 실패

아래 소스는 이번에 수집하지 못했다. **이 소스에서 나온 소식은 이번 리포트에 빠져 있을 수 있다.**

- **Claude Code 릴리스** — HTTPError: 403 Client Error: Forbidden for url: https://api.github.com/repos/anthropics/claude-code/releases?per_page=15
- **Claude Code CHANGELOG** — HTTPError: 403 Client Error: Forbidden for url: https://api.github.com/repos/anthropics/claude-code/contents/CHANGELOG.md
- **Anthropic 공식 스킬** — HTTPError: 403 Client Error: Forbidden for url: https://api.github.com/repos/anthropics/skills/contents/skills
- **Claude Code 내장 플러그인** — HTTPError: 403 Client Error: Forbidden for url: https://api.github.com/repos/anthropics/claude-code/contents/plugins
- **공식 플러그인 마켓플레이스 (존재 확인 못 함)** — HTTPError: 403 Client Error: Forbidden for url: https://api.github.com/repos/anthropics/claude-plugins-official/contents/plugins
- **OpenAI 뉴스** — ProxyError: HTTPSConnectionPool(host='openai.com', port=443): Max retries exceeded with url: /news/rss.xml (Caused by ProxyError('Unable to connect to proxy', OSError('Tunnel connection failed: 403 Forbidden (agent proxy: no rule or network setting allows this host)')))
- **Google AI 블로그** — ProxyError: HTTPSConnectionPool(host='blog.google', port=443): Max retries exceeded with url: /technology/ai/rss/ (Caused by ProxyError('Unable to connect to proxy', OSError('Tunnel connection failed: 403 Forbidden (agent proxy: no rule or network setting allows this host)')))
- **Google DeepMind 블로그** — ProxyError: HTTPSConnectionPool(host='deepmind.google', port=443): Max retries exceeded with url: /blog/rss.xml (Caused by ProxyError('Unable to connect to proxy', OSError('Tunnel connection failed: 403 Forbidden (agent proxy: no rule or network setting allows this host)')))
- **Hacker News** — ProxyError: HTTPSConnectionPool(host='hn.algolia.com', port=443): Max retries exceeded with url: /api/v1/search_by_date?query=claude+code&tags=story&numericFilters=created_at_i%3E1795392391&hitsPerPage=100 (Caused by ProxyError('Unable to connect to proxy', OSError('Tunnel connection failed: 403 For

## 상위 10개 (글감급만, 점수 = 중요도 + 글감 가치)

| # | 점수 | 카테고리 | 소식 | 처음 등장 | 출처 |
|---|---|---|---|---|---|
| 1 | 96 | 문서·오피스/자동화/에이전트 | [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) 🔁재부상 | 2026-10-26 | watchlist |
| 2 | 88 | 영상/디자인/에이전트 | [Vincentwei1021/video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) 🔁재부상 | 2026-10-14 | github_search, watchlist |
| 3 | 85 | 영상/에이전트/연동(MCP) | [nexu-io/openmotion](https://github.com/nexu-io/openmotion) | 2026-11-23 | watchlist |
| 4 | 80 | 문서·오피스/자동화/에이전트/연동(MCP) | [XinaTian/MROffice](https://github.com/XinaTian/MROffice) 🔁재부상 | 2026-11-23 | github_search, watchlist |
| 5 | 75 | 영상/에이전트/코딩 | [alchaincyf/huashu-motion](https://github.com/alchaincyf/huashu-motion) 🔁재부상 | 2026-10-26 | github_search |
| 6 | 72 | 영상/에이전트 | [xikhar/papercraft](https://github.com/xikhar/papercraft) 🆕 | 2026-11-30 | github_search |
| 7 | 72 | 디자인 | [heydamir/unslop](https://github.com/heydamir/unslop) 🔁재부상 | 2026-11-02 | github_search |
| 8 | 71 | 영상/에이전트/코딩 | [openfilm/openfilm](https://github.com/openfilm/openfilm) 🔁재부상 | 2026-10-26 | github_search |
| 9 | 67 | 디자인/에이전트/코딩 | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | 2026-11-02 | github_search |
| 10 | 66 | 자동화/에이전트 | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | 2026-10-14 | github_search |

### 1. AgriciDaniel/claude-seo

- 링크: https://github.com/AgriciDaniel/claude-seo
- 내용: Universal SEO skill for Claude Code. 26 sub-skills + 19 sub-agents covering technical SEO, E-E-A-T, schema, GEO/AEO, agent readiness (Lighthouse Agentic Browsing, WebMCP, llms.txt), backlinks, local SEO, e-commerce, international SEO, Google APIs, and PDF/Excel reporting. 9 optional extensions for …
- 스타: 33,312
- 점수 근거: 중요도 42 (스타 +3,522/7일 +25, 일반 사용자 영향(문서·오피스/자동화/에이전트) +12, 재부상 +5)
- 글감 판정: +54 (업무에 새로 쓸 수 있는 일(영상·문서·슬라이드·엑셀·디자인) +10, 자동화·새 연동 +8, 스킬·플러그인·도구 출시 +8, 스타 급증 +12, 유명(스타 33,312) +6, 감시 키워드(excel) +10)

### 2. Vincentwei1021/video-shotcraft

- 링크: https://github.com/Vincentwei1021/video-shotcraft
- 내용: AI video skill for Claude Code & Codex — cinematic, editable product promos with Remotion: 124 shot recipe cards, 150 motion previews, beat sync, sound design, Motion Workbench & JianYing (CapCut CN) export.
- 스타: 23,523
- 점수 근거: 중요도 42 (스타 +1,361/7일 +23, 일반 사용자 영향(영상/디자인/에이전트) +15, 재부상 +5)
- 글감 판정: +46 (업무에 새로 쓸 수 있는 일(영상·문서·슬라이드·엑셀·디자인) +10, 스킬·플러그인·도구 출시 +8, 스타 급증 +12, 유명(스타 23,523) +6, 감시 키워드(remotion, video, design) +10)

### 3. nexu-io/openmotion

- 링크: https://github.com/nexu-io/openmotion
- 내용: The open-source Claude Motion & CapCut alternative. Turn a reference video into editable motion graphics with your brand kit. Export MP4s for YouTube, YouTube Shorts, Instagram Reels, and TikTok. A full-stack agentic video studio with 300+ Motion.md guides and support for 22 agents, including Claud…
- 스타: 17,564
- 점수 근거: 중요도 39 (스타 +2,073/7일 +24, 일반 사용자 영향(영상/에이전트/연동(MCP)) +15)
- 글감 판정: +46 (업무에 새로 쓸 수 있는 일(영상·문서·슬라이드·엑셀·디자인) +10, 스킬·플러그인·도구 출시 +8, 스타 급증 +12, 유명(스타 17,564) +6, 감시 키워드(video, motion graphics) +10)

### 4. XinaTian/MROffice

- 링크: https://github.com/XinaTian/MROffice
- 내용: MR Office — the open-source editors of the AI office suite closest to Microsoft Office: documents, spreadsheets, presentations, PDF and code in the browser. Copilot in every editor edits real Word, Excel and PowerPoint files with you; an MCP server lets Claude, ChatGPT, Cursor and Codex create and …
- 스타: 5,824
- 점수 근거: 중요도 42 (스타 +3,363/7일 +25, 일반 사용자 영향(문서·오피스/자동화/에이전트/연동(MCP)) +12, 재부상 +5)
- 글감 판정: +38 (업무에 새로 쓸 수 있는 일(영상·문서·슬라이드·엑셀·디자인) +10, 스타 급증 +12, 유명(스타 5,824) +6, 감시 키워드(pptx, excel) +10)

### 5. alchaincyf/huashu-motion

- 링크: https://github.com/alchaincyf/huashu-motion
- 내용: 让你的agent一键直出商业级产品宣传片：会作曲，能指着画面改。Commercial-grade launch films by your coding agent — point at the frame to change it.
- 스타: 3,329
- 점수 근거: 중요도 38 (스타 +293/7일 +18, 일반 사용자 영향(영상/에이전트/코딩) +15, 재부상 +5)
- 글감 판정: +37 (업무에 새로 쓸 수 있는 일(영상·문서·슬라이드·엑셀·디자인) +10, 새 기능 표현(할 수 있게 됨) +5, 스킬·플러그인·도구 출시 +8, 유명(스타 3,329) +6, 감시 키워드(video) +8)

### 6. xikhar/papercraft

- 링크: https://github.com/xikhar/papercraft
- 내용: Agent skill to build games, interactive scenes, web pages and animations in a handcrafted pop-up papercraft style
- 스타: 1,726
- 점수 근거: 중요도 42 (스타 +1,344/7일(추정) +22, 일반 사용자 영향(영상/에이전트) +15, 신규 +5)
- 글감 판정: +30 (업무에 새로 쓸 수 있는 일(영상·문서·슬라이드·엑셀·디자인) +10, 스킬·플러그인·도구 출시 +8, 스타 급증 +12)

### 7. heydamir/unslop

- 링크: https://github.com/heydamir/unslop
- 내용: A Claude skill that turns vibecoded, AI-looking UI into a designed interface
- 스타: 23,568
- 점수 근거: 중요도 42 (스타 +3,131/7일 +25, 일반 사용자 영향(디자인) +12, 재부상 +5)
- 글감 판정: +30 (스킬·플러그인·도구 출시 +8, 스타 급증 +12, 유명(스타 23,568) +6, 감시 키워드(design) +4)

### 8. openfilm/openfilm

- 링크: https://github.com/openfilm/openfilm
- 내용: The open source AI video agent: turns any coding agent into a video agent, with editors to change anything it makes.
- 스타: 9,819
- 점수 근거: 중요도 41 (스타 +777/7일 +21, 일반 사용자 영향(영상/에이전트/코딩) +15, 재부상 +5)
- 글감 판정: +30 (업무에 새로 쓸 수 있는 일(영상·문서·슬라이드·엑셀·디자인) +10, 스타 증가 +6, 유명(스타 9,819) +6, 감시 키워드(video) +8)

### 9. pbakaus/impeccable

- 링크: https://github.com/pbakaus/impeccable
- 내용: The design vocabulary for your coding agent. Steer with polish and bolder, review with critique and audit, catch AI slop before it ships.
- 스타: 118,975
- 점수 근거: 중요도 37 (스타 +3,773/7일 +25, 일반 사용자 영향(디자인/에이전트/코딩) +12)
- 글감 판정: +30 (스킬·플러그인·도구 출시 +8, 스타 급증 +12, 유명(스타 118,975) +6, 감시 키워드(design) +4)

### 10. coreyhaines31/marketingskills

- 링크: https://github.com/coreyhaines31/marketingskills
- 내용: Marketing skills for Claude Code and AI agents. CRO, copywriting, SEO, analytics, and growth engineering.
- 스타: 63,426
- 점수 근거: 중요도 32 (스타 +1,317/7일 +22, 일반 사용자 영향(자동화/에이전트) +10)
- 글감 판정: +34 (자동화·새 연동 +8, 스킬·플러그인·도구 출시 +8, 스타 급증 +12, 유명(스타 63,426) +6)

## 글감 미달로 뺀 항목 (참고, 중요도순 상위 5)

새 소식이지만 글감 가치가 최소 점수(10) 미만이라 후보에서 뺐다. 기준 조정은 config.json `value_rules`.

- UnderleveledBuilder/awesome-social-media-skills — 글감 +8 (스킬·플러그인·도구 출시 +8)
- sresarehumantoo/ARTEX-CC — 글감 +6 (스타 증가 +6)
- herdodp/snapgent-connector — 글감 +8 (자동화·새 연동 +8)
- ghorbelhamdi/buddy-android — 글감 +8 (자동화·새 연동 +8)
- DIYgod/pinky — 글감 +8 (자동화·새 연동 +8)

## 주간 키워드 감시 리스트 점검

큰 소식이 점수 체계에서 빠지는 것을 막는 안전장치. 키워드에 걸린 항목은 후보 풀에 올려 가산점을 준다. 그래도 바깥 반응이 있는데 최근 7일 리포트에 없으면 ⚠️.

| 키워드 | GitHub(7일 활동, claude 포함) | HN(7일) | 최근 리포트 반영 | 상위 레포 |
|---|---|---|---|---|
| remotion | 903 | 실패 | 예 | stablyai/orca, Vincentwei1021/video-shotcraft, NanmiCoder/cc-haha |
| video | 1704 | 실패 | 예 | ruvnet/RuView, tt-a1i/archify, heygen-com/hyperframes |
| motion graphics | 86 | 실패 | 예 | nexu-io/openmotion, Vincentwei1021/anything2explainer, Orkas-AI/Orkas-VideoStudio |
| slides | 188 | 실패 | ⚠️ 아니오 | genspark-ai/genoffice, OpenCoworkAI/open-codesign, taylorwilsdon/google_workspace_mcp |
| pptx | 73 | 실패 | 예 | genspark-ai/genoffice, XinaTian/MROffice, carnot-tech/jinba-consulting-pptx-skill |
| google workspace | 20 | 실패 | ⚠️ 아니오 | sandbox-quantum/switch, taylorwilsdon/google_workspace_mcp, maton-ai/api-gateway-skill |
| design | 1281 | 실패 | 예 | nextlevelbuilder/ui-ux-pro-max-skill, cathrynlavery/diagram-design, Vincentwei1021/video-shotcraft |
| excel | 145 | 실패 | 예 | AgriciDaniel/claude-seo, genspark-ai/genoffice, XinaTian/MROffice |

감시 리스트 일부 조회 실패: HN 'remotion' (ProxyError); HN 'video' (ProxyError); HN 'motion graphics' (ProxyError); HN 'slides' (ProxyError); HN 'pptx' (ProxyError); HN 'google workspace' (ProxyError); HN 'design' (ProxyError); HN 'excel' (ProxyError)

## 수집 상태

| 소스 | 결과 | 건수 | 비고 |
|---|---|---|---|
| Claude Code 릴리스 | ❌ 실패 | 0 | HTTPError: 403 Client Error: Forbidden for url: https://api.github.com/repos/anthropics/claude-code/releases?per_page=15 |
| Claude Code CHANGELOG | ❌ 실패 | 0 | HTTPError: 403 Client Error: Forbidden for url: https://api.github.com/repos/anthropics/claude-code/contents/CHANGELOG.md |
| Anthropic 공식 스킬 | ❌ 실패 | 0 | HTTPError: 403 Client Error: Forbidden for url: https://api.github.com/repos/anthropics/skills/contents/skills |
| Claude Code 내장 플러그인 | ❌ 실패 | 0 | HTTPError: 403 Client Error: Forbidden for url: https://api.github.com/repos/anthropics/claude-code/contents/plugins |
| 공식 플러그인 마켓플레이스 (존재 확인 못 함) | ❌ 실패 | 0 | HTTPError: 403 Client Error: Forbidden for url: https://api.github.com/repos/anthropics/claude-plugins-official/contents/plugins |
| Claude 제품 목록(새 제품) | 성공 | 0 | 전체 8개 |
| Claude Code 공식 문서 목차 | 성공 | 0 | 전체 232개 |
| Claude 플랫폼 문서 목차 | 성공 | 0 | 전체 965개 |
| Anthropic 뉴스 | 성공 | 2 | 전체 110개 중 최근 14일·대상 분류 2개 |
| OpenAI 뉴스 | ❌ 실패 | 0 | ProxyError: HTTPSConnectionPool(host='openai.com', port=443): Max retries exceeded with url: /news/rss.xml (Caused by ProxyError('Unable to connect to proxy', OSError('Tunnel connection failed: 403 Forbidden (agent proxy: no rule or network setting allows this host)'))) |
| Google AI 블로그 | ❌ 실패 | 0 | ProxyError: HTTPSConnectionPool(host='blog.google', port=443): Max retries exceeded with url: /technology/ai/rss/ (Caused by ProxyError('Unable to connect to proxy', OSError('Tunnel connection failed: 403 Forbidden (agent proxy: no rule or network setting allows this host)'))) |
| Google DeepMind 블로그 | ❌ 실패 | 0 | ProxyError: HTTPSConnectionPool(host='deepmind.google', port=443): Max retries exceeded with url: /blog/rss.xml (Caused by ProxyError('Unable to connect to proxy', OSError('Tunnel connection failed: 403 Forbidden (agent proxy: no rule or network setting allows this host)'))) |
| GitHub 검색(신규·토픽) | 성공 | 450 | 쿼리 15개 |
| Hacker News | ❌ 실패 | 0 | ProxyError: HTTPSConnectionPool(host='hn.algolia.com', port=443): Max retries exceeded with url: /api/v1/search_by_date?query=claude+code&tags=story&numericFilters=created_at_i%3E1795392391&hitsPerPage=100 (Caused by ProxyError('Unable to connect to proxy', OSError('Tunnel connection failed: 403 For |
| 대형 발표 원문·국내 기사 | 성공 | 0 | 대형 발표 0개 |

*추적 중이지만 이번에 싣지 않은 항목 325개 (이미 다룸·변화 없음·점수 미달). 생성: 2026-11-30 | projects/claude-code-monitor/monitor.py*

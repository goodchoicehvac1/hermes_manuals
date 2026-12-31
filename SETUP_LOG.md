# Hermes 설정 기록 (2026-12-31 기준)

PC를 바꾸거나 Hermes를 다시 설치할 때 이 문서 순서대로 복원합니다.
토큰·비밀번호·API 키는 이 저장소에 없습니다. 각 단계에서 직접 다시 입력합니다.

## 1. 현재 구성 한눈에

| 항목 | 현재 값 | 비고 |
| :--- | :--- | :--- |
| 설치 | Hermes Agent 데스크톱 v1.1.1 (Windows) | `HERMES_HOME` = `%LOCALAPPDATA%\hermes`, Docker 없이 로컬 실행 |
| 프로필 | `default` 하나 | 예전 `수석비서` 프로필은 내보낸 뒤 삭제, 기억은 `memories/`로 이전 |
| 두뇌(LLM) | `upstage/solar-mini-4-5:free` (Nous Portal, 무료) | 클라우드라서 계약서·단가·개인정보는 보내지 않음 |
| 예비 두뇌 | LM Studio `google/gemma-4-e4b` (로컬) | 민감 자료용. 도구 호출 정확도는 Solar보다 낮음 |
| 정체성·규칙 | `SOUL.md`, `AGENTS.md` | `HERMES_HOME`과 홈 폴더(`C:\Users\82102`)에 둠. SOUL 5번 원칙: 클라우드 두뇌일 때 민감 자료 처리 전 멈추고 Gemma 전환 안내 |
| 기억 | `memories/MEMORY.md`, `memories/USER.md` | 수석비서 프로필의 업무 프로세스 맵 포함 |
| 스킬 | `kanban-manager`, `paseo`, `paseo-advisor`, `paseo-committee`, `paseo-handoff` | Paseo 스킬 출처: getpaseo/paseo (commit f33d75d) |
| MCP | Paseo (`http://127.0.0.1:6767/mcp`) | 도구 23개 사용, 위험 도구 4개 끔 (아래 4장) |
| 예약 작업 | `morning-brief` 평일 07:00 → Slack #아침브리핑 | 5장 |
| 지식 창고 | `C:\Users\82102\inputs\vault` → `Documents\모닝리빙_세컨브레인` (정션, 원본 그대로) | `vault_setup/connect_vault.ps1`. `inputs/manuals` 등은 빈 폴더로 생성. AS 매뉴얼은 아직 없음 |

## 2. Slack 구성

| 구분 | 값 |
| :--- | :--- |
| 워크스페이스 | GoodChoiceHVAC (`T0CDA3GJ4P9`) |
| Slack 앱 | Hermes (`A0D10U86QQK`), Socket Mode, 매니페스트 = `HERMES_HOME\slack-manifest.json` |
| 허용 사용자 | `U0CDR967X4J` (대표) |
| 홈 채널 | #견적서발송 (`C0D13CHSVGD`) — `@Hermes /sethome`으로 지정 |
| 아침 브리핑 채널 | #아침브리핑 (`C0D12T3GKUK`) — Hermes 봇 초대됨 |
| 설비 알림 채널 | #설비알림 — Hermes와 별개로 n8n(`localhost:5678`)의 AI Alert Bot이 사용. 워크플로우 Phase 5-C: Gmail 현장 문의 → AI Router → 회신 초안(Draft) + Slack·Telegram 알림 |

- `.env`에는 `SLACK_BOT_TOKEN`(xoxb-)과 `SLACK_APP_TOKEN`(xapp-)이 있어야 합니다. 두 토큰을 바꿔 넣으면 `not_allowed_token_type` 오류가 납니다.
- 스레드 안에서는 Slack 기본 슬래시 명령이 막히므로 `@Hermes /plan`처럼 멘션과 함께 씁니다.

## 3. 두뇌(LLM) 비교 결과 (같은 Paseo 비교 테스트)

| 항목 | Gemma 4 (로컬) | Solar (클라우드, 무료) |
| :--- | :--- | :--- |
| 소요 시간 | 약 9.5분 | 약 2.5분 |
| 도구 오류 | 약 11회 | 2회 |
| 지시 정확도 | 에이전트 4개 생성 (지시는 2개) | 정확히 2개 생성 |

결론: 평소에는 Solar, 민감 자료를 다룰 때만 `/model`로 Gemma 전환. 업무별 기준표는 SOUL.md 5장.
- Solar로 되돌리기: `/model upstage/solar-mini-4-5:free --provider nous` · Gemma로: `/model google/gemma-4-e4b --provider lmstudio` (둘 다 그 대화에만 적용)

## 4. Paseo MCP 연결

설정 조각: [`config/mcp_servers.paseo.yaml`](config/mcp_servers.paseo.yaml) (토큰은 환경변수 `MCP_PASEO_API_KEY`로만 참조)

복원 명령:
```powershell
hermes mcp add paseo --url http://127.0.0.1:6767/mcp --auth header
hermes mcp configure paseo
```
- Paseo 앱 **Settings → Host → MCP Server**에서 새 토큰을 만들어 입력합니다.
- 꺼 둔 도구 (사람 승인 유지 목적): `respond_to_permission`, `set_agent_mode`, `create_terminal`, `send_terminal_keys`
- Paseo 에이전트 생성 시 모델은 `<provider>/<modelId>` 형식 (예: `claude/claude-opus-5-6`, `antigravity/gemini-4-neon`).

## 5. 아침 브리핑 예약 작업

| 파일 | 놓을 위치 | 역할 |
| :--- | :--- | :--- |
| [`morning_brief/scripts/morning_brief_data.py`](morning_brief/scripts/morning_brief_data.py) | `HERMES_HOME\scripts\` | 성동구 날씨(Open-Meteo, 키 불필요), 오늘 일정, 24시간 내 안 읽은 메일 수집. Gmail·캘린더는 Hermes 커넥터 읽기 전용 호출(`hermes connectors call`) 사용 |
| [`morning_brief/prompt.txt`](morning_brief/prompt.txt) | `HERMES_HOME\morning_brief\` | 브리핑 작성 지시문 (날씨 → 복장 → 일정 → 메일 → 우선순위) |
| [`morning_brief/create_morning_brief.ps1`](morning_brief/create_morning_brief.ps1) | `HERMES_HOME\morning_brief\` | 예약 작업 등록 (`0 7 * * 1-5`, Asia/Seoul, #아침브리핑) |

```powershell
powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\hermes\morning_brief\create_morning_brief.ps1"
hermes cron list
hermes cron run <작업ID>   # 꺾쇠 없이 ID만 입력
```
- Gmail·캘린더는 **Hermes 커넥터**(Nous Portal 경유)로 연결합니다: `hermes connectors connect gmail`, `hermes connectors connect googlecalendar`. 상태 확인: `hermes connectors list`. 미연결이면 브리핑에 "연결 필요"로 표시됩니다.
- 참고: `google-workspace` 스킬용 Google Cloud 프로젝트 `hermes-briefing`(OAuth 클라이언트 Hermes Desktop)도 만들어 두었으나, 의존 패키지 설치 문제로 커넥터 방식으로 전환했습니다. 쓰지 않으면 삭제해도 됩니다.

## 6. 복원 순서

1. Hermes 설치 → `hermes setup`으로 모델(Solar) 선택
2. `SOUL.md`, `AGENTS.md`를 `HERMES_HOME`과 홈 폴더에 복사
3. `memories/` 두 파일을 `HERMES_HOME\memories\`에 복사
4. `skills/` 아래 폴더를 `HERMES_HOME\skills\`에 복사
5. Slack: 매니페스트로 앱 생성 → `hermes gateway setup`에서 Bot/App 토큰 입력 → `/sethome`
6. Paseo MCP 연결 (4장)
7. 아침 브리핑 파일 배치 후 등록 (5장)
7-1. 지식 창고 연결: `powershell -ExecutionPolicy Bypass -File vault_setup\connect_vault.ps1`
8. Slack에서 `@Hermes` 인사로 정상 응답 확인

## 7. 변경 이력

| 날짜 | 내용 |
| :--- | :--- |
| 2026-12-31 | 저장소 설정 적용, 수석비서 기억 이전, Slack 토큰 정리, Paseo 스킬·MCP 연결, Solar 전환, 아침 브리핑 예약 작업 추가 |
| 2026-12-31 | SOUL.md 5번 원칙(클라우드 두뇌 민감 자료 차단) 추가. 아침 브리핑 메일 미리보기는 예외 허용 |
| 2026-12-31 | 아침 브리핑의 Gmail·캘린더 수집을 Hermes 커넥터 방식으로 전환 |
| 2026-12-31 | Obsidian 볼트(모닝리빙_세컨브레인)를 inputs/vault로 연결하는 스크립트 추가 |
| 2026-12-31 | SOUL 5번 원칙에 지식 창고 민감 경로(raw, 거래처, 고객방문, 견적·거래명세서·세금계산서 대장, 단가표) 명시 |
| 2026-12-31 | SOUL 4장 자체 검수 보고 규칙 추가 (파일 재확인 · 항목별 대조 · 근거 인용 표 보고) |
| 2026-12-31 | SOUL 5장 업무별 두뇌 선택 기준 추가 (AS 기술 진단은 Solar, 견적·거래처·고객 자료는 Gemma) |
| 2026-12-31 | AGENTS.md에 워크스페이스 루트(`C:\Users\82102`)와 절대 경로 표 추가, kanban-manager 1.1.0 (프로젝트 폴더 이름 규칙·폴더 1개) |
| 2026-12-31 | 질문·승인 대기 시간 30분으로 연장 (`approvals.timeout`, `agent.clarify_timeout` = 1800) |
| 2026-12-31 | AGENTS.md에 지식 창고 작업 규칙 추가 (볼트 CLAUDE.md → wiki/index.md 먼저 읽기, 기본 읽기 전용, 명시 요청 시에만 위키 저장) |

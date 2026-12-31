# Hermes Agent Team Setup (`hermes_manuals`)

수석비서(Orchestrator) + 5대 전문 에이전트(컨설팅 분석가, 강의 자료 제작자, AS 진단가, 임베디드 설계자, 행정/재무 관리자) 체계를 **Hermes Agent** 표준 구조에 맞게 분리·구성한 설정 및 매뉴얼 저장소입니다.

## 📁 저장소 파일 구성

| 파일 경로 | 용도 | 대상 독자 |
| :--- | :--- | :--- |
| [`SOUL.md`](SOUL.md) | 수석비서 기본 정체성, 지휘 체계, 5대 절대 안전 원칙 (Read-Only, 외부 액션 승인제, 출처 명시/추측 금지, 기밀 유출 차단, 클라우드 두뇌 민감 자료 차단) | Hermes Agent (`~/.hermes/SOUL.md`) |
| [`AGENTS.md`](AGENTS.md) | 워크스페이스 폴더 규약(`inputs/`, `projects/`), 5대 전문 에이전트 R&R·허용 Toolsets, 도메인별 안전 수칙, 산출물 핸드오프 메타데이터 | Hermes Agent (프로젝트 루트 `AGENTS.md`) |
| [`skills/kanban-manager/SKILL.md`](skills/kanban-manager/SKILL.md) | Hermes 표준(`agentskills.io` 규격) 칸반 프로젝트 상태 관리 스킬 | Hermes Agent (`~/.hermes/skills/kanban-manager/`) |
| [`skills/kanban-manager/templates/kanban_template.md`](skills/kanban-manager/templates/kanban_template.md) | Obsidian Kanban 플러그인 호환 4단계(`To Do / In Progress / Review / Done`) 보드 템플릿 | `kanban-manager` 스킬 참조 리소스 |
| [`SETUP_LOG.md`](SETUP_LOG.md) | 현재 PC 설정 기록(모델, Slack, Paseo MCP, 예약 작업)과 재설치 복원 순서 | 사용자 / 재설치 시 |
| [`memories/`](memories/) | Hermes 기억 파일 (`MEMORY.md`, `USER.md`) 현재본 | Hermes Agent (`~/.hermes/memories/`) |
| [`skills/paseo*/`](skills/) | Paseo 코딩 에이전트 지휘 스킬 4종 (paseo, advisor, committee, handoff) | Hermes Agent (`~/.hermes/skills/`) |
| [`config/mcp_servers.paseo.yaml`](config/mcp_servers.paseo.yaml) | Paseo MCP 연결 설정 조각 (토큰은 환경변수 참조) | `config.yaml` 복원용 |
| [`morning_brief/`](morning_brief/) | 평일 07:00 아침 브리핑 예약 작업 (자료 수집 스크립트, 지시문, 등록 스크립트) | Hermes Agent (`~/.hermes/scripts/`, cron) |
| [`hermes_manual.md`](hermes_manual.md) | 프로젝트 시작법, 승인 워크플로우, 5개 전문 에이전트 전체 요청 프롬프트 템플릿 | 사용자 (대표 / 승인권자) |

---

## ⚡ Hermes Agent 적용 방법

### 1. 정체성(`SOUL.md`) 및 스킬(`kanban-manager`) 등록
```bash
# 1) 기본 정체성 적용 (기존 SOUL.md가 있다면 백업 후 복사 또는 심볼릭 링크)
mkdir -p ~/.hermes/skills
cp SOUL.md ~/.hermes/SOUL.md

# 2) kanban-manager 스킬 설치
cp -r skills/kanban-manager ~/.hermes/skills/
```

### 2. 작업 워크스페이스 디렉토리 초기화
실제 업무를 수행할 프로젝트 루트에 `AGENTS.md`를 두고 입력 폴더(`inputs/`)와 산출물 폴더(`projects/`)를 생성합니다.

```bash
mkdir -p inputs/{vault,manuals,rfp_specs,lectures,contracts} projects
```
> 이미 다른 경로에 Obsidian Vault나 매뉴얼 폴더가 있다면 복사할 필요 없이 심볼릭 링크(`ln -s /기존/경로 inputs/vault`)로 연결해 두면 원본을 유지한 채 Read-Only 참조가 가능합니다.

### 3. 권장 안전 설정 확인
- Hermes 설정(`~/.hermes/config.yaml`)에서 위험 셸 명령 및 외부 전송 도구에 대한 **승인 모드(approval mode)**를 활성화(`manual` 또는 `smart`)해 두면 `SOUL.md`·`AGENTS.md`의 프롬프트 가드레일과 시스템 레벨 차단이 이중으로 작동합니다.
- 실제 업무 지시 예시와 프롬프트 템플릿은 [`hermes_manual.md`](hermes_manual.md)를 참고하세요.

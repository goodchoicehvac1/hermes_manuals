---
name: kanban-manager
description: 프로젝트 생성, 태스크 분해, 5대 전문 에이전트 작업 배정 및 칸반 4단계(To Do → In Progress → Review → Done) 상태 추적이 필요할 때 사용한다. 단순 단발성 질의응답에는 사용하지 않는다.
version: 1.1.0
metadata:
  hermes:
    category: productivity
    tags:
      - kanban
      - orchestration
      - project-management
      - obsidian
    requires_toolsets:
      - todo
      - filesystem
---

# Kanban Manager — 중앙 프로젝트 상태 및 워크플로우 관리 스킬

수석비서(Orchestrator)가 프로젝트의 전체 생명주기를 `To Do → In Progress → Review → Done` 4단계로 통제하고, 세션 내 작업 추적(`todo` 내장 도구)과 영구 칸반 보드(`projects/{YYYY-MM-DD}_{project_slug}/kanban.md`, Obsidian Kanban 플러그인 호환)를 동기화하는 절차다.

## When to Use
- 사용자가 `"Kanban으로 [프로젝트명] 시작해 줘"` 또는 다단계 프로젝트 업무를 요청할 때
- 5대 전문 에이전트(`consulting-analyst`, `lecture-creator`, `as-diagnostician`, `embedded-architect`, `admin-finance`)에게 작업을 배정하거나 진행 상태를 갱신할 때
- 에이전트가 초안 작성을 마쳐 `Review` 검수를 요청하거나, 사용자가 최종 `"승인"`을 내려 `Done`으로 전환할 때

### When NOT to Use
- 파일 생성이나 에이전트 위임이 필요 없는 단순 개념 질문·짧은 단발성 대화
- 존재하지 않는 가상 함수(`todo_list.create_task` 등)를 호출하려는 경우 — 반드시 Hermes 내장 `todo` 도구와 실제 `kanban.md` 파일 읽기/쓰기 도구를 사용한다.

## Procedure

### 1단계: 프로젝트 초기화 (Project Initialization)
0. **프로젝트 폴더 이름 규칙 (반드시 지킴):**
   - 위치: `C:\Users\82102\projects\` 바로 아래, 프로젝트당 **폴더 1개**.
   - 이름: `YYYY-MM-DD_slug` — 날짜는 프로젝트 시작일, `slug`는 영문 소문자·숫자와 **밑줄(`_`)만** 사용 (하이픈·공백·한글 금지). 예: `2026-12-31_odu01_e416_diag`
   - 만들기 전에 `projects\`를 먼저 확인해, 같은 프로젝트 폴더가 이미 있으면 **새로 만들지 말고 그 폴더를 계속 쓴다.**
   - 폴더 안에 또 프로젝트 폴더를 만들지 않는다. 폴더 이름을 바꾸거나 합쳐야 하면 사용자에게 먼저 알리고, 예전 폴더 삭제는 사용자 승인 후에만 한다.
   - 정한 폴더의 **절대 경로**를 첫 보고에 적고, 이후 모든 보고에 같은 경로를 쓴다.
1. 위 규칙에 맞는 `projects/{YYYY-MM-DD}_{project_slug}/` 디렉토리를 생성한다.
2. 이 스킬 폴더의 `templates/kanban_template.md` 양식을 기반으로 `projects/{YYYY-MM-DD}_{project_slug}/kanban.md` 파일을 생성한다.
3. 사용자의 요청을 구체적인 태스크 단위(`TASK-01`, `TASK-02`, ...)로 분해하고, 각 태스크에 담당 전문 에이전트(`@consulting-analyst` 등)와 예상 산출물 파일명을 지정하여 `## To Do` 컬럼에 등록한다.
4. 현재 세션의 실행 순서를 Hermes 내장 `todo` 도구에도 동일하게 등록한다.

### 2단계: 에이전트 배정 및 실행 (`To Do → In Progress`)
1. 착수할 태스크를 `kanban.md`의 `## To Do`에서 `## In Progress`로 이동시키고 착수 시각/일자를 기록한다.
2. `AGENTS.md`에 정의된 해당 전문 에이전트의 **필수 입력 자료(Inputs)**와 **금지 권한(Prohibitions)**을 브리핑에 포함하여 작업을 수행(또는 `delegate_task`로 하위 에이전트에 위임)한다.
3. 산출물 초안은 반드시 `projects/{YYYY-MM-DD}_{project_slug}/` 하위에 공통 YAML 헤더(`status: "DRAFT"`)를 포함해 저장한다.

### 3단계: 자체 검수 및 보고 (`In Progress → Review`)
1. 초안 파일이 생성되면 아래 2가지 항목을 먼저 자체 검증한다:
   - **출처 명시 여부:** 로컬 근거 자료(`inputs/vault/`, `inputs/manuals/`, `inputs/rfp_specs/`, `inputs/contracts/`)의 파일명과 섹션/페이지가 인용되었는가?
   - **가드레일 준수 여부:** 매뉴얼 미기재 내용 추측, 원본 파일 수정, 외부 발송/결제 시도, 민감정보 웹 검색 노출이 없었는가?
2. 검증 통과 시 산출물 헤더를 `status: "REVIEW"`로, `kanban.md` 내 해당 카드를 `## Review` 컬럼으로 이동한다.
3. 사용자에게 핵심 요약, 산출물 경로, 확인/승인이 필요한 사항을 보고한다.

### 4단계: 사용자 최종 승인 및 완료 (`Review → Done`)
1. 사용자가 명시적 승인(`"승인"`, `"확정"`, `"다음 단계 진행"`)을 내린 경우에만 해당 카드를 `## Done` 컬럼으로 이동하고 `[x]` 체크 표시 및 산출물 헤더를 `status: "APPROVED"`로 갱신한다.
2. 수정 지시가 있을 경우 카드를 다시 `## In Progress`로 되돌리고 피드백을 반영한다.

## Pitfalls
- **가상 도구 호출 금지:** `todo_list.create_task()`나 `todo_list.assign_task()` 같은 존재하지 않는 API를 호출하지 마라. 세션 추적은 내장 `todo` 도구, 영구 기록은 `kanban.md` 파일 편집으로 수행한다.
- **무승인 `Done` 전환 금지:** 에이전트가 초안 작성을 마쳤다고 해서 곧바로 `## Done`으로 옮기지 마라. 사용자 승인 전 최종 종착지는 항상 `## Review`다.
- **원본 폴더 오염 금지:** `inputs/` 폴더 내부에는 어떠한 칸반 파일이나 임시 메모도 생성하지 마라.

## Verification
작업 단계 전환이 끝날 때마다 아래 항목을 확인한 뒤 응답을 마무리한다:
1. `C:\Users\82102\projects\{YYYY-MM-DD}_{project_slug}\kanban.md` 파일이 실제 디스크에 존재하고, 같은 프로젝트의 폴더가 하나뿐이며, 4개 컬럼(`To Do`, `In Progress`, `Review`, `Done`) 구조가 깨지지 않았는가?
2. `Review` 또는 `Done`에 있는 모든 태스크 카드에 실제 생성된 산출물 파일 상대 경로 링크가 연결되어 있는가?
3. 사용자 승인 없이 `Done` 또는 `status: "APPROVED"`로 표시된 항목이 없는가?

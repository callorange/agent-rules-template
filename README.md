# Agent Rules Template

<a id="project-purpose"></a>

새 프로젝트에 AI 에이전트의 공통 작업 규칙을 설치하고 업데이트하는 템플릿입니다. 현재 버전은 **5.1.0**입니다.

`AGENTS.md`에 작업 권한, 사용자 파일 보호, 검증과 보고의 기본 원칙을 담습니다.
언어·프레임워크별 규칙은 관련 작업에만 적용하고, 프로젝트 고유 설정은 `Project Rules`에 작성합니다.

| 사용 목적 | 설치 방식 | 파일 위치 |
| --- | --- | --- |
| 팀이 같은 규칙을 공유 | [프로젝트 설치](#quick-start) | 대상 프로젝트 루트 |
| 저장소에 파일을 추가하지 않고 개인 기본값 사용 | [전역 설치](#global-install) | 사용자 홈과 각 프로그램의 지침 파일 |

두 방식이 함께 설정된 프로젝트에서는 프로젝트 설치본을 우선하고 전역 규칙을 중복 적용하지 않습니다.

<a id="quick-start"></a>

## 빠른 시작

Python 3.10 이상, `uv`, Git을 준비하고 **규칙을 적용할 프로젝트 루트**에서 실행하세요.
템플릿 저장소를 따로 복제하거나 빌드할 필요가 없습니다.

```bash
uvx --from git+https://github.com/callorange/agent-rules-template.git agent-rules
```

프로젝트의 상위 폴더에서 실행할 때는 명령 끝에 `--project ./my-project`를 붙이세요. `my-project`를 실제 폴더 이름으로 바꾸세요.
업데이트할 때도 같은 명령을 실행합니다. 실행한 패키지에 포함된 규칙이 적용됩니다.

패키지를 설치한 환경에서는 `agent-rules`를 직접 실행할 수 있습니다. 이후 예시에서는 이 짧은 명령을 사용합니다.
패키지를 설치하지 않았다면 위 `uvx` 명령 전체 뒤에 예시의 옵션만 붙이세요.

### 설치 결과 확인

| 생성·갱신되는 항목 | 용도 |
| --- | --- |
| `AGENTS.md` | 공통 규칙과 프로젝트 고유 지침 |
| `rules/` | 언어, 프레임워크, 아키텍처, 패키징별 규칙 |
| `guides/` | 규칙과 작업 지침을 설계할 때 선택적으로 읽는 자료 |
| `.agents/skills/` | 공용 스킬 |
| `.agent-rules-template.json` | 다음 업데이트와 제거에 쓰는 설치 기록 |

기존 `AGENTS.md`에 템플릿 관리 표시가 없으면 기존 내용을 `# Project Rules` 아래에 보존합니다.
처음 설치한 뒤 변경 내역을 확인하고 공통 규칙과 중복되거나 충돌하는 기존 지침을 정리하세요.

<a id="activation-template"></a>

## 프로젝트별 초기 설정

설치한 `AGENTS.md`에서는 **`# Project Rules` 아래에만** 프로젝트 지침을 작성하세요.
기존 문서나 설정 파일에 이미 정의된 규칙은 해당 경로와 적용 조건을 적으면 됩니다.
프로젝트의 구체적인 설정과 지침이 공용 기본값보다 우선합니다.

기존 문서 구조를 우선하세요. 필요하면 사용 안내는 `docs/guides/`, 개발·운영 규약은 `docs/governance/`로 구분할 수 있습니다.
공유 규약은 한 곳에서 관리하고 `Project Rules`에는 경로와 적용 조건을 적으세요. 예를 들어 “배포 설정을 변경할 때는 `docs/governance/deployment.md`를 확인한다”처럼 연결합니다.

초기 설정이나 정비가 필요하면 에이전트에게 다음처럼 요청하세요. [project-governance](skills/project-governance/SKILL.md)는 일반 개발 작업에는 자동 적용되지 않습니다.

> project-governance로 기존 문서와 설정을 검토하고, 문서 구조를 유지하면서 Project Rules에 핵심 지침과 작업별 참조 조건을 정리해 줘.

### 작성 예시

아래는 Django API 프로젝트의 예시입니다. 실제 경로와 검증 명령에 맞춰 바꾸세요.

```markdown
- 주문 접수와 재고 관리를 담당하는 Python·Django 서비스입니다.
- `src/orders/`는 주문 처리, `src/inventory/`는 재고 관리를 담당합니다.
- 주문 API를 변경할 때는 기존 모바일 앱의 오류 응답 형식을 유지합니다.
- 재고 갱신 로직을 수정할 때는 데이터베이스 트랜잭션 경계도 확인합니다.
- 주문 테스트는 `uv run pytest tests/orders`, 정적 검사는 `uv run ruff check .`로 실행합니다.
- 운영 마이그레이션과 배포는 CI에서만 실행합니다.
```

### 설정 체크리스트

프로젝트에 필요한 항목만 작성하세요.

- [ ] 프로젝트 목적, 기술 스택, 주요 디렉터리별 역할
- [ ] 경로별로 적용할 규칙과 프로젝트 예외
- [ ] 빌드·테스트·정적 검사 명령과 자동 생성 파일 처리 방식
- [ ] 공개 API 범위, 호환성 제약, 문서·커밋 언어
- [ ] 외부 의존성 도입과 배포 권한, 운영 환경 제약
- [ ] 버전을 관리한다면 기준 파일, 변경 시점, 릴리스 절차 또는 관련 문서

<a id="module-usage"></a>

### 적용 확인

에이전트의 새 세션에서 실제 작업 하나를 예로 들어 다음처럼 확인하세요.

> 주문 API를 수정하기 전에 적용할 규칙 파일과 실행할 검증 명령을 알려줘. 파일은 아직 수정하지 마.

위 예시에서는 `AGENTS.md`와 함께 `rules/styles/python.md`, `rules/frameworks/django.md`,
`rules/architecture/backend-api.md`가 관련됩니다. ORM도 변경한다면 `rules/architecture/database-orm.md`를 추가로 확인합니다.

<a id="global-install"></a>

## 개인 전역 설치

개인 규칙을 여러 프로젝트에서 사용하려면 연결할 프로그램을 선택하세요.
예를 들어 Codex만 연결하려면 다음 명령을 실행합니다.

```bash
uvx --from git+https://github.com/callorange/agent-rules-template.git agent-rules --global --agent codex
```

**`--agent`를 생략하면 설치 여부와 관계없이 아래 세 프로그램의 지침 파일을 모두 구성합니다.**

| `--agent` 값 | 기본 연결 파일 | 설정 디렉터리 변경 |
| --- | --- | --- |
| `codex` | `~/.codex/AGENTS.md` | `CODEX_HOME` |
| `claude-code` | `~/.claude/CLAUDE.md` | `CLAUDE_CONFIG_DIR` |
| `antigravity` | `~/.gemini/GEMINI.md` | 기본 경로 사용 |

- 공용 규칙은 `~/.agent-rules-template/`에 설치합니다. 각 지침 파일에는 공용 규칙을 읽도록 안내하는 블록을 추가하고 기존 개인 지침을 보존합니다.
- `--agent`를 반복하면 여러 프로그램을 선택할 수 있습니다. 한 프로그램만 업데이트해도 이미 연결된 다른 프로그램이 같은 공용 규칙을 사용합니다.
- 설정 디렉터리는 절대경로로 지정하세요. 위치를 바꾸기 전에 기존 연결을 먼저 해제하세요.
- 지침 파일은 UTF-8이어야 하며 심볼릭 링크와 junction 경로는 지원하지 않습니다. Codex의 `AGENTS.override.md`에 내용이 있으면 설치를 중단합니다.

설치 후 새 세션에서 에이전트가 공용 `AGENTS.md`를 읽는지 확인하세요.
전역 설치는 프로그램의 스킬 메뉴나 슬래시 명령을 등록하지 않으며 원격 환경에 자동으로 전파되지 않습니다.

## CLI 명령 빠른 참조

| 작업 | 명령 |
| --- | --- |
| 현재 프로젝트 설치·업데이트 | `agent-rules` |
| 지정 프로젝트 설치·업데이트 | `agent-rules -p ./my-project` |
| 전역 설치·업데이트 | `agent-rules -g` |
| Codex와 Claude Code 연결 | `agent-rules -g -a codex -a claude-code` |
| 현재 프로젝트에서 제거 | `agent-rules --uninstall` |
| 지정 프로젝트에서 제거 | `agent-rules --uninstall -p ./my-project` |
| Codex 연결만 해제 | `agent-rules --uninstall -g -a codex` |
| 모든 연결 해제 및 전역 설치 제거 | `agent-rules --uninstall -g` |
| 도움말 | `agent-rules -h` |

`-p`(`--project`)와 `-g`(`--global`)는 함께 사용할 수 없습니다. `-a`(`--agent`)는 전역 전용입니다.
별도로 빌드한 배포본을 적용할 때는 `--bundle` 뒤에 해당 디렉터리 경로를 지정합니다.

<a id="synchronization"></a>

## 업데이트·제거 및 충돌 해결

프로젝트와 전역 설치 모두 5.0부터 배포에서 빠진 파일 중 **이전 설치 기록과 일치하는 파일만 자동 삭제**합니다.
텍스트는 기존 해시 정책에 따라 BOM, 줄바꿈 형식과 끝의 빈 줄 차이 등을 무시합니다.
수정된 제외 파일은 경로를 알리고 사용자 소유로 남깁니다. 추가 파일과 `Project Rules`도 유지하며 비어 있는 이전 관리 폴더만 정리합니다.
이전처럼 제외된 스킬 폴더 전체를 유지하려면 **업데이트할 때** `--keep-orphans`를 지정하세요.

`AGENTS.md`의 `agent-rules-template:managed:start`와 `agent-rules-template:managed:end` 사이가 공통 관리 블록입니다.
이 블록과 설치 기록, 관리 파일은 직접 편집하거나 자동 포맷하지 마세요.
프로젝트별 예외는 `Project Rules` 또는 별도로 만든 규칙 파일에 작성하세요.

<a id="sync-options"></a>

### 업데이트 옵션과 삭제 범위

| 옵션 | 적용 결과 |
| --- | --- |
| 생략 | 계속 배포되는 관리 영역에 로컬 변경이 있으면 중단합니다. |
| `-f`, `--force` | 계속 배포되는 관리 영역을 배포본으로 복원합니다. `Project Rules`는 보존합니다. |
| `--replace` | 프로젝트 `AGENTS.md` 전체를 재생성합니다. **기존 `Project Rules`도 삭제합니다.** 다른 관리 파일의 변경은 보호합니다. |
| `--replace --force` | `AGENTS.md` 전체를 재생성하고 계속 배포되는 다른 관리 파일의 변경도 덮어씁니다. |
| `--keep-orphans` | 배포에서 통째로 빠진 이전 관리 디렉터리를 그대로 보존합니다. |
| `--clean-orphans` | 배포에서 제외된 이전 관리 디렉터리를 **사용자가 추가·수정한 파일까지 포함해 삭제합니다.** |

디렉터리 옵션은 이번 업데이트에서 관리 파일이 모두 빠진 하위 폴더에 적용됩니다. 유지되는 폴더의 개별 제외 파일은 기본 정리 기준을 따릅니다.
정리 경고가 표시되면 업데이트 결과를 확인하고 안내된 임시 경로에 필요한 파일이 남았는지 확인하세요.
`--force`만으로 제외된 수정 파일을 삭제하지 않습니다. **`-y`와 `--yes`는 `--clean-orphans`와 같은 삭제 승인**이므로 주의하세요.

이전 업데이트로 이미 사용자 소유가 된 파일은 정리 옵션으로도 삭제하지 않습니다. 2.x에서 3.x 또는 4.x로 업데이트할 때 남은 `.agents/skills/python-ecosystem-kb/`가 한 예입니다.
사용하지 않으면 기존 지침의 호출·참조를 정리하고 직접 추가하거나 수정한 내용을 백업한 뒤 해당 폴더만 제거하세요.
계속 사용하려면 프로젝트에서 직접 관리하세요. 이후 템플릿 업데이트에는 포함되지 않습니다.

### 업데이트가 중단되면

| 원인 | 해결 방법 |
| --- | --- |
| 관리 영역을 직접 수정함 | 필요한 변경을 `Project Rules` 등에 옮긴 뒤 `--force`로 복원합니다. |
| 프로젝트 파일과 설치 경로가 겹침 | 파일을 백업하고 경로를 정리합니다. `--force`로도 사용자 소유 파일을 덮어쓸 수 없습니다. |
| 설치 기록 누락·손상 | 마지막 정상 설치의 `.agent-rules-template.json`을 복구합니다. 전역 연결 기록은 `.global-connections.json`입니다. |
| 프로젝트 관리 표시 손상 | 고유 지침을 먼저 백업한 뒤 `--replace`로 재생성합니다. 전역 설치에는 사용할 수 없습니다. |

동기화 중에는 대상 파일을 동시에 수정하지 마세요. 적용 중 예외가 발생하면 도구가 변경 파일 복구를 시도합니다.
강제 종료·전원 장애·동시 편집 시에는 복구가 보장되지 않습니다. 재실행 전에 변경 내역과 설치 기록을 마지막 정상 상태와 비교하세요.
전역 연결에 실패해도 공용 규칙은 이미 갱신됐을 수 있습니다. 오류에 표시된 경로와 설정을 확인한 뒤 다시 실행하세요.

### 제거 시 보존되는 내용

- 프로젝트에서 제거하면 공통 관리 블록, 수정되지 않은 관리 파일과 설치 기록을 지웁니다. 사용자 작성 내용과 추가·수정 파일은 보존합니다.
- 기본 `Project Rules` 골격만 남는 `AGENTS.md`는 제거합니다. 보존된 파일은 재설치 시 경로 충돌이 발생할 수 있습니다.
- 전역에서 프로그램을 지정해 제거하면 해당 연결만 해제합니다. 수정된 연결 블록은 먼저 복원해야 합니다. 개인 지침 파일은 비어도 남습니다.
- `--uninstall`과 `--force`, `--replace`, `--bundle`, 디렉터리 정리 옵션(`-y` 포함)은 함께 사용할 수 없습니다.

<a id="project-layout"></a>

## 저장소 구조

| 원본 | 설치되는 위치와 역할 |
| --- | --- |
| [rules/core/](rules/core/) | 공통 지침을 하나의 `AGENTS.md`로 병합 |
| [rules/](rules/)의 기술별 디렉터리 | `rules/`에 배치하고 작업에 따라 선택 |
| [guides/](guides/) | `guides/`에 배치하는 선택형 설계 참고 자료 |
| [skills/](skills/) | `.agents/skills/`에 배치하는 공용 스킬 |

이 저장소의 루트 `.agents/`는 유지보수 전용입니다. 설치 도구는 [빌드 스크립트](scripts/build_dist.py)가 조립한 [배포본](agent_rules_template/bundle/)을 사용합니다.

<a id="maintenance"></a>

## 템플릿 유지보수

이 저장소에 기여할 때는 [AGENTS.md](AGENTS.md)의 버전 정책과 [변경 이력](CHANGELOG.md)을 확인하세요.
개발·빌드는 UTF-8을 기본으로 하며 Python에서 텍스트 파일을 읽고 쓸 때는 인코딩을 명시합니다.
배포본을 직접 수정하지 말고 원본을 변경한 뒤 저장소 루트에서 다음 순서로 검증하세요.

```bash
python .agents/skills/rule-validator/scripts/validate_rules.py --pre-build
python scripts/build_dist.py
python .agents/skills/rule-validator/scripts/validate_rules.py --post-build
python -m unittest discover -s tests -v
```

세부 검사 기준은 [rule-validator](.agents/skills/rule-validator/SKILL.md)를 참고하세요.

<a id="license"></a>

## 라이선스

[MIT License](LICENSE.md)

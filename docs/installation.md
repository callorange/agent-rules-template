# 설치 및 관리 안내

[프로젝트 소개](../README.md) · [규칙과 스킬 사용 안내](usage.md)

팀이 규칙을 공유하려면 [프로젝트 설치](#quick-start)를, 여러 프로젝트에 개인 기본값을 적용하려면 [전역 설치](#global-install)를 선택하세요.
프로젝트에 설치 기록(`.agent-rules-template.json`)과 템플릿이 관리하는 `AGENTS.md`가 함께 있으면 프로젝트 설치본을 우선하고 전역 규칙을 중복 적용하지 않습니다.

이미 설치했다면 [설치 버전](#installed-version)과 [변경 이력](../CHANGELOG.md)을 확인한 뒤 필요한 작업을 선택하세요.

[CLI 명령](#cli-reference) · [업데이트](#synchronization) · [삭제 범위](#sync-options) · [충돌 해결](#troubleshooting) · [제거와 재설치](#uninstall)

<a id="prerequisites"></a>

## 설치 전 준비

`uvx`로 실행하려면 Python 3.10 이상과 `uv`가 필요합니다. Git 주소를 사용할 때는 Git도 필요합니다. 템플릿 저장소를 따로 복제하거나 빌드할 필요가 없습니다.
패키지가 설치된 환경에서는 `agent-rules`를 직접 실행할 수 있습니다. 설치하지 않았다면 짧은 명령의 `agent-rules` 부분을 아래 프로젝트 설치 명령 전체로 바꾸고 뒤에 옵션을 붙이세요.

<a id="quick-start"></a>

## 프로젝트 설치

처음 설치할 때는 기존 파일을 어떻게 처리하는지 먼저 확인하세요.

- 기존 `AGENTS.md`에 템플릿 관리 표시가 없으면 기본 설치는 기존 내용을 `# Project Rules` 아래에 보존합니다. **`--replace`를 지정하면 기존 내용이 삭제됩니다.**
- `rules/` 등 새 관리 경로에 이미 있는 파일은 형식과 해시가 배포본과 같으면 관리 대상에 편입되어 이후 제거 시 삭제될 수 있습니다. 다르면 설치를 중단합니다.
- 관리 표시가 남아 있는데 설치 기록이 없으면 설치를 중단합니다. [충돌 해결](#troubleshooting)과 [제거 후 재설치](#uninstall)를 확인하세요.

**규칙을 적용할 프로젝트 루트**에서 실행하세요.

```bash
uvx --from git+https://github.com/callorange/agent-rules-template.git agent-rules
```

프로젝트의 상위 폴더에서 실행할 때는 명령 끝에 `--project ./my-project`를 붙이세요. `my-project`를 실제 폴더 이름으로 바꾸세요.

<a id="installed-files"></a>

### 설치 결과 확인

| 생성·갱신되는 항목 | 용도 |
| --- | --- |
| `AGENTS.md` | 공통 규칙과 프로젝트 고유 지침 |
| `rules/` | 작업별 절차와 언어, 프레임워크, 아키텍처, 패키징별 규칙 |
| `rules/guides/` | 작업 지침 설계와 브랜치 전략 추천에 필요한 선택형 자료 |
| `.agents/skills/` | 공용 스킬 |
| `.agent-rules-template.json` | 다음 업데이트와 제거에 쓰는 설치 기록 |

처음 설치한 뒤 변경 내역을 확인하고 공통 규칙과 중복되거나 충돌하는 기존 지침을 정리하세요.
[프로젝트별 초기 설정](usage.md#activation-template)에 따라 프로젝트 지침을 작성하고 [적용 결과](usage.md#module-usage)를 확인하세요.

<a id="global-install"></a>

## 개인 전역 설치

개인 규칙을 여러 프로젝트에서 사용하려면 연결할 프로그램을 선택하세요.
**`--agent`를 생략하면 프로그램의 설치 여부와 관계없이 아래 세 프로그램의 지침 파일을 모두 구성합니다.**

Codex만 연결하려면 다음 명령을 실행하세요.

```bash
uvx --from git+https://github.com/callorange/agent-rules-template.git agent-rules --global --agent codex
```

| `--agent` 값 | 기본 연결 파일 | 설정 디렉터리 변경 |
| --- | --- | --- |
| `codex` | `~/.codex/AGENTS.md` | `CODEX_HOME` |
| `claude-code` | `~/.claude/CLAUDE.md` | `CLAUDE_CONFIG_DIR` |
| `antigravity` | `~/.gemini/GEMINI.md` | 기본 경로 사용 |

- 공용 규칙은 `~/.agent-rules-template/`에 설치합니다. 각 지침 파일에는 공용 규칙을 읽도록 안내하는 블록을 추가하고 기존 개인 지침을 보존합니다.
- `--agent`를 반복하면 여러 프로그램을 선택할 수 있습니다. 한 프로그램만 업데이트해도 이미 연결된 다른 프로그램이 같은 공용 규칙을 사용합니다.
- 설정 디렉터리는 절대경로로 지정하세요. 위치를 바꾸기 전에 기존 연결을 먼저 해제하세요.
- 지침 파일은 UTF-8이어야 하며 심볼릭 링크와 junction 경로는 지원하지 않습니다. Codex를 설치·업데이트 대상에 포함한 경우, `AGENTS.override.md`에 내용이 있으면 해당 명령을 중단합니다.

설치 후 새 세션에서 에이전트가 공용 `AGENTS.md`를 읽는지 확인하세요.
전역 설치는 프로그램의 스킬 메뉴나 슬래시 명령을 등록하지 않으며 원격 환경에 자동으로 전파되지 않습니다.

<a id="installed-version"></a>

## 설치 버전 확인

마지막으로 적용한 템플릿 버전은 설치 기록의 `installed_version`에서 확인하세요.

`main`에 반영된 배포본과 별도로 공식 공개한 산출물이 정식 버전입니다. 작업 브랜치의 여러 개발본은 같은 예정 버전을 쓸 수 있습니다. 개발본을 시험할 때는 재현을 위해 Git 커밋도 함께 기록하세요. [공개 계약과 호환성](../AGENTS.md#공개-계약과-호환성)에서 기존 사용 방식의 보호 범위를 확인할 수 있습니다.

| 설치 방식 | 설치 기록 |
| --- | --- |
| 프로젝트 | 프로젝트 루트의 `.agent-rules-template.json` |
| 전역 | `~/.agent-rules-template/.agent-rules-template.json` |

[README에 표시된 버전](../README.md#project-purpose)과 실제 설치 버전은 다를 수 있습니다. 특히 `--bundle`을 지정하면 선택한 배포본의 버전이 기록됩니다.
`agent-rules`에는 `--version` 옵션이 없습니다. CLI 패키지 자체의 버전은 패키지를 설치한 Python 환경에서 다음 명령으로 확인하세요.

```bash
python -c "from importlib.metadata import version; print(version('agent-rules-template'))"
```

<a id="cli-reference"></a>

## CLI 명령 빠른 참조

패키지를 직접 설치하지 않았다면 [`uvx`로 실행하는 방법](#prerequisites)을 확인하세요.
업데이트나 제거 전에는 [옵션별 삭제 범위](#sync-options)와 [제거 시 보존되는 내용](#uninstall)을 확인하세요.

| 작업 | 명령 |
| --- | --- |
| 현재 프로젝트 설치·업데이트 | `agent-rules` |
| 지정 프로젝트 설치·업데이트 | `agent-rules -p ./my-project` |
| 전역 설치·업데이트, 모든 지원 프로그램 연결 | `agent-rules -g` |
| Codex와 Claude Code 연결 | `agent-rules -g -a codex -a claude-code` |
| 현재 프로젝트에서 제거 | `agent-rules --uninstall` |
| 지정 프로젝트에서 제거 | `agent-rules --uninstall -p ./my-project` |
| Codex 연결만 해제 | `agent-rules --uninstall -g -a codex` |
| 모든 연결 해제 및 전역 설치 제거 | `agent-rules --uninstall -g` |
| 도움말 | `agent-rules -h` |

`-p`(`--project`)와 `-g`(`--global`)는 함께 사용할 수 없습니다. `-a`(`--agent`)는 전역 전용입니다.

<a id="local-wheel"></a>

### 로컬 wheel 또는 별도 배포본 사용

- **wheel에 포함된 CLI와 규칙**을 사용하려면 [프로젝트 설치](#quick-start) 또는 [전역 설치](#global-install) 명령에서 `uvx --from` 뒤의 Git 주소를 로컬 `.whl` 파일 경로로 바꾸세요. 설치 대상과 옵션은 그대로 유지합니다.
- **같은 CLI로 별도 배포본**을 설치하려면 `agent-rules` 뒤에 `--bundle`과 배포본 디렉터리 경로를 지정하세요. 이 디렉터리에는 `AGENTS.md`, `metadata.json`과 메타데이터에 기록된 관리 파일이 있어야 합니다.

<a id="synchronization"></a>

## 업데이트

1. [설치 버전](#installed-version) 이후의 [변경 이력](../CHANGELOG.md)을 확인하세요.
2. 적용할 버전의 패키지나 배포본을 준비하세요. `agent-rules`를 직접 실행하면 설치된 패키지에 포함된 규칙을 사용합니다. 패키지 자체는 자동으로 업데이트되지 않습니다. `--bundle`로 배포본을 지정하면 해당 배포본을 사용합니다.
3. [기본 설치 명령](#cli-reference)에 기존 설치 대상(`--project` 또는 `--global`과 필요한 `--agent`)을 지정하세요. 이전에 사용한 덮어쓰기·삭제 옵션은 [이번에 미치는 영향](#sync-options)을 확인하고 필요한 경우에만 추가하세요.

`AGENTS.md`의 `agent-rules-template:managed:start`와 `agent-rules-template:managed:end` 사이가 공통 관리 블록입니다.
이 블록과 설치 기록, 관리 파일은 직접 편집하거나 자동 포맷하지 마세요.
프로젝트별 예외는 `Project Rules` 또는 별도로 만든 규칙 파일에 작성하세요.

### 기본 정리 기준

프로젝트와 전역 설치 모두 5.0부터 기본적으로 배포에서 빠진 파일 중 **이전 설치 기록과 일치하는 파일만 자동 삭제**합니다.
텍스트는 기존 해시 정책에 따라 BOM, 줄바꿈 형식과 끝의 빈 줄 차이 등을 무시합니다.
수정된 제외 파일은 경로를 알리고 사용자 소유로 남깁니다. 추가 파일과 `Project Rules`도 유지하며 비어 있는 이전 관리 폴더만 정리합니다.
이전처럼 제외된 스킬 폴더 전체를 유지하려면 **업데이트할 때** `--keep-orphans`를 지정하세요.

<a id="sync-options"></a>

### 업데이트 옵션과 삭제 범위

| 옵션 | 적용 결과 |
| --- | --- |
| 생략 | 템플릿이 계속 관리하는 공통 지침이나 파일에 로컬 변경이 있으면 중단합니다. |
| `-f`, `--force` | 템플릿이 계속 관리하는 공통 지침과 파일을 배포본으로 복원합니다. `Project Rules`는 보존합니다. |
| `--replace` | 프로젝트 `AGENTS.md` 전체를 재생성합니다. **기존 `Project Rules`도 삭제합니다.** 다른 관리 파일의 변경은 보호합니다. |
| `--replace --force` | `AGENTS.md` 전체를 재생성하고 계속 배포되는 다른 관리 파일의 변경도 덮어씁니다. |
| `--keep-orphans` | 배포에서 통째로 빠진 이전 관리 디렉터리를 그대로 보존합니다. |
| `--clean-orphans` | 배포에서 제외된 이전 관리 디렉터리를 **사용자가 추가·수정한 파일까지 포함해 삭제합니다.** |

**디렉터리 정리 옵션을 따로 지정하지 않으면 `-y`와 `--yes`도 `--clean-orphans`와 같은 삭제 승인입니다.** `--force`만으로 배포에서 제외된 수정 파일을 삭제하지는 않습니다.

`--keep-orphans`와 `--clean-orphans`는 함께 사용할 수 없습니다. 폴더 단위로 처리되는 범위는 다음과 같습니다.

- 이번 업데이트에서 관리 파일이 모두 빠진 하위 폴더가 대상입니다. 예를 들어 스킬 하나가 배포에서 빠지면 해당 스킬 폴더에 적용됩니다.
- 계속 관리하는 폴더에 남아 있는 개별 제외 파일은 기본 정리 기준을 따릅니다.
- `rules/workflows/`, `rules/guides/` 등 [보호 경로](../agent_rules_template/scripts/sync.py)의 폴더 자체는 통째로 정리하지 않습니다. 마지막 관리 파일이 빠져도 그 파일은 개별 처리하므로 `--keep-orphans`를 지정해도 수정하지 않은 관리 파일은 삭제됩니다.

**이번에 폴더 전체를 삭제하면 그 안에서 이전 업데이트 때 사용자 소유로 전환된 파일도 함께 삭제됩니다.** 필요한 파일은 정리 대상 밖에 백업하세요.
정리 경고가 표시되면 업데이트 결과를 확인하고 안내된 임시 경로에 필요한 파일이 남았는지 확인하세요.

### 과거 업데이트에서 남은 폴더

이전 업데이트에서 이미 관리 대상에서 빠진 폴더 자체는 이후 정리 대상으로 다시 선택되지 않습니다. 2.x에서 3.x 또는 4.x로 업데이트할 때 남은 `.agents/skills/python-ecosystem-kb/`가 한 예입니다.
사용하지 않으면 기존 지침의 호출·참조를 정리하고 직접 추가하거나 수정한 내용을 백업한 뒤 해당 폴더만 제거하세요.
계속 사용하려면 프로젝트에서 직접 관리하세요. 이후 템플릿 업데이트에는 포함되지 않습니다.

<a id="troubleshooting"></a>

## 업데이트가 중단되면

| 원인 | 해결 방법 |
| --- | --- |
| 템플릿이 관리하는 공통 지침이나 파일을 직접 수정함 | 필요한 변경을 `Project Rules` 등에 옮긴 뒤 `--force`로 복원합니다. |
| 새 관리 경로에 배포본과 다른 프로젝트 파일이 있음 | 파일을 백업하고 경로를 정리합니다. `--force`로도 이 파일을 덮어쓸 수 없습니다. |
| 설치 기록 누락·손상 | 마지막 정상 설치의 `.agent-rules-template.json`을 복구합니다. 전역 연결 기록은 `.global-connections.json`입니다. |
| 프로젝트 관리 표시 손상 | 고유 지침을 먼저 백업한 뒤 `--replace`로 재생성합니다. 전역 설치에는 사용할 수 없습니다. |

동기화 중에는 대상 파일을 동시에 수정하지 마세요. 적용 중 예외가 발생하면 도구가 변경 파일 복구를 시도합니다.
강제 종료·전원 장애·동시 편집 시에는 복구가 보장되지 않습니다. 재실행 전에 변경 내역과 설치 기록을 마지막 정상 상태와 비교하세요.
전역 연결에 실패해도 공용 규칙은 이미 갱신됐을 수 있습니다. 오류에 표시된 경로와 설정을 확인한 뒤 다시 실행하세요.

<a id="uninstall"></a>

## 제거와 재설치

[CLI 명령 표](#cli-reference)에서 프로젝트 제거, 전역 연결 일부 해제, 전역 설치 전체 제거 중 원하는 범위를 선택하세요.

- 프로젝트에서 제거하면 설치 기록과 일치하는 공통 관리 블록과 관리 파일을 지우고 설치 기록을 삭제합니다. 사용자 작성 내용과 추가·수정 파일은 보존합니다.
- 관리 표시가 정상이어도 공통 관리 블록을 수정했다면 `AGENTS.md` 전체가 남습니다. 설치 기록 없이 관리 표시가 남아 있으면 재설치가 중단됩니다. 재설치 전에 사용자 내용을 백업하고 필요한 지침을 분리한 뒤 남은 관리 블록과 표시를 정리하세요.
- 기본 `Project Rules` 골격만 남는 `AGENTS.md`는 제거합니다. 보존된 파일은 재설치 시 경로 충돌이 발생할 수 있습니다.
- 전역에서 프로그램을 지정해 제거하면 해당 연결만 해제합니다. 수정된 연결 블록은 먼저 복원해야 합니다. 개인 지침 파일은 비어도 남습니다.
- `--uninstall`과 `--force`, `--replace`, `--bundle`, 디렉터리 정리 옵션(`-y` 포함)은 함께 사용할 수 없습니다.

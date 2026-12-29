# Agent Rules Template

<a id="project-purpose"></a>

신규·기존 프로젝트에 AI 에이전트의 공통 작업 규칙을 설치하고 업데이트하는 템플릿입니다. 현재 버전은 **6.3.0**입니다.

에이전트가 프로젝트의 설정과 관례에 맞춰 전문 지식을 활용하도록 해, 사용자가 매번 지시하거나 직접 처리하는 일을 줄입니다.
예를 들어 에이전트는 변경에 필요한 검증 명령을 프로젝트 설정에서 찾아 실행합니다. 작업 브랜치가 불분명하면 기존 관례를 조사한 뒤 근거와 선택지를 제시합니다.

[빠른 시작](#quick-start) · [공용 스킬](#shared-skills) · [업데이트와 제거](#synchronization) · [피드백과 보안 신고](#feedback) · [기여 안내](#maintenance)

**상세 사용 안내** · [설치 및 관리](docs/installation.md) · [규칙과 스킬 활용](docs/usage.md)

<a id="rule-selection"></a>

## 주요 특징

- **프로젝트 정책 우선** — 프로젝트의 구체적인 지침이 공용 기본값보다 우선합니다. 사용자가 정책으로 확정하고 기록을 요청하거나 승인한 기준만 저장해 다음 작업에 활용합니다.
- **작업에 맞는 규칙 선택** — `AGENTS.md`에 권한, 사용자 변경 보호, 검증과 보고 원칙을 담습니다. 작업별 절차와 기술별 규칙은 [적용 조건](docs/usage.md#rule-selection)을 충족할 때만 함께 읽습니다.
- **[개선 목표와 대안 검토](docs/usage.md#improvement-alternatives)** — 목표가 불분명하면 프로젝트 기준과 사용 목적을 우선합니다. 요청하지 않은 대안은 추가 부담을 감수할 가치가 있다는 구체적인 근거가 있을 때만 제시합니다.
- **사용자 지침 보존** — 공통 관리 영역과 프로젝트 고유 지침을 구분합니다. 기본 업데이트에서는 `Project Rules`를 유지합니다.

<a id="quick-start"></a>

## 빠른 시작

아래 명령에는 **Python 3.10 이상, `uv`, Git**이 필요합니다. 템플릿 저장소를 따로 복제하거나 빌드할 필요가 없습니다.

| 사용 목적 | 설치 방식 | 파일 위치 |
| --- | --- | --- |
| 팀이 같은 규칙을 공유 | [프로젝트 설치](#project-install) | 대상 프로젝트 루트 |
| 저장소에 파일을 추가하지 않고 개인 기본값 사용 | [전역 설치](#global-install) | 사용자 홈과 선택한 프로그램의 지침 파일 |

프로젝트에 설치 기록(`.agent-rules-template.json`)과 템플릿이 관리하는 `AGENTS.md`가 함께 있으면 프로젝트 설치본을 우선하고 전역 규칙을 중복 적용하지 않습니다.

<a id="project-install"></a>

### 프로젝트 설치

처음 설치할 때 기존 `AGENTS.md`에 템플릿 관리 표시가 없으면 아래 명령은 기존 내용을 `# Project Rules` 아래에 보존합니다.
`rules/` 등 새 관리 경로에 이미 있는 파일은 형식과 해시가 배포본과 같으면 관리 대상에 편입되어 이후 제거 시 삭제될 수 있습니다. 다르면 설치를 중단합니다.

**규칙을 적용할 프로젝트 루트**에서 실행하세요.

```bash
uvx --from git+https://github.com/callorange/agent-rules-template.git agent-rules
```

다른 위치에서 실행하려면 명령 끝에 `--project ./my-project`처럼 대상 경로를 지정하세요.
설치 후 [생성·갱신된 파일](docs/installation.md#installed-files)을 확인하고 기존 지침과 충돌하는 부분을 정리하세요.

<a id="global-install"></a>

### 개인 전역 설치

**`--agent`를 생략하면 설치 여부와 관계없이 Codex, Claude Code, Antigravity 세 프로그램의 지침 파일을 모두 구성합니다.**
[프로그램별 경로와 연결 조건](docs/installation.md#global-install)을 확인하세요. Codex만 연결하려면 다음 명령을 실행하세요.

```bash
uvx --from git+https://github.com/callorange/agent-rules-template.git agent-rules --global --agent codex
```

개인 지침은 보존됩니다. 이미 연결된 프로그램은 `~/.agent-rules-template/`의 공용 규칙을 함께 사용하므로 한 프로그램만 갱신해도 모두 영향을 받습니다. 새 세션에서 공용 지침을 읽는지 확인하세요.

<a id="activation-template"></a>

## 프로젝트에 적용하기

프로젝트에 설치한 `AGENTS.md`에서는 **`# Project Rules` 아래에만** 고유 지침을 작성하세요. 공통 관리 블록과 관리 파일, 설치 기록은 직접 편집하거나 자동 포맷하지 마세요.

새 프로젝트라면 목적과 확인된 실행·검증 방법부터 적으세요. 기존 규약이 있다면 원본 위치와 적용 조건을 연결하세요.
아래 예시의 경로와 명령은 실제 프로젝트에 맞게 바꾸세요.

```markdown
- 주문 접수와 재고 관리를 담당하는 Python·Django 서비스입니다.
- 주문 테스트는 프로젝트 루트에서 `uv run pytest tests/orders`로 실행합니다.
- 배포 설정을 변경할 때는 `docs/governance/deployment.md`를 확인합니다.
```

[초기 설정과 작성 예시](docs/usage.md#activation-template) · [설정 체크리스트](docs/usage.md#setup-checklist)

<a id="module-usage"></a>

### 적용 확인

새 세션에서 에이전트에게 실제 작업을 예로 들어 요청해 보세요. 설치 명령 자체가 브랜치를 만들거나 테스트를 실행하지는 않습니다.

> 주문 API를 수정하기 전에 적용할 규칙 파일과 실행할 검증 명령을 알려줘. 파일은 아직 수정하지 마.

[위 요청에서 확인할 규칙](docs/usage.md#module-usage)을 참고하세요.

<a id="workflows"></a>

[작업별 절차](docs/usage.md#workflows) · [브랜치 관리](docs/usage.md#branches) · [스테이징과 커밋](docs/usage.md#commits) · [의존성 관리와 보안 점검](docs/usage.md#dependencies) · [검증 범위 조정](docs/usage.md#verification)

<a id="shared-skills"></a>

## 공용 스킬

설치본의 `.agents/skills/`에 있는 스킬을 작업 목적에 맞게 요청하세요. 아래 링크는 이 저장소의 스킬 원본입니다.

| 스킬 | 요청 예시 |
| --- | --- |
| [project-governance](skills/project-governance/SKILL.md) | “프로젝트 지침과 CI의 검증 명령이 다른 곳을 찾아서 알려 줘.” |
| [plan-refiner](skills/plan-refiner/SKILL.md) | “지금 세운 마이그레이션 계획의 근거와 검증 방법을 보완해 줘.” |
| [dependency-update-advisor](skills/dependency-update-advisor/SKILL.md) | “이번 보안 공지가 우리 배포 버전에 영향을 주는지 읽기 전용으로 점검해 줘.” |
| [agent-rules-feedback](skills/agent-rules-feedback/SKILL.md) | “방금 겪은 템플릿 설치 오류를 원본 저장소의 버그 보고 양식에 맞춰 초안만 작성해 줘.” |
| [gitignore-generator](skills/gitignore-generator/SKILL.md) | “gitignore.io에서 Python과 Django용 .gitignore 내용만 보여 줘.” |

[스킬 활용 안내](docs/usage.md#shared-skills)에서 점검과 실제 변경, 외부 전송의 승인 범위를 확인하세요.

<a id="synchronization"></a>

## 업데이트와 제거

<a id="installed-version"></a>

업데이트 전 [실제 설치 버전](docs/installation.md#installed-version)과 [변경 이력](CHANGELOG.md)을 확인하세요.
적용할 버전의 패키지로 [기본 설치 명령](docs/installation.md#synchronization)을 다시 실행하세요. 기존 설치 대상을 유지하되 이전의 덮어쓰기·삭제 옵션은 그대로 반복하지 마세요.
기본 업데이트는 배포에서 빠진 파일 중 **이전 설치 기록과 일치하는 파일만 자동 삭제**합니다.

<a id="sync-options"></a>

**프로젝트에서 `--replace`는 기존 `Project Rules`도 삭제합니다.** `--clean-orphans`는 정리 대상 폴더의 사용자 추가·수정 파일까지 삭제합니다.
별도 정리 옵션 없이 `-y` 또는 `--yes`를 지정해도 같은 삭제를 승인합니다. [옵션별 삭제 범위](docs/installation.md#sync-options)를 먼저 확인하세요.

<a id="cli-reference"></a>

[CLI 명령 빠른 참조](docs/installation.md#cli-reference) · [업데이트 절차](docs/installation.md#synchronization) · [충돌 해결](docs/installation.md#troubleshooting) · [제거와 재설치](docs/installation.md#uninstall)

<a id="feedback"></a>

## 개선 제안과 보안 신고

**취약점이 의심되면** [보안 정책](SECURITY.md)을 확인하고 [GitHub 비공개 신고](https://github.com/callorange/agent-rules-template/security/advisories/new)를 이용하세요. 공개 이슈나 PR에 취약점 내용을 올리지 마세요.

일반적인 문제는 [GitHub Issues](https://github.com/callorange/agent-rules-template/issues/new/choose)에서 버그 보고 또는 개선 제안을 선택하세요. 실제 프로젝트명이나 비공개 코드, 로그, 개인정보와 인증정보는 제외하세요.

[agent-rules-feedback으로 초안 작성이나 등록 요청하기](docs/usage.md#feedback)

<a id="maintenance"></a>

## 템플릿 유지보수

<a id="project-layout"></a>

[공통 지침](rules/core/)은 하나의 `AGENTS.md`로 조립합니다. [작업별 절차](rules/workflows/)와 [기술별 규칙](rules/), [선택형 가이드](rules/guides/)는 원본 경로를 유지하고, [공용 스킬](skills/)은 `.agents/skills/`에 설치합니다.
루트 `.agents/`와 `docs/`는 소비 프로젝트에 설치되지 않습니다. [문서 목차](docs/README.md)에서 설계 배경을 살펴보고 [구성 요소](docs/components.md)에서 규칙과 스킬별 도입 이유와 검증 근거를 찾을 수 있습니다.

- [브랜치와 통합 정책](AGENTS.md#브랜치와-통합)은 이 저장소에만 적용합니다. [버전 정책](AGENTS.md#5-배포-버전-정책)에 따라 같은 릴리스의 변경을 한 버전에 모읍니다. 업데이트할 때는 [변경 이력](CHANGELOG.md)에서 호환성 영향과 이전 방법을 확인하세요.
- 규칙을 제안할 때는 반복된 사용자 개입이나 실제 누락 사례를 기존 규칙과 도구로 해결할 수 있는지 먼저 확인하세요. [규칙 설계 원칙](AGENTS.md#규칙-설계)에 따라 상시 원칙과 조건부 지침을 구분하고, 적용 사례와 예외에서 사용자 판단이 필요한 지점을 명시하세요.
- 개발·빌드는 UTF-8을 기본으로 하며 Python에서 텍스트 파일을 읽고 쓸 때는 인코딩을 명시합니다.
- 배포 원본을 수정했다면 [rule-validator 실행 흐름](.agents/skills/rule-validator/SKILL.md#실행-흐름)에 따라 [빌드 스크립트](scripts/build_dist.py)로 [설치용 배포본](agent_rules_template/bundle/)을 생성하고 검증하세요. 전체 테스트 명령은 [검증 지침](AGENTS.md#배포-원본과-생성-결과-검증)에 있습니다.
- Python 패키지가 필요하면 저장소 루트에서 `uv build --wheel`을 실행하세요. CLI와 현재 배포본을 묶은 `.whl` 파일이 `dist/`에 생성됩니다. [로컬 wheel 사용법](docs/installation.md#local-wheel)을 참고하세요.

<a id="license"></a>

## 라이선스

[MIT License](LICENSE.md)

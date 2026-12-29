# CHANGELOG

이 문서는 `agent-rules-template`의 규칙, 스킬, 서브에이전트, 설치 도구와 배포본의 주요 변경 사항을 기록합니다.
본 프로젝트는 [Keep a Changelog](https://keepachangelog.com/ko/1.1.0/) 및 [Semantic Versioning](https://semver.org/lang/ko/) 표준 규격을 준수합니다.

## [Unreleased]

## [6.3.0] - 2026-12-29

### Changed
- [project-governance](docs/usage.md#activation-template)로 문서 체계를 정비할 때 후속 변경에서 갱신할 원본과 결정 근거·검증 결과를 남길 위치까지 점검합니다. 기존 관리 방식으로 충분하면 추가 절차를 만들지 않습니다.

## [6.2.0] - 2026-12-29

### Added
- [개선 목표와 대안 검토](docs/usage.md#improvement-alternatives) 기준을 추가했습니다. 목표가 불분명하면 프로젝트 기준과 사용 목적을 우선하고, 예상 효과와 비용에 맞춰 대안을 조사합니다. 요청받지 않은 대안은 사용자가 검토할 가치가 있다는 구체적인 근거가 있을 때만 기대 효과와 주요 부담을 함께 설명합니다.

## [6.1.0] - 2026-12-27

### Changed
- 대화 문맥에서 사용자 요청의 범위와 실행 조건을 판단합니다. 조사나 답변으로 요청을 충족하면 후속 작업의 승인을 미리 묻지 않고, 사용자 판단이 필요한 결정만 질문합니다.
- 작업을 위임할 때 사용자 의도와 승인 범위, 전제 조건, 후속 지시를 전달합니다. 여러 작업의 결과에 달린 결정은 근거를 모은 뒤 내리고 중복 질문을 줄입니다.

## [6.0.0] - 2026-12-27

### Fixed
- 이전 빌드에서 남은 파일이 새 wheel에 포함되어 설치가 실패하는 문제를 해결하기 위해 빌드 백엔드를 `uv_build`로 전환했습니다.

### Changed
- **호환성 변경** — 선택형 가이드를 `guides/`에서 `rules/guides/`로 옮겼습니다. 프로젝트 문서와 `Project Rules`에서 직접 연결한 경로를 갱신하세요. `AGENTS.md`에서 프롬프트 설계 가이드를 바로 열 수 있으며, 브랜치 전략 추천 조건은 계속 Git 작업 절차에서 확인합니다.
- 기본 업데이트는 기존 `guides/`와 `.agents/skills/gitignore-generator/scripts/`의 사용자 추가·수정 파일을 보존합니다. `--clean-orphans`를 사용하거나 별도 정리 옵션 없이 `-y`(`--yes`)를 지정하면 두 폴더의 사용자 파일도 삭제됩니다.
- `gitignore-generator`는 필요한 공식 템플릿을 한 번에 요청합니다. 내용만 요청하면 본문만 제공하고, 파일 갱신 시 기존 마커 사이만 교체합니다. 마커가 없으면 사용자 규칙 앞에 관리 구역을 추가합니다. 별칭 변환과 자동 백업은 하지 않습니다.
- 전체 검증을 실행하는 네 가지 조건을 구분했습니다. 관련 검사 후 남은 위험을 근거로 전체 검증을 실행할 때는 그 위험을 추가로 확인할 수 있어야 합니다.
- 변경 범위에 관한 중복 표현을 정리하고 `project-governance`와 `plan-refiner`의 설명에 사용 조건과 제외 조건을 명확히 했습니다.
- 프롬프트·컨텍스트 설계 가이드에서 중복 예시를 해당 원칙과 함께 정리하고, 작업 범위와 결정 권한, 종료 상태별 보고 기준을 구분했습니다.
- README에 빠른 시작을 남기고 상세 안내를 [설치 및 관리](docs/installation.md)와 [규칙과 스킬 사용](docs/usage.md)으로 분리했습니다.

### Removed
- **호환성 변경** — `gitignore.sh`와 `gitignore.ps1` 배포를 중단했습니다. 두 스크립트를 직접 호출하던 자동화는 [gitignore.io 공식 CLI 방식](https://docs.gitignore.io/install/command-line)으로 전환하세요.

## [5.11.0] - 2026-12-27

### Added
- 공용 규칙·가이드·스킬·설치 도구에 관한 피드백을 원본 저장소 양식에 맞춰 작성하고 요청한 범위에서 등록하는 `agent-rules-feedback` 스킬을 추가했습니다. 일반 이슈와 비공개 취약점 신고 경로를 구분합니다.
- 원본 저장소에 버그 보고·개선 제안 양식, PR 양식과 보안 신고 안내를 추가했습니다.

## [5.10.0] - 2026-12-26

### Changed
- 스테이징만 요청한 경우에도 기존 변경을 보호하고, 사용자 변경의 포함 여부가 불분명하면 먼저 확인합니다. 커밋은 사용자 지시와 프로젝트 기준을 우선하고 변경 목적에 따라 구성합니다.
- 브랜치 정책의 확정과 기록 승인을 구분하고 프로젝트 버전 전략 비교·추천·재검토에도 릴리스 규칙을 적용합니다.
- 의존성 업데이트로 달라지는 적합성 조건을 검토하고, 지속적으로 재생성하는 영역과 처음에만 생성하는 소스의 편집 기준을 구분합니다.

## [5.9.0] - 2026-12-26

### Changed
- [project-governance](skills/project-governance/SKILL.md)가 초기 설정이나 거버넌스 점검 시 실제 작업에 필요한 기준의 누락과 불일치를 확인합니다. 분석·정비 시 반복 교정의 원인과 개선안을 검토하며, 작업별 승인을 상시 권한으로 확대하지 않습니다.
- [버전과 변경 이력 관리](rules/workflows/release.md)에 릴리스 단위별 버전 관리 범위와 프로젝트에 맞는 버전 전략을 제안할 조건을 명시했습니다.

## [5.8.0] - 2026-12-26

### Added
- [dependency-update-advisor](skills/dependency-update-advisor/SKILL.md)가 의존성 보안 점검이나 업데이트 검토 요청에 대해 실제 영향과 대응 시점, 권장 버전과 필요한 코드 변경을 읽기 전용으로 분석합니다.
- [로컬 개발 환경과 프로세스 관리](rules/workflows/local-development.md)에 환경 초기화·동기화의 영향, 기존 프로세스 보호, 검증 대상 식별과 임시 프로세스 종료 기준을 추가했습니다.

### Changed
- 앱·서비스의 직접 의존성은 별도 정책이 없으면 검증한 정확한 버전 지정을 기본으로 합니다. 버전 범위의 예외와 배포 라이브러리의 지원 범위를 구분하고 변경·제거 시 전이 의존성, 잠금 파일과 실제 호환성을 확인하도록 했습니다.
- 기존 구현의 재사용과 API 요청·응답 호환성 판단을 보완하고, 테스트 수집·실행·생략 결과와 릴리스 대상·검증된 산출물의 일치 여부를 확인하도록 했습니다.

## [5.7.0] - 2026-12-26

### Added
- 공개 CLI를 설계하거나 외부 동작을 변경할 때 기존 호출 방식, 승인 범위, 종료 코드와 자동화용 출력을 보호하는 [CLI 계약 규칙](rules/architecture/cli.md)을 추가했습니다.
- 파일·모듈의 이름이나 경로를 바꾸거나 기능을 제거할 때 설정과 자동화에 남은 참조를 확인하고 공유 자산과 기존 검증 범위를 보호하도록 했습니다.
- 실행 위치나 도구에 따라 검증 결과가 달라질 수 있을 때 실행 환경과 작업 디렉터리를 확인하고, 실행 설정을 변경할 때는 값을 생략한 경우와 지정한 경우를 구분해 검증하도록 했습니다.

## [5.6.0] - 2026-12-26

### Added
- 승인된 커밋의 대상을 변경 내용별로 확인하고, 요청 범위 밖의 변경과 기존 스테이징 상태를 보존하는 기준을 추가했습니다.
- 자동 생성 파일의 원본과 생성 절차를 확인하고, 입력 변경에 영향을 받는 생성물을 프로젝트 기준에 따라 갱신·검증하도록 했습니다.
- 런타임 버전이나 플랫폼에 따라 동작이 달라질 수 있는 변경은 구현 전에 지원 범위를 확인하고, 검증한 환경과 확인하지 못한 환경을 구분해 보고하도록 했습니다.

## [5.5.0] - 2026-12-26

### Changed
- Git·릴리스·독립 검토·거버넌스 문서 관리의 세부 절차를 [작업별 규칙](rules/workflows/)으로 분리했습니다. 공통 지침에는 적용 조건과 승인 경계를 유지하고, 작업 중 새 조건이 생기면 결정이나 실행 전에 해당 절차를 확인하도록 했습니다.
- `rules/workflows/`를 배포 및 업데이트 시 기존 규칙 디렉터리와 같은 기준으로 관리합니다.

## [5.4.0] - 2026-12-26

### Added
- 작업 브랜치와 병합 대상을 정할 때 기존 정책을 따르고, 불명확한 운영 관례는 사용자에게 확인한 뒤 프로젝트 정책으로 확정한 내용만 기록하도록 공통 규칙을 추가했습니다.
- 브랜치 전략 추천이 필요할 때 GitHub Flow, Git Flow, GitLab Flow, Trunk-Based Development와 그 변형을 비교할 수 있는 [선택 가이드](rules/guides/branching-strategies.md)를 추가했습니다.

## [5.3.0] - 2026-12-25

### Changed
- `project-governance`에서 대표 작업별로 확인할 자료, 수정할 원본과 검증 방법을 찾고, 요구사항과 현재 동작, 검증 결과와 미확정 제안을 구분하도록 했습니다.
- 공통 규약과 개별 예외의 관리 위치를 구분하고 문서 이관 시 현행 기준, 검증 조건과 결정 근거를 보존하도록 했습니다.
- 검사가 핵심 동작의 오류나 누락을 탐지할 수 있는지 확인하도록 했습니다. 검증 생략은 사용자가 명시한 범위로 한정합니다. 기존 문제를 그대로 두라는 지시가 있어도 다른 변경에 필요한 검사는 실행하고 기존 실패를 구분해 보고합니다.

## [5.2.0] - 2026-12-21

### Added
- 에이전트가 보고할 때 프로젝트 고유 용어와 일반적인 의미를 구분하고 변경 대상과 실제 영향을 명확히 설명하도록 소통과 보고 규칙을 추가했습니다.

### Changed
- 공통 지침과 프로젝트별 지침의 관리 주체를 구분하고, 작업별 규칙 선택과 계획 수립 기준 및 여러 산출물의 완료 여부를 확인하는 방법을 명확히 설명했습니다.

## [5.1.0] - 2026-12-21

### Added
- 기존 문서 구조를 존중하면서 프로젝트 지침과 참조 관계를 구축·검토하는 선택형 `project-governance` 스킬을 추가했습니다.
- 외부 연동·비동기 작업과 CI/CD 파이프라인에 적용하는 규칙과 참조 조건을 추가했습니다.

### Changed
- 검사 우회 방지와 버그 재현·회귀 검증 기준을 보완하고 API와 DB 작업의 접근 범위 및 개인정보 보호 기준을 명확히 했습니다.

## [5.0.0] - 2026-12-21

### Breaking Changes
- 프로젝트·전역 업데이트 시 배포에서 빠진 폴더도 이전 설치 기록과 일치하는 파일만 자동 정리합니다. 기존처럼 폴더 전체를 보존하려면 해당 업데이트에 `--keep-orphans`를 지정하세요. `--clean-orphans`와 호환 옵션 `--yes`는 사용자 파일까지 삭제할 수 있습니다.

### Changed
- 배포에서 빠진 개별 파일의 로컬 수정도 보존하고 경로를 알립니다. 기존에 사용자 소유로 전환된 파일은 재수집하지 않습니다.
- 소비 프로젝트에서 거버넌스 문서를 찾는 기준, 독립 검토 관점과 근거 없는 반복 수정의 중단 조건을 명시했습니다.

## [4.5.0] - 2026-12-21

### Changed
- 작업별 규칙 선택 예시와 표준 도구가 없는 신규 프로젝트의 서식 기본값을 추가했습니다.
- gitignore-generator의 외부 API 전송 정보와 파일 수정 승인 범위를 구분했습니다.

## [4.4.0] - 2026-12-21

### Changed
- 패키징·배포 규칙 5종을 간소화했습니다. 프록시 헤더, 캐시, 워커 설정과 npm 모듈 형식은 배포 환경과 기존 소비자 계약에 맞춰 선택하도록 했습니다.

### Fixed
- Python 런타임 의존성 선언 위치를 바로잡고 Gunicorn 워커 감시와 요청 제한 시간, Docker 상태 검사와 트래픽 수용 준비 여부를 각각 구분했습니다.

## [4.3.0] - 2026-12-21

### Changed
- 아키텍처 규칙 6종을 간소화하고 트랜잭션·마이그레이션·N+1 대응을 DB 규칙에 통합했습니다. 외부 패키지 선정과 승인 조건을 정리하고 모델 출력 검증, 화면 구성과 워크스페이스 관리는 실제 계약과 위험에 맞춰 적용하도록 했습니다.

## [4.2.0] - 2026-12-21

### Changed
- 프레임워크 규칙 7종을 고유 동작과 실수 방지 기준 중심으로 정리했습니다. FastAPI의 동기 I/O 처리, Next.js 캐시 갱신, React 컴포넌트 분리와 Vue 상태 관리 방식은 실제 사용 조건에 맞춰 선택하도록 했습니다.

### Fixed
- Litestar DTO의 필드 제외와 값 마스킹을 구분하고 Nuxt 서버 미들웨어 경로와 비밀 설정 범위를 바로잡았습니다.

## [4.1.0] - 2026-12-21

### Changed
- 언어별 스타일 규칙 8종을 기본 명명법과 실수 방지 기준 중심으로 줄였습니다. C++ 복사·이동, Go 동기화, JavaScript·TypeScript 모듈 내보내기와 TypeScript 접근 제한은 실제 사용 조건에 맞춰 선택하도록 변경했습니다.

## [4.0.1] - 2026-12-21

### Changed
- 설치되는 `AGENTS.md`의 관리 영역 안내를 상단으로 옮기고, 기술별 규칙 링크를 적용 조건과 함께 배치했습니다. 기존 권한·안전·검증 기준을 유지하면서 중복된 작업 절차와 문서화 설명을 줄였습니다.

## [4.0.0] - 2026-12-21

### Removed
- 내부용·배포용 Auditor를 제거했습니다. `.agents/agents/auditor.md`를 직접 참조하는 프로젝트는 설치된 `AGENTS.md`의 「위험 기반 독립 검토」 절을 사용하세요. 업데이트 시 수정되지 않은 기존 관리 파일은 제거되며 로컬 수정이 있으면 일반 업데이트가 중단됩니다.

### Changed
- 독립 검토에서 각 지적의 영향과 근거를 제시하고 확인되지 않은 우려를 구분하도록 명시했습니다.
- 배포용 `AGENTS.md`에 에이전트 규칙·프롬프트·작업 계약·실행 하네스를 설계하거나 검토할 때 선택적으로 참고할 가이드의 경로와 적용 조건을 명시했습니다.

## [3.0.3] - 2026-12-21

### Changed
- Python에서 동기화 함수를 직접 호출해도 CLI와 동일하게 삭제 승인이 없으면 배포에서 제외된 디렉터리를 묻지 않고 보존합니다. 기존 CLI 옵션과 기본 동작은 유지합니다.

## [3.0.2] - 2026-12-21

### Fixed
- CLI 출력 인코딩이 한글 경로나 안내 문구를 표현할 수 없을 때 해당 문자를 이스케이프해 설치 후 출력 오류로 실패하는 문제를 해결했습니다.

## [3.0.1] - 2026-12-21

### Changed
- 설치된 `AGENTS.md`와 기술별 규칙에서 공통 지침의 위치와 참조할 절을 명시하고, 전역 설치 시 스킬 경로와 작업 경로를 구분했습니다.

## [3.0.0] - 2026-12-20

### Removed
- 공개 스킬 `python-ecosystem-kb`와 외부 스킬 추천 카탈로그를 배포에서 제외했습니다. 해당 스킬을 호출하거나 카탈로그를 참조하는 프로젝트 지침은 공식 패키지 정보 및 자체 선정 기준을 사용하도록 변경하십시오. 기본 프로젝트 업데이트는 제외된 스킬 디렉터리를 프로젝트 소유로 보존합니다.

### Changed
- 공용 규칙과 프로젝트 규약의 우선순위, 신뢰할 수 있는 지침, Git 작업 승인 범위와 검토 의견 반영 기준을 명확히 했습니다.
- 언어별 서식은 프로젝트 도구에 맡기고 입력 검증, API 응답 및 패키지 검증에 필요한 결과와 호환성 기준을 정리했습니다. README에 초기 설정 예시를 추가했습니다.
- Django Ninja의 타입 기반 입력 검증과 Go 에러 전파를 허용하고, Go 포맷팅 범위와 Flutter 위젯의 상수 생성 조건을 구체화했습니다.
- Nginx 버전 숨김 설정의 상속, C++ 널 포인터 표기, HTML 외부 리소스의 HTTPS 적용 범위를 명확히 했습니다.

## [2.19.0] - 2026-11-14

### Added
- **CLI 정리 및 설치 제거**: `-g`, `-p`, `-a`, `-f` 단축 옵션과 프로젝트·전역 제거를 지원합니다. 전역에서 `--agent`를 지정한 제거는 해당 연결만 해제합니다. orphan 기본값은 항상 보존하며 기존 `--yes`, `--keep-orphans`는 호환 옵션으로 유지합니다.
- **개인 전역 설치**: `--global`로 사용자 홈의 전용 폴더에 동일 bundle을 설치하고 Codex, Claude Code, Antigravity의 전역 지침을 연결합니다. `--agent`로 대상을 선택하고 `--uninstall`로 개인 내용을 보존하며 선택 범위의 설치를 제거합니다.
- **전역 연결 보호**: 로컬·전역 공통 managed marker, 연결 baseline, marker 검사, Codex override 감지, UTF-8 BOM·줄바꿈 보존과 연결 단계 실패 복구를 추가했습니다.
- **공용 스킬 카탈로그**: 배포 스킬의 이름·사용 조건·경로를 AGENTS.md에 생성하여 관련 스킬만 읽도록 연결합니다. 네이티브 등록은 수행하지 않습니다.

### Changed
- 공용 자산과 작업 프로젝트의 경로 기준을 구분하고 전역·로컬 설치의 중복 적용 방지 및 프로젝트 지침 우선을 명시했습니다.

## [2.18.0] - 2026-10-27

### Added
- **계획 심화 스킬 (`skills/plan-refiner/SKILL.md`)**: 전문가의 접근, 원자료, 구체적인 방법·도구와 외부 검증의 네 질문으로 기존 계획을 보완합니다. 최종 목표에서 선행 조건을 역으로 확인하고, 근거·비용·범위에 따라 보완점을 선별하여 검증과 종료 조건을 포함한 계획을 반환합니다.
- **저장소 자체 사용 안내 (`AGENTS.md`, `README.md`)**: 내부 사본 없이 배포 원본을 직접 참조하도록 연결했습니다. 일반 작업의 필수 검토 단계나 자동 구현 절차로 추가하지 않습니다.

## [2.17.0] - 2026-10-27

### Changed
- **문서 역할·공유 원본과 정보 보존 (`rules/core/05-docs-maintenance.md`, `README.md`)**: 기존 구조를 우선하면서 문서 역할과 적용 범위, 주제별 단일 원본·참조, 현재 명세와 과거 기록의 구분을 명확히 했습니다. 요약·분리·이동 시 요청 정보·출처·고지·제약과 링크·도구 설정을 보존하도록 하고, Project Rules에서 공유 문서를 연결하는 방법을 안내했습니다.
- **책임 중심 분리 (`rules/core/04-standards.md`)**: 함수·모듈 분리를 책임·업무 규칙·transaction·재사용 필요성으로 판단하고, 주요 흐름의 가독성과 기존 검증·권한·오류·상태 전이·side effect를 보존하도록 했습니다.
- **Python 비패키지 애플리케이션 (`rules/packaging/package-python.md`)**: 환경 관리와 패키지 배포의 적용 범위를 구분하고, 프로젝트 자체를 패키지로 빌드·설치할 때만 build backend를 요구하도록 조정했습니다.
- **task 경로 호환성 (`rules/frameworks/django.md`)**: 경로 변경 시 저장된 스케줄·대기·실패 작업 참조와 큐 시스템에 맞는 전환·실행 검증을 포함하도록 했습니다.
- **버전 관리하는 빌드 생성물 (`rules/architecture/web-frontend.md`)**: 입력 변경과 대응 생성물을 함께 갱신하고, 줄바꿈 등 입력 조건을 확인하며 프로젝트 빌드 계약에 따라 검증하도록 했습니다.

## [2.16.3] - 2026-09-21

### Changed
- **배포 Core 컨텍스트 압축 (`rules/core/`, `scripts/build_dist.py`)**:
  - 검증·문제 해결과 최소 semantic scope 계약을 각각 한 곳으로 통합하고 나머지 Core 문서는 참조하도록 축약했습니다.
  - Read-on-Demand 안내를 개별 파일 목록에서 카테고리별 탐색 링크로 줄여 관련 모듈 선택 계약은 유지하면서 항상 로드되는 배포 `AGENTS.md`를 축소했습니다.

## [2.16.2] - 2026-09-20

### Fixed
- **Auditor 재검토 범위와 Core Review Closure 정합화 (`subagents/auditor.md`, `.agents/agents/auditor.md`)**:
  - 재검토에서 수정으로 인한 회귀만이 아니라 현재 범위에서 새로 확인된 차단 문제도 다루도록 Core 계약과 일치시키고, 선택적 개선·미래 hardening을 추가하지 않는 종료 경계는 유지했습니다.

## [2.16.1] - 2026-09-20

### Fixed
- **Django View/API 서비스 위임 조건 정합화 (`rules/frameworks/django.md`)**:
  - `View / API` 설명에서 서비스 위임 조건을 복잡성/트랜잭션으로 한정하여 상위 Service/Selector 도입 조건(재사용 도메인 연산, 프로젝트 아키텍처 관례 등)과 충돌하던 문구를 바로잡고, 상위에서 정의한 조건에 따라 별도 계층이 필요한 경우 Service/Selector로 위임하도록 일치시켰습니다.

## [2.16.0] - 2026-09-20

### Changed
- **Django Service/Selector 계층 강제성 제거 및 조건부 분리 정합화 (`rules/frameworks/django.md`)**:
  - Service/Selector 계층을 무조건 강제하지 않고 재사용되는 도메인 연산, 명확한 트랜잭션 경계, 복잡한 CUD 오케스트레이션, 다수 모델/외부 시스템 조합 등 실제 필요성이 있거나 기존 프로젝트가 사용하는 경우에만 조건부로 도입하도록 정합화했습니다. 단순 CRUD는 프레임워크 네이티브 구조(ORM, QuerySet, View/Serializer)와 기존 프로젝트 관례 활용을 허용하고, 모델 자체에 자연스럽게 속하는 도메인 동작(Domain Behavior) 캡슐화를 허용했습니다.
- **백엔드 인증 규칙의 구현 방식 종속 제거 (`rules/architecture/backend-api.md`)**:
  - Protected 엔드포인트의 인증·인가·소유권 보호 계약은 엄격히 유지하되, JWT/Session 미들웨어 단일 구현 종속을 해소하고 OAuth/OIDC, API Key, mTLS, 프레임워크 의존성/권한 클래스, 게이트웨이 인증 등 신뢰 가능한 인증 메커니즘을 프레임워크와 프로젝트 관례에 따라 수용하도록 일반화했습니다.
- **FastAPI Request/Response 스키마 무조건 분리 완화 (`rules/frameworks/fastapi.md`)**:
  - Pydantic 스키마 분리를 실제 데이터 계약 및 시맨틱 차이에 연결하여, 입출력 차이·수정 시맨틱·민감 내부 필드 은닉 필요 시 명확히 분리하되 계약이 실질적으로 동일하고 안전한 경우 스키마 재사용을 허용했습니다. 엔드포인트 경계에서의 `response_model` 계약 검증과 입력 유효성 검사는 유지했습니다.
- **웹 프론트엔드 아키텍처의 React 편향 제거 및 로직 분리 기준 정합화 (`rules/architecture/web-frontend.md`)**:
  - React 커스텀 훅 중심의 단일 아키텍처 강제를 해소하고, 복잡성·재사용성·독립 테스트 가치 및 프레임워크 권장 방식에 따라 책임을 분리하도록 일반화했습니다. React(Hook/모듈), Vue(Composable), Svelte(Store/모듈 함수) 등 프레임워크 네이티브 컴포지션 패턴을 수용하고, 단순 컴포넌트 로컬 상태/인터랙션은 불필요한 추상화 없이 컴포넌트 내부에 둘 수 있도록 했습니다.

## [2.15.0] - 2026-09-20

### Changed
- **백엔드 트랜잭션 관리 규칙 정합화 (`rules/architecture/backend-api.md`)**:
  - 단순 복수 CUD 작업 여부가 아닌, 복수의 데이터 변경이 하나의 일관성 경계를 이루어 함께 성공·실패해야 하는 atomic 작업에 트랜잭션과 rollback을 적용하도록 Core의 위험 비례 방어 원칙과 정합화했습니다.
- **Django Pagination 적용 규약 완화 및 프로젝트 관례 존중 (`rules/frameworks/django.md`)**:
  - 목록 조회 API의 무조건적 페이징 강제를 지양하고, 비한정적·대규모 데이터 세트나 기존 계약·관례가 요구할 때 적용하도록 조정했습니다. bounded/소규모 목록은 자동 requirement로 만들지 않으며, 관례로 결정 가능한 방식에 대한 불필요한 질문을 지양하도록 했습니다.
- **Auditor 서브에이전트와 Review Closure 정합화 (`subagents/auditor.md`, `.agents/agents/auditor.md`)**:
  - 최초 검토 시에는 기존 구조로 충분한 문제점을 도출하되, 수정 후 재검토는 검증(verification)으로 수렴하도록 분리했습니다. 재검토 시 기존 지적 해결 여부와 신규 차단 문제만 확인하고, 추가적인 선택적 개선안 발굴을 차단하여 신속히 종료하도록 했습니다.

## [2.14.0] - 2026-09-20

### Changed
- **현재 요구에 비례한 방어 원칙 (`rules/core/01-base.md`, `rules/core/02-workflow.md`)**:
  - 핵심 사용자 동작과 실제 불변조건을 주변 hardening보다 우선하고, 발견한 위험을 현재 요구사항으로 승격하는 조건과 Mechanical Proxy의 적용 경계를 명확히 했습니다.
  - 재검토를 기존 지적 해결과 현재 범위의 차단형 결함 확인으로 수렴시켜 선택적 개선·추측성 방어가 반복적으로 범위를 확장하지 않도록 했습니다.
- **LLM 의미 검증 경계 (`rules/architecture/ai-llm-rag.md`)**:
  - 결정적 형식 계약은 엄격히 검증하되 lexical overlap·문장부호·블랙리스트 같은 취약한 휴리스틱을 의미 품질과 동일시하지 않도록 구분했습니다.

## [2.13.1] - 2026-09-10

### Changed
- **전체 프로젝트 품질 게이트 실행 조건 구체화 (`rules/core/02-workflow.md`)**:
  - 프로젝트 설정·사용자 지시, 공용 계약·공유 기반·여러 컴포넌트에 대한 영향, 관련 범위 검증 후 전체 검사로 확인 가능한 잔여 위험을 조건으로 구분하여 전체 검증의 실행 경계를 명확히 했습니다.

## [2.13.0] - 2026-09-09

### Changed
- **위험 비례 전체 품질 게이트 (`rules/core/02-workflow.md`)**:
  - task 완료 자체를 전체 lint·type check·test의 실행 조건으로 삼지 않고, 프로젝트 설정·사용자 지시·변경 영향 범위 또는 잔여 위험이 요구할 때만 전체 품질 게이트를 수행하도록 범위를 명확히 했습니다.

### Fixed
- **고아 디렉터리 post-commit cleanup의 rollback 예외 범위 분리 (`agent-rules`)**:
  - `shutil.rmtree()`와 cleanup warning 출력을 transactional `try/except BaseException` 밖으로 이동하여, cleanup 중 `KeyboardInterrupt`, `SystemExit` 등 비정상 예외가 발생해도 이미 commit된 baseline과 관리 파일에 orphan 원본 경로를 잘못 복구하지 않도록 수정했습니다.

## [2.12.2] - 2026-09-09

### Fixed
- **고아 디렉터리(Orphan Directory) 논리적 제거와 물리적 정리의 커밋 경계 분리 (`agent-rules`)**:
  - 삭제 승인된 고아 디렉터리를 사전 임시 이동(staging)한 뒤 관리 파일 적용과 baseline 교체까지를 단일 트랜잭션으로 묶어, 커밋 이전 단계 실패 시 100% 무손실 완전 롤백을 보장했습니다.
  - 트랜잭션이 성공적으로 커밋된 이후 `shutil.rmtree()` 물리 정리를 실행하도록 분리하여, 파일시스템 잠금 등으로 cleanup이 실패하더라도 이미 완료된 동기화 트랜잭션을 롤백하지 않고 잔여 임시 디렉터리 경로를 warning으로 명확히 안내하도록 개선했습니다.
  - 부분적 파일 삭제(`partial deletion`)가 발생하더라도 손상된 디렉터리를 원래 위치로 잘못 복원하거나, 복수의 고아 디렉터리 처리 중 부분 적용 상태가 남는 문제를 원천 차단했습니다.

## [2.12.1] - 2026-09-09

### Fixed
- **고아 디렉터리(Orphan Directory) 임시 격리 및 커밋 전 롤백 기반 마련 (`agent-rules`)**:
  - 템플릿 동기화 중 고아 디렉터리를 임시 격리하여 동기화 커밋 전 오류 발생 시 이전 버전 baseline으로 복구할 수 있도록 보완했습니다.
- **고아 디렉터리 삭제 승인 의미 일치 및 로컬 수정 보호 경계 정합화**:
  - 대화형 `y`, `--clean-orphans`, `-y / --yes`가 모두 동일하게 고아 디렉터리 삭제 승인으로 처리되도록 일치시켰습니다.
  - 고아 디렉터리 내부의 이전 관리 파일(former-managed files)에 대한 로컬 수정 보호는 승인된 디렉터리 범위 내에서만 해제되며, 고아 디렉터리 외부의 관리 파일 로컬 수정 및 소유권 충돌은 기존대로 엄격히 보호됩니다.
### Changed
- **최상위 헌법 문서 SSOT 중복 축약 (`AGENTS.md`)**:
  - `AGENTS.md`의 온디맨드 규칙 활성화 계약에서 프론트엔드/CSS/패키지 도입 관련 세부 정책 요약을 축약하고, 각 특화 원본 규칙을 SSOT로 따르도록 위임 구조를 명확화했습니다.

## [2.12.0] - 2026-09-09

### Added
- **고아 디렉터리(Orphan Directory) 대화형 처리 및 안전 보존 (`agent-rules`)**:
  - 템플릿 업데이트 시 배포에서 제외된 스킬/모듈 디렉터리를 감지하여 터미널(TTY) 환경에서 대화형으로 삭제 여부를 확인할 수 있는 프롬프트(`[y/N]`)를 추가했습니다.
  - 사용자가 유지를 선택하거나 비대화형(CI / AI 에이전트) 환경일 경우 데이터를 강제 삭제하지 않고 안전하게 '프로젝트 소유(Project-owned)' 자산으로 보존하도록 계약을 강화했습니다.
  - `--clean-orphans` (또는 `-y`), `--keep-orphans` CLI 플래그를 추가하여 자동화 환경에서 원하는 정리 방식을 지정할 수 있도록 지원했습니다.
### Removed
- **배포 스킬 목록에서 `skills/handoff` 제외**:
  - 장기 작업 세션 인계 스킬을 템플릿 배포 대상에서 제외했습니다. 소비 프로젝트 업데이트 시 고아 디렉터리 대화형 처리를 통해 원하는 경우 프로젝트 소유(Project-owned) 자산으로 안전하게 유지할 수 있습니다.

## [2.11.0] - 2026-09-09

### Changed
- **기계적 검증 및 자가 치유 루프 최적화 (`rules/core/02-workflow.md`, `rules/core/04-standards.md`)**:
  - 매 편집마다 반복되는 Check-First 루프를 지양하고, 논리적 단위 안정화 후 formatter 및 안전한 auto-fix를 통한 기계적 수렴을 우선 적용하도록 개선했습니다.
  - 진단 출력만으로 원인과 수정이 결정적인 기계적 오류는 무거운 Structured Troubleshooting(가설 수립 루프)에서 제외하고 즉시 교정하도록 디버깅 진입 조건을 정합화했습니다.
- **문서-코드 동기화 타이밍 합리화 (`rules/core/05-docs-maintenance.md`)**:
  - 파일 편집마다 문서를 갱신하는 micro-loop를 방지하고, 논리적 변경 단위의 구현이 안정된 시점에 영향받는 문서를 확인하여 동일 작업 단위(완료/커밋 전) 내에서 수술적 편집으로 동기화하도록 시점을 명확화했습니다.
- **웹 프론트엔드 범용 디자인 기본값 정제 (`rules/architecture/web-frontend.md`)**:
  - 특정 미적 취향(Glassmorphism, Google Fonts, 임의의 micro-animation 등)의 무조건적 강제를 제거하고, 사용자 요구 → 프로젝트 디자인 시스템 → 기존 관례 → 프레임워크 지침 → 템플릿 기본값 순의 디자인 우선순위를 확립했습니다.
  - 외부 추천 스킬 카탈로그(`taste-skill` 등)를 규범적 강제가 아닌 선택적 참고 자료로 위상을 명확히 했습니다.
- **HTML/CSS 속성 정렬 및 시맨틱 색상 분리 (`rules/styles/html-css.md`)**:
  - CSS 속성의 무조건적 알파벳순 정렬 강제를 제거하고 프로젝트 formatter/stylelint 설정 및 기존 관례를 우선하도록 교체했습니다.
  - 브랜드 Accent Color와 시맨틱 상태 색상(`success`, `warning`, `error`, `info`, `progress` 등)을 명확히 분리하고 자의적인 채도 수치 제약을 완화했습니다.
- **외부 패키지 건전성 검토 및 승인 경계 분리 (`rules/architecture/library-package.md`)**:
  - 사용자가 직접 지시한 패키지는 Task-level Authorization에 따라 추가 승인 질문 없이 설치하도록 정비했습니다.
  - 에이전트가 선택한 패키지는 위험에 비례해 건전성을 확인하며, 실질적인 미해결 우려(라이선스, 보안, 런타임 호환성, 의존성 부담, 아키텍처 종속 등)가 있을 때만 사용자 승인(Decision Gate)을 요청하도록 기준을 명확화했습니다.
- **핵심 문서 헌법 및 프로젝트 안내 동기화 (`AGENTS.md`, `README.md`)**:
  - 최상위 헌법(`AGENTS.md`)에 작업 단위 승인(Task-level Authorization), 기계적 수렴 우선 및 결정적 오류 즉시 수렴, 문서-코드 동기화 타이밍, 프론트엔드/CSS/패키지 헌법 계약을 온전히 반영했습니다.
  - 프로젝트 안내서(`README.md`)의 핵심 원칙, 모듈 적용 방식(Core, Styles, Frameworks/Architecture), 소비 프로젝트 설정 체크리스트에 기계적 수렴 도구, 시맨틱 상태 색상 체계, 패키지 Decision Gate 기준 및 `taste-skill` 선택형 참고 자료 위상을 동기화했습니다.

## [2.10.0] - 2026-09-09

### Changed
- **검증 실행 시점 및 범위 합리화**: 매 편집 직후 기계적으로 검증을 반복하지 않고 논리적 변경 단위가 안정된 시점에 관련 범위를 우선 검증하며, 전체 프로젝트 품질 게이트는 feature/task 완료 시점에 수행하도록 Core 기계 검증 원칙을 개선했습니다.
- **안전한 자동 교정 우선 및 자가 치유 정렬**: 수작업 분석 전에 formatter와 안전한 lint auto-fix를 우선 적용해 기계적으로 수렴시키고, 미해결 오류만 분석·수정하며 영향받는 검증만 재수행하도록 `02-workflow.md`의 기계적 검증 및 self-healing 루프를 정렬했습니다.
- **Python 스타일 가이드 검증 연결**: `python.md`에서 '조기에 탐지' 표현을 제거하고, linter/formatter의 실행 시점·자동 교정·반복 범위를 Core의 `02-workflow.md` 기계 검증 규칙에 위임하도록 정리했습니다.

## [2.9.0] - 2026-09-06

### Changed
- **pytest 외부 연결 marker 관례 존중**: 기존 프로젝트의 실제 외부 연결 테스트 분류 marker를 우선 사용하고, 없는 경우에만 `live` marker를 등록·사용하도록 조정했습니다.
- **외부 응답 비노출 범위 명확화**: 실제 외부 연결 테스트에서 민감정보가 포함된 원본 응답만 비노출 대상으로 명시했습니다.

## [2.8.1] - 2026-09-06

### Fixed
- **Windows managed 파일 ACL 상속**: `TemporaryDirectory`가 만든 제한 ACL을 staged 파일이 상속하고 `os.replace()` 후에도 유지하던 원인을 수정했습니다. Windows에서는 각 최종 대상의 부모 아래에 일반 staging 디렉터리를 만들어 소비 프로젝트의 부모 ACL 정책을 상속하며, POSIX의 private staging 동작은 유지합니다.

## [2.8.0] - 2026-09-06

### Changed
- **외부 경계 테스트 격리**: 기본 자동 테스트는 통제하지 않는 외부 서비스와 실제 credential에서 격리하고, business logic·상태 전이·권한·영속화·transaction 같은 내부 계약은 실제 결과로 검증하도록 Core 테스트 원칙을 확장했습니다.
- **pytest `live` opt-in 계약**: pytest를 사용하는 프로젝트에서 실제 외부 연결 테스트를 `live` marker로 분류하고 기본 실행에서 제외하며, 명시적 선택 또는 전용 CI에서만 실행하도록 Python 규칙을 추가했습니다.

## [2.7.1] - 2026-09-06

### Fixed
- **플랫폼 간 bundle 재현성**: metadata의 managed file 경로를 OS 경로 비교가 아닌 POSIX 논리 경로 문자열로 정렬하여 Windows와 Linux build가 동일한 byte 순서를 생성하도록 수정했습니다.

## [2.7.0] - 2026-09-06

### Changed
- **독립 검토 책임 분리**: Core는 플랫폼 중립적인 독립 검토 조건과 증거 계약을 정의하고, auditor는 선택된 뒤의 검토 수행에 집중하도록 중복 호출 정책을 제거했습니다.
- **rule-validator 실행 경계 정리**: 기계 검증을 build 전 source preflight와 build 후 artifact verification으로 분리하고, 의미적 정합성 진단은 규범적 의미 변경의 주된 위험을 기계 검증만으로 확인할 수 없을 때 build 전에만 수행하도록 내부 스킬·CI·유지보수 절차를 정리했습니다. 같은 변경에 독립 검토도 필요하면 rubric과 증거를 공유해 중복 진단하지 않습니다.

## [2.6.0] - 2026-09-06

### Changed
- **오버엔지니어링 경계 정밀화**: 현재 요구사항과 제약을 충족하는 단순하고 안전한 해결책을 우선하고, 미래 확장만을 위한 선행 추상화를 피하면서 기존 의존성과 적합한 라이브러리를 활용하도록 정리했습니다.
- **배포 계약 검증 강화**: 필수 Core, rule 카테고리의 build 포함 여부, 버전 원본 간 정합성, committed bundle 최신성을 실패 조건으로 검증하고 CI에서 생성 아티팩트 차이를 차단합니다.
- **하위 규칙·스킬 계약 정합화**: library package의 version 정책을 Core 기준에 맞추고, gitignore-generator는 작업 승인 경계와 기존 인코딩·개행 보존 계약을 따르도록 수정했습니다.

## [2.5.0] - 2026-09-04

### Added
- **표현 형식 선택 가이드**: 비교 기준과 조건·동작·순서의 관계를 전달하도록 표현 형식을 선택하는 원칙을 추가했습니다. 표는 선택 가능한 수단으로 설명하고, 형식 변경 시 조건·예외·우선순위·문장 강도와 항목 간 관계를 보존하도록 안내합니다.

## [2.4.0] - 2026-09-04

### Changed
- **규칙 구조화**: 승인·독립 검토·CHANGELOG·문서 탐색 기준을 소제목과 하위 항목으로 구분하고 Python의 공개 범위 판단을 Docstring 형식과 분리했습니다. 기존 규칙 문장, 조건, 예외, 예시와 순서는 유지했습니다.
- **소비 프로젝트 버전 정책 분리**: CHANGELOG 관리와 버전 변경을 분리하고, SemVer는 채택한 프로젝트에만 적용하도록 명시했습니다. 공개 계약의 호환성으로 변경 단계를 판단하되, 변경 시점·버전 원본·동기화 대상·변경 주체는 프로젝트 정책과 자동화 절차를 따릅니다. README에 소비 프로젝트의 버전 정책 설정 항목을 추가했습니다.
- **CHANGELOG 기록 대상 결정**: 사용자 지시를 우선하고, 별도 지시가 없으면 루트 설정의 프로젝트 자체 버전과 배포 상태에 따라 버전 구획 또는 `[Unreleased]`를 선택하도록 명시했습니다. 하위 패키지 버전 참조는 명시적으로 지정된 범위로 제한하며, 루트 설정의 버전 충돌은 프로젝트가 지정한 원본으로 해결하고 기준이 없으면 확인합니다.

## [2.3.1] - 2026-09-04

### Changed
- **규칙·가이드 가독성 개선**: 긴 줄을 문장·절 경계에서 나누고 가이드의 상태별 반환 설명을 목록으로 정리했습니다. 가이드의 추상적인 표현과 지시 대상을 명확히 하고 핵심 용어에 풀이를 덧붙였습니다. 규칙의 조건·예외·권한·의무 강도는 유지하면서 문맥 주석의 동시 충족 조건과 작업 흐름의 표현을 명확히 했습니다.

## [2.3.0] - 2026-09-04

### Added
- **다중 산출물 completion set 가이드**: Known targets와 bounded search로 발견한 Discovered targets를 하나의 completion set으로 닫고, discovery completeness와 execution completeness를 구분해 검증하는 Task Contract 설계 패턴을 추가했습니다.

## [2.2.0] - 2026-09-04

### Changed
- **Project Rules 우선순위 안내 추가**: 신규 설치와 marker 없는 migration에서 프로젝트별 구체 규칙이 Template 일반 규칙보다 우선함을 안내하며, 해당 문구는 Project-owned로 유지해 이후 `--force`로 복원하지 않습니다.
- **배포 변경 버전 정책 명시**: bundle 내용 또는 sync 동작의 의미적 변경은 SemVer에 따라 버전을 올리고 관련 배포 metadata와 문서를 같은 변경에서 동기화합니다.

## [2.1.0] - 2026-09-04

### Added
- **Distribution Contract 및 안전한 소비 프로젝트 동기화**: `agent_rules_template/bundle/metadata.json`의 파일 단위 ownership·canonical hash를 기반으로 Managed Block, local modification preflight, `--force`, `--replace`, 제거된 managed file 처리를 제공하는 단일 sync CLI와 자동 테스트를 추가했습니다.

### Changed
- **기존 Template copy migration 보완**: Local metadata가 없는 소비 프로젝트의 파일이 bundle과 동일하면 자동 adoption하고, 다른 파일은 모든 옵션에서 Project-owned conflict로 보호합니다.
- **배포 lifecycle 단순화**: CI는 `build_dist.py` → bundle metadata 검증 → rule-validator → sync test를 실행하며, 이전 Release ZIP 생성을 제거했습니다.
- **sync 감사 결함 수정**: Local baseline fail-closed 검증, 전체 쓰기 대상 경계 검사, NFC logical path lookup·충돌 거부, staging 및 예외 복구, 손상 marker의 명시적 교체, Python 3.10+ 호환성과 반복 가능한 wheel 검증을 보완했습니다.
- **온디맨드 규칙 활성화 및 코드 문서화 책임 재구성**: 언어·framework·architecture·packaging 규칙의 누적 적용 계약과 소비 프로젝트용 활성화 매트릭스·설정 체크리스트를 추가하고, 문서화 필요성·Why 주석·처리 문맥 전환 기준은 Core SSOT로, 수명주기는 docs-maintenance로, 표현 형식과 framework 예외는 해당 하위 모듈로 분리했습니다.
- **Keep a Changelog 1.1.0 표준 명시 (`rules/core/04-standards.md`, `CHANGELOG.md`)**: 에이전트의 사전 지식을 효과적으로 활용할 수 있도록 CHANGELOG 관리 시 [Keep a Changelog 1.1.0](https://keepachangelog.com/ko/1.1.0/) 및 SemVer 규격을 준수하고 `[Unreleased]`에 누적하는 표준 앵커를 명시했습니다.
- **위험 비례 하네스 원칙 명시**: 하네스는 목적·제약·안전 경계·검증 가능한 품질을 명확히 하는 데 사용하며, 특정 실행 순서나 반복 검토는 위험 감소 또는 기계적 검증 근거가 있을 때만 적용하도록 정제했습니다.
- **문서화 및 커밋 메시지 언어 정책 추가 (`rules/core/04-standards.md`, `rules/styles/python.md`, `rules/packaging/package-python.md`)**: Conventional Commits의 구조적 키워드는 영어로 유지하되 설명과 본문은 프로젝트 언어 및 사용자 언어 우선순위를 따르도록 했으며, Docstring과 주석은 기존 프로젝트 관례를 불필요하게 변경하지 않도록 명시했습니다.
- **프로젝트별 거버넌스 문서 관리 규칙 추가 (`rules/core/05-docs-maintenance.md`)**: 특정 폴더를 강제하지 않고 루트 `AGENTS.md`, 루트 `README.md`, `docs/` 및 연결된 문서를 우선 탐색하며, 사용자가 지정한 다른 경로를 현재 작업 또는 소비 프로젝트의 공식 규약으로 적용할 수 있도록 문서 추가·수정·폐기와 정보 부족·충돌 처리 절차를 명시했습니다.
- **거버넌스 문서 관리 안전장치 보완 (`rules/core/05-docs-maintenance.md`)**: `docs/` 탐색 범위를 작업 관련 문서로 제한하고, 민감 문서의 격리·보존·삭제 예외와 사용자 명시적 승인 없는 공식 경로 등록 금지를 추가했습니다.

## [2.0.0] - 2026-08-05

### Changed
- **기획 중심 범용 하네스로 간결화**: 최신 LLM의 자율 실행을 중복 통제하던 단계별 승인·실행 절차·상세 운영 규칙을 축소하고, 목적·성공 기준·제약을 정렬하는 기획 계약과 위험 기반 안전 경계 중심으로 재구성했습니다.
- **AI/RAG 의사결정 기준 정제**: 특정 검색 구현을 강제하지 않고, 대표 질의·성공 기준을 먼저 정의한 뒤 평가 결과가 필요성을 보일 때만 검색 구조를 고도화하도록 했습니다.
- **기획 계약·검증 선택 기준 보완**: 복잡한 작업에서 비목표, 미결정 사항, 최소 검증 계획과 조건부 ADR을 정렬하고, 문서·코드·배포 규칙의 변경 유형에 맞는 정량 검증만 선택하도록 했습니다.
- **기술 규칙의 범용성 강화**: Vue 컴포넌트 스타일 격리, PEP 561 타입 마커, DB 인덱싱 판단을 프로젝트 스타일 아키텍처·배포 형태·실제 쿼리 특성에 따라 적용하도록 정제했습니다.
- **원자적 변경 이력 복원**: 단일 이슈의 구현·검증·문서·생성 아티팩트를 함께 기록하고, 독립 변경은 분할 커밋하도록 명시했습니다.

### Security
- **비신뢰 데이터 경계 유지**: 웹·파일·로그·검색 결과·도구 출력을 지시가 아닌 데이터로 처리하도록 공통 코어 원칙을 명시했습니다.

## [1.2.0] - 2026-08-03

### 🚀 Added
- **컨텍스트·신뢰 경계 및 위험도 기반 실행 루프 (`rules/core/01-base.md`, `rules/core/02-workflow.md`)**:
  - 단계적 컨텍스트 수집, 비신뢰 외부 데이터 격리, 가역적 최소 실행, 증거 기반 검증 및 중단 경계 규칙 추가
- **AI/RAG 평가 및 도구 계약 수칙 (`rules/architecture/ai-llm-rag.md`)**:
  - 평가셋 우선 설계, 출처 보존, 도구 권한·부작용·멱등성·실패 정책 명시, 실행 관측성 규칙 추가

### 🧹 Changed & Refactored
- **강제 대기 규칙의 위험도 기반 전환 (`rules/core/`)**: 100% 명확화 및 파일 수 기준을 제거하고, 보안·데이터·비용·호환성 영향에 따라 질문·승인·검증을 결정하도록 정비
- **선택형 전문 모듈의 적용 조건 명확화 (`rules/packaging/`)**: Python 애플리케이션 서버, Nginx, Docker 규칙이 해당 기술을 직접 운영할 때만 적용되고 플랫폼 관리형 환경에서는 공식 가이드를 우선하도록 정비
- **외부 역량·생태계 카탈로그의 최신성 및 선택성 강화 (`rules/architecture/recommended-external-skills.md`, `skills/python-ecosystem-kb/`)**: Django를 포함한 유용한 후보군은 유지하되, 설치 전 최신성·라이선스·권한 검토와 온디맨드 검색 원칙을 명시
- **장기 작업 인계 및 독립 감사 기준 정비 (`skills/handoff/`, `subagents/auditor.md`)**: 상태 문서 생성 조건, 검증 증거·잔여 위험 기록, 감사 호출 트리거와 근거 기준을 명확화
- **신규 프로젝트 스타일 기본값 명시 (`rules/styles/`)**: 기존 프로젝트의 설정을 우선하면서, 신규 프로젝트에서는 언어별 스타일 문서를 기본 프로필로 적용하고 formatter·linter로 확정하도록 정비

## [1.1.0] - 2026-08-01

### 🚀 Added
- **AI / LLM 애플리케이션 & RAG 아키텍처 규칙 모듈 (`rules/architecture/ai-llm-rag.md`)**:
  - 스키마 기반 타입 안전 구조화 출력 (Schema-driven Structured Outputs) 및 자가 치유 재시도 지침 수록
  - RAG 구조 보존 의미적 청킹(Semantic Chunking) 및 하이브리드 검색(BM25 + Dense Vector) 표준 정립
  - Model Context Protocol (MCP) 표준 인터페이스 및 프롬프트 주입(Prompt Injection) 방어 보안 수칙 수록
- **세션 맥락 인계 스킬 (`skills/handoff/`)**: 세션 리셋 및 컨텍스트 압축 시 작업 내역(`HANDOFF.md`)을 자동 정리/복구하는 공용 스킬 추가
- **외부 패키지 도입 vs 자체 구현 의사결정 룰 (`rules/architecture/library-package.md`)**:
  - 소스 복잡도/규모(100줄 이내 유틸 자체 구현) 및 프레임워크 내장 기능 기준의 의사결정 매트릭스(Decision Matrix) 신설
  - 유지보수 활성화, 커뮤니티 평판, 상용 라이선스, 전이적 의존성 4대 패키지 건전성 평가(Package Health Check) 명시
- **추천 외부 에이전트 스킬 가이드 ([README.md](README.md))**: 검증된 3rd-party 외부 스킬(`Leonxlnx/taste-skill` 등) 및 `npx skills add` 온디맨드 원클릭 설치 스크립트 안내 수록

### 🧹 Changed & Refactored
- **글로벌 에이전트 규격 v2.3 이식 및 코어 규칙 강화 (`rules/core/`, `dist/AGENTS.md`)**:
  - `01-base.md`: 지침 우선순위 4단계(상위 플랫폼 > 법적/보안 > 프로젝트 > 사용자 지시) 및 지침 충돌 시 작업 일시 중지(Fail-safe) 수칙 보강
  - `02-workflow.md`: 승인 없이 가능한 작업(Read-only)과 사전 승인 필수 작업(Side-effecting) 권한 분리 명시
  - `03-integrity.md`: 무단 생략 표기 금지 및 Surgical Update 유지하되 Linter/Formatter 등 기계적 변환 도구 사전 알림 후 수행 조항 반영
  - `04-standards.md`: 원인 가설 ➔ 검증 ➔ 해결책 설명의 3단계 디버깅 프로토콜(Structured Troubleshooting) 신설
- **비판적 검수 서브에이전트 명칭 단권화 (`subagents/auditor.md`, `.agents/agents/auditor.md`)**: 구형 `critical-evaluator` 명칭을 직관적이고 표준적인 감사관 서브에이전트(`auditor`)로 전면 개정 및 단권화
- **[AGENTS.md](file:///d:/Projects/Private/agent-rules-template/AGENTS.md) 구조 개정**: 행동 통제 수칙을 상단으로 전진 배치(Action-First Layout)하고 버전 `v1.1.0` 최신화
- **자율 검증 및 OS 호환성 정제 (`rules/core/02-workflow.md`)**: `tmux` 구문을 OS 종속성 없는 비동기 명령어 실행 도구(`manage_task` 등) 활용 규칙으로 정제하고 `git worktree` 격리 지침 추가
- **AI Attribution 제어 지침 범용화 (`rules/core/04-standards.md`)**: 특정 CLI 경로를 삭제하고 개발자 환경 설정 기반 커밋/PR 서명 노이즈 제거 지침으로 범용 추상화
- **웹 프론트엔드 자동화 검증 지침 추가 (`rules/architecture/web-frontend.md`)**: 브라우저 오토메이션 시 시각 좌표 대신 Accessibility Tree (Ref) 구조 타겟팅 지침 반영
- **Anti-Slop 프론트엔드 지침의 관심사 분리 (`rules/architecture/web-frontend.md`, `rules/styles/html-css.md`, `rules/frameworks/react.md`, `rules/frameworks/next.md`)**:
  - 기술 중립적 동적 뷰포트(`100dvh`), CSS Grid, 맥락별 라인길이 예외 지침(백오피스/대시보드 예외) 및 SVG 패스 직접 그리기 금지 반영
  - 단일 Accent Color 및 Color Lock 스타일 규칙 반영
  - 연속 이벤트 `useState` 남용 지양(React) 및 애니메이션 컴포넌트 말단 `'use client'` 격리 지침(Next.js) 반영
- **원자적 커밋 및 논리적 분할 수칙 수립 (`rules/core/04-standards.md`, `AGENTS.md`)**: 단일 트랜잭션(원본 수정, 문서화, `dist/` 빌드)은 정합성을 위해 1개 원자적 커밋으로 묶고, 목적이 무관한 별개 이슈 시에만 논리적으로 커밋을 분할하는 규격 반영
- **Python 코딩 및 패키징 수칙 정밀 강화 (`rules/styles/python.md`, `rules/packaging/package-python.md`)**:
  - McCabe 순환 복잡도 제한 (Ruff `C901`, `max-complexity = 10`) 규범 수술적 수록
  - 의존성 CVE 보안 취약점 감사 (`uv audit` / `pip-audit`) 및 Hypothesis 속성 기반 테스트(Property-based Testing) 수칙 반영
- **통합 파이썬 생태계 지식 베이스 스킬 추가 (`skills/python-ecosystem-kb/`)**: Awesome Python, Awesome Django, WikiDocs 14021 직링크 URL 연계 및 온디맨드 큐레이션 가이드 수록
- **Python & Django 생태계 레퍼런스 통합 (`rules/frameworks/django.md`, `rules/packaging/package-python.md`)**: `vinta/awesome-python`, `wsvincent/awesome-django`, `wikidocs.net/book/14021` 표준 생태계 레퍼런스 연계 및 실무 지침 보강
- **단계적 모호성 완전 해소 루프 수칙 수립 (`rules/core/02-workflow.md`, `AGENTS.md`)**: 요구사항 불명확 시 지레짐작 코딩을 금지하고 100% 명확화 후 구현에 진입하되, 합리적 기본값 제시 및 일괄 질문으로 대화 피로도를 차단하는 수칙 보강
- **`dist/AGENTS.md` 번들링 데드링크 자동 정제 파이프라인 보강 (`scripts/build_dist.py`)**: `01-base.md` 등 구형 로컬 상대 경로 링크를 정규표현식으로 정제하여 데드링크 완전 차단
- **파이썬 패키징 도구 유연성 보강 (`rules/packaging/package-python.md`)**: 기존 프로젝트의 `poetry`, `pip/venv`, `conda` 도구 호환성 및 존중 수칙 보강
- **외부 추천 에이전트 스킬 카탈로그 수립 (`rules/architecture/recommended-external-skills.md`)**: `taste-skill` (5개 세부 스킬) 및 `django-ai-plugins` (4개 세부 스킬)의 압축 테이블 카탈로그 모듈 신설 및 `dist/` 배포 편입
- **공용 배포 스킬 파이프라인 및 원본 동기화 (`skills/`, `scripts/build_dist.py`)**: `skills/` 원본 폴더 내 `.gitkeep` 삭제 및 `dist/skills/` 배포 원본 경로 동시 패키징 반영
- **모르는 지식 및 도구 탐색 실패 시 솔직한 시인 수칙 명시 (`rules/core/01-base.md`, `AGENTS.md`)**: 정보 불확실이나 도구 접근 실패(403 등) 시 지레짐작/거짓 답변(Hallucination)을 금지하고 솔직히 알 수 없음을 인정하는 헌법 수칙 보강
- **통합 파이썬 생태계 지식 베이스 스킬 신설 (`skills/python-ecosystem-kb/`)**: `Awesome Python`, `Awesome Django` 실시간 온디맨드 원격 수집 및 `WikiDocs 14021` 로컬 카탈로그 연계 패키지 추천 스킬 구축 및 `dist/` 배포 번들 편입

---

## [1.0.1] - 2026-07-26

### 🧹 Changed & Refactored
- **문서 동기화 (Doc-Code Disconnect 해소)**: [AGENTS.md](file:///d:/Projects/Private/agent-rules-template/AGENTS.md) 및 [README.md](file:///d:/Projects/Private/agent-rules-template/README.md) 상의 `rules/core/` 구조 표기를 실제 파일명(`01-base.md` ~ `05-docs-maintenance.md`)과 100% 동기화
- **헌법 V항 명확화**: [AGENTS.md](file:///d:/Projects/Private/agent-rules-template/AGENTS.md) 헌법 V항 구문을 실제 빌드 스크립트(`scripts/build_dist.py`) 및 무결성 검증 체계 호출 동작으로 명확히 현실화 및 정정

### 🗑️ Removed
- **형식적 테스트 폴더 삭제**: 유닛 테스트 코드가 없던 껍데기 디렉터리 `tests/` 및 캐시 완전 제거

---

## [1.0.0] - 2026-07-26

### 🚀 Added
- **프로젝트 헌법 및 AGENTS.md 표준 체계 정립**: 핵심 원칙 수립
- **규칙 원본 모듈 (`rules/`)**:
  - `core/`: 01-base, 02-workflow, 03-integrity, 04-standards, 05-docs-maintenance
  - `architecture/`: web-frontend, backend-api, database-orm, library-package, monorepo
  - `frameworks/`: django, react, next, vue, nuxt, fastapi, litestar
  - `packaging/`: package-npm, package-python, docker, deployment-nginx, deployment-python-server
  - `styles/`: python, typescript, javascript, html-css, go, cpp, csharp, dart
- **공용 스킬 모듈 (`skills/`)**: `gitignore-generator` 추가
- **공용 서브에이전트 모듈 (`subagents/`)**: `critical-evaluator.md` 추가
- **내부 전용 메타 모듈 (`.agents/`)**: `skills/rule-validator`, `agents/critical-evaluator.md` 배치
- **자동 조립 스크립트 (`scripts/build_dist.py`)**: `dist/` 배포 번들 자동 조립 도구 구축
- **문서화**: [AGENTS.md](file:///d:/Projects/Private/agent-rules-template/AGENTS.md) 및 [README.md](file:///d:/Projects/Private/agent-rules-template/README.md) 최신 프로젝트 구조 반영 및 [CHANGELOG.md](file:///d:/Projects/Private/agent-rules-template/CHANGELOG.md) 도입

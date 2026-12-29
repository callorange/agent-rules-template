# 규칙과 스킬의 도입 근거

[공통 규칙](#공통-규칙) · [작업 절차](#작업-절차) · [기술별 규칙](#기술별-규칙) · [공용 스킬](#공용-스킬) · [선택형 가이드](#선택형-가이드)

## 공통 규칙

| 원본 | 해결하려던 문제 |
| --- | --- |
| [지침 우선순위](../rules/core/01-base.md#지침-충돌-시-우선순위) · [기술 규칙 선택](../rules/core/01-base.md#작업별-규칙-선택-및-적용-기준) | 프로젝트에 맞는 지침을 찾고 전역 설정과 프로젝트 규칙의 중복 적용을 막습니다. |
| [자율 실행과 승인](../rules/core/01-base.md#안전-경계) · [지시문과 데이터](../rules/core/01-base.md#정보와-파일-보호) | 로컬 수정 요청이 외부 작업 승인으로 확대되거나 도구 출력이 지시로 해석되는 일을 막습니다. |
| [검증 시점과 범위](../rules/core/01-base.md#검증과-문제-해결) · [실패 대응과 보고](../rules/core/01-base.md#실패-대응과-보고) | 편집할 때마다 전체 검사를 반복하는 비용을 줄이고, 환경 문제를 코드 결함으로 오인해 수정하는 일을 막습니다. |
| [사전 계획](../rules/core/02-workflow.md#작업-계획과-의사결정-기준) · [독립 검토 조건](../rules/core/02-workflow.md#적용-조건) | 파일 수로 작업의 위험을 판단하면 작은 권한 변경을 놓치거나 단순한 수정에 불필요한 절차가 생깁니다. |
| [질문과 실행 요청](../rules/core/02-workflow.md#요청-해석과-의사결정) · [작업 위임](../rules/core/02-workflow.md#작업-위임) | 제안을 실행 승인으로 오해한 사례에서 출발했습니다. [모의 비교](decisions/001-user-intent.md)에서는 위임문에서 조건을 빼거나 바꾸면 두 안 모두 잘못 판단했습니다. |
| [개선 목표와 대안](../rules/core/02-workflow.md#개선-목표와-대안-검토) · [단순화와 방어의 한계](../rules/core/02-workflow.md#요구사항과-단순성) | 과도한 조사 없이 가치 있는 선택지를 알리려는 변경입니다. [결정 002](decisions/002-improvement-alternatives.md)의 [재고 제출 실험](verification/002-improvement-alternatives.md#reduced)에서 축소안을 적용한 경우에만 입력 규격 변경을 제안했습니다. |
| [수정 범위와 사용자 작업 보호](../rules/core/03-integrity.md#변경-범위와-사용자-작업-보호) | 같은 원인의 문제를 놓치지 않으면서 사용자 변경과 요청 범위 밖의 코드를 보호합니다. |
| [이름·경로 변경과 기능 제거](../rules/core/03-integrity.md#이름경로-변경과-기능-제거) · [자동 생성 파일](../rules/core/03-integrity.md#자동-생성-파일) | 이름을 바꾼 뒤 설정·자동화에 남은 참조나 원본과 생성물의 불일치를 놓치기 쉽습니다. |
| [서식](../rules/core/04-standards.md#형식과-언어) · [언어 선택](../rules/core/04-standards.md#언어-선택) · [코드 문서화와 주석](../rules/core/04-standards.md#코드-문서화와-주석) | 프로젝트의 작성 관례를 존중하고 코드만으로 알기 어려운 계약과 선택 이유를 남깁니다. |
| [회귀 테스트와 외부 연결](../rules/core/04-standards.md#테스트와-외부-경계) | 검사가 실제 결함을 놓치거나 테스트 중 외부 서비스에 영향을 주는 일을 막습니다. |
| [문서 동기화](../rules/core/05-docs-maintenance.md#문서-동기화) · [규약의 권위](../rules/core/05-docs-maintenance.md#프로젝트-거버넌스-문서)와 [탐색 순서](../rules/core/05-docs-maintenance.md#탐색과-우선순위) | 변경에 영향받는 문서를 찾고, 현재 구현이나 일회성 선택을 확정 정책으로 기록하지 않도록 합니다. |

## 작업 절차

세부 절차는 필요한 작업에서만 읽도록 공통 규칙에서 분리했습니다.

| 원본 | 주요 위험 |
| --- | --- |
| [개발 환경 구성과 복구](../rules/workflows/local-development.md#개발-환경-구성과-복구) · [서버와 백그라운드 프로세스](../rules/workflows/local-development.md#서버와-백그라운드-프로세스) | 검증 과정에서 기존 패키지·설정이 바뀌거나 사용자가 실행한 서버가 종료됨 |
| [브랜치와 병합 대상](../rules/workflows/git.md#브랜치와-병합-대상-결정) · [스테이징과 커밋 대상](../rules/workflows/git.md#스테이징과-커밋-대상-보호) · [커밋 구성과 메시지](../rules/workflows/git.md#승인된-커밋-구성) | 잘못된 브랜치로 병합하거나 무관한 사용자 변경이 커밋에 포함됨 |
| [버전과 변경 이력](../rules/workflows/release.md#버전과-변경-이력-관리) · [프로젝트 버전 전략](../rules/workflows/release.md#프로젝트-버전-전략) · [릴리스·게시·배포](../rules/workflows/release.md#릴리스게시배포) | 버전 변경을 게시 승인으로 오해하거나 검증하지 않은 산출물을 배포함 |
| [독립 검토의 증거와 종료](../rules/workflows/independent-review.md#독립-검토의-증거와-종료) | 검토에서 추정을 결함으로 단정하거나 선택적인 개선을 계속 추가함 |
| [규약 추가 탐색과 등록](../rules/workflows/governance.md#추가-탐색과-등록) · [문서 작성과 보존](../rules/workflows/governance.md#작성과-보존) | 임시 지침이 상시 규약이 되거나 문서 이관 중 출처와 제약이 사라짐 |

## 기술별 규칙

여러 프로젝트에서 반복되는 기술별 주의 사항을 [작업에 맞게 선택](../rules/core/01-base.md#작업별-규칙-선택-및-적용-기준)하도록 나눴습니다.

### 아키텍처

| 원본 | 다루는 문제 |
| --- | --- |
| [백엔드와 API](../rules/architecture/backend-api.md) · [데이터베이스와 ORM](../rules/architecture/database-orm.md) | API 호환성, 접근 범위, 데이터 변경과 구버전 코드의 호환성 |
| [라이브러리와 외부 패키지](../rules/architecture/library-package.md) · [모노레포](../rules/architecture/monorepo.md) · [공개 CLI](../rules/architecture/cli.md) | 패키지 간 의존성, 공개 API와 자동화에 쓰이는 명령어의 호환성 |
| [웹 프론트엔드](../rules/architecture/web-frontend.md) | 화면·상태 관리와 빌드 산출물의 일관성 |
| [AI 애플리케이션과 RAG](../rules/architecture/ai-llm-rag.md) | 모델 출력 검증, 도구 권한과 검색 품질 |
| [외부 연동과 비동기 작업](../rules/architecture/external-integration.md) | 재시도와 이벤트 중복으로 같은 작업이 여러 번 실행되는 문제 |

### 프레임워크

| 원본 | 다루는 문제 |
| --- | --- |
| [Django](../rules/frameworks/django.md) | 단순 CRUD에 불필요한 계층을 추가하거나 함수 이동 후 예약 작업의 경로가 깨지는 문제 |
| [FastAPI](../rules/frameworks/fastapi.md) · [Litestar](../rules/frameworks/litestar.md) | 응답에 내부 필드가 노출되거나 동기 I/O가 이벤트 루프를 막는 문제 |
| [React](../rules/frameworks/react.md) · [Vue](../rules/frameworks/vue.md) | 컴포넌트 분리와 상태 수명, 반응성 유지 |
| [Next.js](../rules/frameworks/next.md) · [Nuxt](../rules/frameworks/nuxt.md) | 서버와 클라이언트의 책임 구분, 중복 요청과 캐시 갱신 |

### 패키징과 배포

| 원본 | 다루는 문제 |
| --- | --- |
| [npm](../rules/packaging/package-npm.md) · [Python 패키징](../rules/packaging/package-python.md) | 배포 패키지의 공개 진입점과 런타임 의존성 |
| [Docker](../rules/packaging/docker.md) · [Nginx](../rules/packaging/deployment-nginx.md) · [Python 서버](../rules/packaging/deployment-python-server.md) | 이미지에 남는 비밀값, 프록시 신뢰 범위와 서버 실행 방식 |
| [CI/CD](../rules/packaging/ci-cd.md) | 배포 권한 노출과 필수 검사 누락 |

### 언어별 스타일

초기 기준은 Google Style Guide를 참고했고 Go와 Dart는 각각 Effective Go와 Effective Dart도 참고했습니다. 프로젝트의 서식 설정을 우선하며, 정렬이나 문법 변환으로 초기화 순서와 실행 결과가 달라지는 경우도 다룹니다.

[C++](../rules/styles/cpp.md) · [C#](../rules/styles/csharp.md) · [Dart·Flutter](../rules/styles/dart.md) · [Go](../rules/styles/go.md) · [HTML·CSS](../rules/styles/html-css.md) · [JavaScript](../rules/styles/javascript.md) · [TypeScript](../rules/styles/typescript.md) · [Python](../rules/styles/python.md)

## 공용 스킬

| 스킬 | 도입 목적과 배경 |
| --- | --- |
| [plan-refiner](../skills/plan-refiner/SKILL.md) | [Felix Rieseberg의 글](https://felixrieseberg.com/how-to-be-more-ambitious-a-tutorial-for-humans-with-models/)에서 착안해 기존 계획의 접근법, 원자료, 도구와 검증 방법을 점검합니다. [결정 002](decisions/002-improvement-alternatives.md)에서도 계획 보완을 요청할 때만 사용하는 범위를 유지했습니다. |
| [project-governance](../skills/project-governance/SKILL.md) | 기존 문서 체계에서 설정 누락과 반복 교정의 원인을 찾고 일회성 승인이 상시 정책으로 굳어지는 일을 막습니다. [결정 003](decisions/003-project-governance-handoff.md)에서 다음 담당자가 결정 근거와 검증 결과를 남길 위치까지 점검하도록 했습니다. |
| [dependency-update-advisor](../skills/dependency-update-advisor/SKILL.md) | 의존성의 선언 버전과 실제 배포 버전을 구분해 보안 대응 시점과 호환성 위험을 판단합니다. |
| [agent-rules-feedback](../skills/agent-rules-feedback/SKILL.md) | 소비 프로젝트에서 원본 저장소로 제보할 때 [일반 제안](../.github/ISSUE_TEMPLATE/improvement.md)과 [보안 신고](../SECURITY.md)를 구분합니다. |
| [gitignore-generator](../skills/gitignore-generator/SKILL.md) | gitignore.io 템플릿을 갱신하면서 사용자 예외를 보존합니다. 기존 마커가 없으면 사용자 규칙 앞에 관리 구역을 추가합니다. |

[설치 검사](../tests/test_sync_agent_rules.py)와 [스킬 목록 검사](../tests/test_global_install.py)는 배포 경로와 설명을 확인합니다. [후속 유지보수 실험](verification/003-project-governance-handoff.md)은 `project-governance`의 문구별 기록 누락을 비교했습니다. 스킬 사용 여부 자체의 효과는 측정하지 않았습니다.

## 선택형 가이드

[가이드](../rules/guides/README.md)는 설계나 추천이 필요한 경우에만 참고합니다.

- [프롬프트와 컨텍스트 설계](../rules/guides/prompt-context-engineering.md)에서는 작업 범위, 결정 권한과 검증 기준을 구분합니다. [참고 자료](../rules/guides/prompt-context-engineering.md#related-material)에는 Superpowers와 codex-downshift가 있습니다.
- [브랜치 전략 선택](../rules/guides/branching-strategies.md)은 프로젝트의 기존 관례를 존중하면서 전략을 추천할 때 사용합니다.

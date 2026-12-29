---
name: rule-validator
description: agent-rules-template의 배포 원본을 build 전에 검사하고, build 후 bundle·metadata·원본 동기화를 기계적으로 검증할 때 사용합니다. 규칙 의미 진단은 명시적 요청이 있거나 규범적 의미 변경의 주된 위험을 기계 검증만으로 확인할 수 없을 때 build 전에 수행합니다.
---

# Rule Validator Skill

이 스킬은 `rules/`(선택형 가이드 포함), `skills/`, `subagents/` 원본과 배포 bundle의 기계적 무결성을 검증합니다. 파일을 편집할 때마다 반복하지 않고, 배포 대상 변경을 하나의 논리적 작업 단위로 마무리할 때 한 번 활성화합니다.

---

## 실행 흐름

저장소 루트에서 실행합니다. 각 필수 검사가 통과한 뒤 다음 단계로 진행합니다.

1. 원본 변경이 안정되면 필요한 경우에만 build 전 의미 진단을 수행합니다.
2. source preflight를 실행합니다.
3. preflight가 통과하면 bundle을 build합니다.
4. 생성된 artifact를 검증합니다.
5. 변경 유형에 해당하는 테스트를 실행합니다.

```bash
python .agents/skills/rule-validator/scripts/validate_rules.py --pre-build
python scripts/build_dist.py
python .agents/skills/rule-validator/scripts/validate_rules.py --post-build
```

`uv run python`, `python3`, `py` 등 프로젝트와 실행 환경에서 사용 가능한 Python 3 명령으로 대체할 수 있습니다. Python 런타임이 없으면 정적 검사를 성공으로 간주하지 말고 미검증 상태와 이유를 보고합니다.

검증 후 검사 대상 원본이 다시 변경되면 pre-build부터 다시 실행합니다. post-build 오류만 수정했고 원본이 바뀌지 않았다면 필요한 build 또는 post-build 검사만 반복합니다.

## 릴리스 전 비교

[저장소 버전 정책](../../../AGENTS.md#5-배포-버전-정책)에 따라 병합·공개를 준비할 때는 최신 공개 커밋을 확인하고 변경 이력의 날짜를 확정한 뒤 실행합니다. 개발 중에는 기존 원본·생성물 검사만으로 예정 버전을 검증할 수 있습니다.

```bash
python .agents/skills/rule-validator/scripts/validate_rules.py --release-base origin/main
```

- 이 명령은 원본과 생성물 검사를 모두 포함합니다. 로컬에서는 최신 `main`을 확인해 기준으로 지정합니다. CI는 PR 대상 브랜치의 기준 SHA 또는 `main` push 직전 SHA만 사용합니다. 기준을 읽지 못하면 실패합니다.
- `main`보다 먼저 공개한 정식 산출물이 있다면 그 출처와 내용을 대조한 커밋을 기준으로 병합 결과를 추가 검사하고 CLI와 설치 계약도 확인합니다. 해당 커밋을 확인할 수 없으면 CI 통과만으로 공개본과의 일치를 판단하지 않습니다.
- 정식 버전은 숫자 세 부분으로 비교합니다. 버전 하락, 동일 번호에서 소유권·해시 등 배포 메타데이터 변경, 최신 버전 구획의 중복·날짜 미확정·변경 내용 누락을 차단합니다. 제목·HTML 주석·코드 펜스의 예시만으로는 변경 기록이 되지 않습니다. 빈 `[Unreleased]` 구획은 허용합니다.
- 공개 기준에 있던 버전 구획이 사라지면 경고합니다. 별도 보관 등 의도한 정리인지 확인합니다. 기존 본문 수정은 비교하지 않습니다.
- 같은 버전에서 CLI·설치 코드나 패키징 설정의 추적 파일이 달라지면 검토를 안내합니다. 새 파일과 공개 계약의 변경 여부, 버전 단계, 이전 방법은 실제 차이와 테스트로 판단합니다. 경고 유무만으로 호환성을 확정하지 않습니다.

## 저장소 사용 안내 검증

`README.md`와 `docs/`의 로컬 링크와 절 참조는 `python -m unittest tests.test_repository_docs -v`로 확인합니다.
README가 배포 폴더도 참조하므로 `--pre-build`와 별도로 실행합니다. 전체 테스트에도 포함되며 안내 문서만 바꿀 때는 배포본을 다시 만들 필요가 없습니다.

## Source Preflight

`--pre-build`는 bundle의 현재 상태와 무관하게 다음 원본 계약을 차단형으로 검사합니다.

- 필수 Core 모듈과 배포 rule category
- UTF-8 인코딩과 금지된 생략 표현
- public skill과 subagent의 YAML frontmatter
- 원본 Markdown 상대 링크와 같은 문서·다른 문서의 절 참조
- `AGENTS.md`, `pyproject.toml`, `README.md`, `CHANGELOG.md`의 version 정합성

## Artifact Verification

`--post-build`는 build가 성공한 뒤 다음 생성 결과를 차단형으로 검사합니다.

- bundle Markdown의 인코딩, frontmatter, 금지 표현과 상대 링크
- bundle metadata와 managed file hash 계약
- bundle metadata의 version 정합성
- 임시 canonical build와 현재 bundle의 파일 집합 및 byte 내용 일치

원본과 배포본에서 로컬 Markdown 링크의 `#` 뒤 식별자를 대상 문서의 제목 또는 명시적인 HTML `id`와 대조합니다.
`#`으로 시작하는 Markdown 제목은 영문 소문자, 공백 대신 하이픈, 중복 시 `-1`부터 붙는 번호를 기준으로 확인합니다.
코드 펜스와 인라인 코드의 예시는 제외합니다. 복잡한 제목은 명시적인 앵커를 사용하고 외부 URL은 조회하지 않습니다.

인자 없이 실행하면 호환성을 위해 source와 artifact를 모두 검사합니다. 일반 유지보수 흐름에서는 시점이 명확한 `--pre-build`와 `--post-build`를 사용합니다.

검사 실패 시 보고된 파일과 원인을 수정하고 해당 검사부터 다시 실행합니다. 실패를 성공으로 보고하거나 정규식을 수작업으로 대신 계산하지 않습니다.

## Build 전 의미적 정합성 권고 진단

의미 진단은 기계 검증의 자동 후속 단계가 아닙니다. 사용자가 의미 감사·검수를 요청했거나 authority, precedence, scope, Hard Rule 등 규범적 의미 변경의 주된 위험을 기계 검증만으로 확인할 수 없는 경우에만, 원본 변경이 안정된 뒤 build 전에 [의미 진단 rubric](references/semantic-audit.md)을 읽고 수행합니다.

같은 변경에 독립 검토도 요구되는 경우에는 의미 진단을 별도로 반복하지 않고, 해당 rubric과 검증 증거를 독립 검토의 입력으로 사용합니다.

의미 진단 결과는 build를 차단하는 기계 오류가 아닌 advisory로 보고합니다. 진단 결과로 원본을 수정했다면 source preflight부터 다시 실행합니다. build 후에는 생성 과정이 규칙 의미를 바꿨다는 구체적 증거가 없는 한 의미 진단을 반복하지 않습니다.

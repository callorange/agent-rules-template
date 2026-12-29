# 프로젝트 문서

| 하려는 일 | 시작할 문서 |
| --- | --- |
| 설치·업데이트, 충돌 해결, 제거 | [설치 및 관리](installation.md) |
| 프로젝트에 맞는 규칙 선택과 스킬 활용 | [사용 안내](usage.md) |
| 공통 규칙에 넣을 내용과 별도로 둘 내용 판단 | [설계 원칙과 배경](design-principles.md) |
| 특정 규칙의 도입 이유와 변경 근거 추적 | [공통 규칙](components.md#공통-규칙) · [작업 절차](components.md#작업-절차) · [기술별 규칙](components.md#기술별-규칙) |
| 스킬의 아이디어 출처와 검증 범위 확인 | [공용 스킬](components.md#공용-스킬) · [선택형 가이드](components.md#선택형-가이드) |
| 결정 배경과 검토한 대안 | [요청 해석과 작업 위임](decisions/001-user-intent.md) · [개선 목표와 대안 검토](decisions/002-improvement-alternatives.md) |
| 대안 제시 빈도와 토큰·시간 비교 | [개선 목표와 대안 검토 실험](verification/002-improvement-alternatives.md) |
| 문서 정비 후 다음 담당자가 변경 근거를 남기는지 확인 | [거버넌스 스킬 변경 이유](decisions/003-project-governance-handoff.md) · [후속 유지보수 실험](verification/003-project-governance-handoff.md) |
| 버전 상승과 공개 호환성 판단 | [릴리스 단위와 검증 근거](decisions/004-release-versioning.md) |

## 문서 작성과 갱신

[구성 요소](components.md)의 해당 항목에 도입·변경·폐기 이유, 확인 가능한 출처와 검증 결과를 간략히 남깁니다. 상세 기록이 있으면 해당 항목에서 연결합니다.

| 바뀐 내용 | 갱신할 문서 |
| --- | --- |
| 프로젝트 전반에 적용하는 설계 원칙과 판단 근거 | [설계 원칙](design-principles.md) |
| 중요한 대안의 비교와 채택·기각·폐기 이유, 영향 | [결정 기록](decisions/) |
| 실험 방법, 측정 결과와 한계 | [검증 기록](verification/) |
| 설치·업데이트·제거 방식 | [설치 및 관리](installation.md) |
| 사용자에게 달라지는 적용 조건, 사용법과 예시 | [사용 안내](usage.md) |

- 결정이나 검증 내용을 별도로 검토하거나 재사용할 필요가 있을 때만 문서를 분리합니다.
- 결정을 대체할 때는 이전 결정과 변경 이유를 연결합니다. 불분명한 출처나 효과를 추측하거나 과거 이력을 일괄 복원하지 않습니다.
- 의미가 그대로인 오탈자·서식 수정에는 별도 결정·검증 기록이 필요하지 않습니다.

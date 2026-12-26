---
name: gitignore-generator
description: gitignore.io에서 템플릿을 검색하거나 프로젝트의 기술 스택에 맞는 .gitignore를 생성하고 기존 파일의 관리 구역을 갱신할 때 사용합니다.
---

# gitignore.io 템플릿 검색과 .gitignore 관리

## 실행 전 확인

- 생성·갱신 시 기술 스택과 기존 `.gitignore`를 확인합니다. 전송 범위와 사용자 규칙을 지킬 수 있으면 기존 생성 절차를 따릅니다. 팀에서 반복 사용한다면 프로젝트의 패키지 정책에 따라 개발 전용 도구를 검토할 수 있습니다.
- 생성 스크립트는 Toptal의 gitignore.io API URL 경로에 언어·프레임워크·IDE·OS의 공개 템플릿 이름만 보냅니다. 프로젝트명, 내부 경로, 파일 내용, 비밀값은 보내지 않습니다.
- 이 API나 스킬로 생성을 요청했거나 같은 대상·범위의 전송을 승인했다면 다시 묻지 않습니다. 파일 생성·수정만 요청했거나 전송 대상·범위가 달라지면 대상과 키워드를 알리고 승인받거나 외부 호출 없이 작성합니다.
- 요청한 경로와 범위만 변경합니다. 변경 요청이 없거나 대상이 불분명하면 출력 경로와 기존 내용 보존 방법을 먼저 확인합니다.

## 실행 방법

프로젝트 루트에서 실행합니다. 전역 설치 시 스크립트 경로만 이 문서 옆 `scripts/`의 절대 경로로 바꿉니다. 기본 출력은 `.gitignore`입니다(변경 시 `-Output` / `-o`). Python은 필요 없습니다.

공식 이름(C#은 `csharp`)을 쉼표로 구분합니다. 불분명하면 `-List` / `-l`로 조회합니다. `list`는 조회 전용입니다. 목록 조회는 프로젝트 정보를 보내지 않아 외부 조회가 허용되면 별도 승인 없이 실행할 수 있습니다.

**Windows · PowerShell 5.1 이상**

```powershell
& ./.agents/skills/gitignore-generator/scripts/gitignore.ps1 -Exact -Targets "python,visualstudiocode,windows"
```

**Linux · macOS · Git Bash** — Bash, `curl`, `iconv`와 기본 셸 유틸리티 필요

```bash
bash .agents/skills/gitignore-generator/scripts/gitignore.sh -e -t "python,visualstudiocode,windows"
```

`-Exact` / `-e`는 공식 이름을 그대로 사용합니다. 생략하면 다음 별칭을 변환합니다.

- `react` → `reactnative,node`, `jetbrains` → `jetbrains+all`
- `vscode` → `visualstudiocode`, `mac` → `macos`, `py` → `python`, `dotnet` → `dotnetcore`

## 기존 파일 보호

아래와 정확히 일치하는 줄만 마커입니다. 주석 중간의 인용은 사용자 내용입니다.

```gitignore
# >>> gitignore-generator managed section start >>>
# <<< gitignore-generator managed section end <<<
```

- 마커가 없으면 파일 끝에 관리 구역을 추가하고, 순서대로 한 쌍만 있으면 **구역 안의 직접 수정을 포함해 해당 구역만 교체**합니다. 유지할 규칙은 밖에 둡니다.
- 마커가 한쪽만 있거나 순서가 뒤집혔거나 중복되면 API 호출 전에 중단합니다. 임의로 복구하지 말고 충돌 구역과 보존할 내용을 사용자와 확인합니다.
- 기존 UTF-8 파일의 BOM 여부와 구역 밖 바이트를 보존합니다. 교체 시 시작 마커의 개행, 추가 시 가장 자주 쓰인 개행(동수면 첫 개행, 없으면 LF)을 씁니다. 새 파일은 BOM 없는 UTF-8과 LF로 만듭니다.
- 교체 전 `<출력 경로>.bak_YYYYMMDD_HHMMSS`로 백업하며 이름이 겹치면 번호를 붙입니다. `-NoBackup` / `-n`은 백업만 생략합니다.
- 일반 파일이 아닌 경우, 인코딩·개행을 보존할 수 없는 경우, 다운로드·응답 검증·백업 실패 또는 작업 중 원본 변경 감지 시에는 교체하지 않고 원인을 보고합니다.
- 생성 후 요청한 기술에 맞는지, 필요한 파일이 의도치 않게 제외되지 않는지 확인합니다.

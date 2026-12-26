---
name: gitignore-generator
description: gitignore.io에서 템플릿을 검색하거나 프로젝트의 기술 스택에 맞는 .gitignore를 생성하고 기존 파일의 관리 구역을 갱신할 때 사용합니다.
---

# gitignore.io 템플릿 검색과 .gitignore 관리

## 실행 전 확인

- **목록 조회**(`-List` / `-l`)는 프로젝트 정보를 보내지 않습니다. 외부 조회가 허용된 환경에서는 별도 승인 없이 실행할 수 있습니다.
- **생성·갱신**은 선택한 언어·프레임워크·IDE·OS의 공개 템플릿 이름만 Toptal의 gitignore.io API URL 경로에 전송합니다. 프로젝트명, 내부 경로, 파일 내용, 비밀값을 넣지 않습니다.
- 사용자가 이 API나 스킬로 생성을 요청했거나 같은 범위의 전송을 이미 승인했으면 다시 묻지 않습니다. 파일 생성·수정만 요청했다면 외부 호출 전에 전송 대상과 키워드를 알리고 승인을 받거나 외부 호출 없이 로컬에서 작성합니다.
- 파일 변경은 요청한 경로와 범위로 제한합니다. 변경 요청이 없거나 대상이 불명확하면 출력 경로와 기존 내용 보존 방법을 먼저 확인합니다.

## 실행 방법

현재 프로젝트 루트에서 실행합니다. 전역 설치에서는 아래 스크립트 경로만 이 문서 옆 `scripts/`의 절대 경로로 바꿉니다. 기본 출력은 현재 프로젝트의 `.gitignore`입니다. Python은 필요하지 않습니다.

**Windows · PowerShell 5.1 이상**

```powershell
& ./.agents/skills/gitignore-generator/scripts/gitignore.ps1 -List
& ./.agents/skills/gitignore-generator/scripts/gitignore.ps1 -Targets "python,vscode,windows" -Output ".gitignore"
```

**Linux · macOS · Git Bash**에서는 Bash, `curl`, `iconv`와 기본 셸 유틸리티가 필요합니다.

```bash
bash .agents/skills/gitignore-generator/scripts/gitignore.sh -l
bash .agents/skills/gitignore-generator/scripts/gitignore.sh -t "python,vscode,windows" -o ".gitignore"
```

| 별칭 | 전송할 템플릿 이름 |
| --- | --- |
| `vscode` | `visualstudiocode` |
| `mac` | `macos` |
| `py` | `python` |
| `dotnet` | `dotnetcore` |
| `react` | `reactnative,node` |
| `jetbrains` | `jetbrains+all` |

## 기존 파일 보호

다음 두 줄과 각각 정확히 일치하는 줄만 시작·종료 마커입니다. 주석 중간에 인용된 마커는 사용자 내용입니다.

```gitignore
# >>> gitignore-generator managed section start >>>
# <<< gitignore-generator managed section end <<<
```

- 마커가 없으면 파일 끝에 관리 구역을 추가합니다. 시작과 종료가 순서대로 한 쌍만 있으면 해당 구역만 교체합니다. **구역 안의 직접 수정은 갱신할 때 사라지므로** 유지할 규칙은 구역 밖에 둡니다.
- 마커가 한쪽만 있거나 순서가 뒤집혔거나 중복되면 API 호출 전에 중단합니다. 임의로 복구하지 말고 충돌한 구역과 보존할 내용을 사용자와 확인합니다.
- 기존 UTF-8 파일의 BOM 여부와 관리 구역 밖 바이트를 보존합니다. 교체 시 시작 마커의 개행을, 추가 시 기존 파일에서 더 많이 쓰인 개행을 따릅니다. 동수이면 첫 개행을 따르고, 개행이 없으면 LF를 씁니다. 새 파일은 BOM 없는 UTF-8과 LF로 만듭니다.
- 기존 파일은 교체 전에 `<출력 경로>.bak_YYYYMMDD_HHMMSS`로 백업합니다. 이름이 겹치면 번호를 붙입니다. `-NoBackup` / `-n`은 백업만 생략합니다.
- 일반 파일이 아니거나 인코딩·개행을 안전하게 처리할 수 없는 경우, 다운로드·응답 검증이나 백업이 실패한 경우, 작업 중 원본 변경을 감지한 경우에는 교체하지 않습니다. 오류 원인을 확인하고 보고합니다.

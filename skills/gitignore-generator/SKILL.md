---
name: gitignore-generator
description: gitignore.io에서 템플릿을 찾거나 프로젝트에 맞는 .gitignore를 생성할 때 사용합니다. 내용만 요청하면 파일을 쓰지 않습니다.
---

# gitignore.io로 .gitignore 만들기

사용자가 지정한 기술을 우선하고, 지정하지 않았다면 프로젝트에서 실제로 쓰는 언어와 도구에 필요한 템플릿만 고릅니다. 이름이 불확실하거나 검색을 요청받았을 때만 [공식 목록](https://www.toptal.com/developers/gitignore/api/list)을 조회합니다. 검색만 요청받으면 이름을 알려 주고 종료합니다.

[공식 CLI 방식](https://docs.gitignore.io/install/command-line)으로 공개 템플릿 이름만 쉼표로 묶어 한 번에 요청합니다. 프로젝트명, 내부 경로, 파일 내용이나 비밀값은 보내지 않습니다.
이 스킬이나 gitignore.io를 통한 생성을 요청했거나 같은 범위의 전송을 승인했다면 다시 묻지 않습니다. 파일 작성만 요청했다면 전송 전에 대상과 템플릿 이름을 확인받거나 로컬에서 작성합니다.

예를 들어 Python과 Django를 함께 요청할 때는 다음처럼 본문을 받습니다. 환경에 맞는 HTTP 도구를 사용해도 됩니다.

```bash
curl -qfsS --max-time 15 'https://www.toptal.com/developers/gitignore/api/python,django'
```

응답이 요청한 기술의 무시 규칙인지 확인합니다. 요청 실패, 사용량 제한, 차단 또는 잘못된 응답이면 재시도나 우회 없이 중단하고 원인을 알립니다.

- **내용만 요청**하면 응답 본문만 제공합니다.
- **새 파일**은 요청한 경로(기본은 프로젝트 루트의 `.gitignore`)에 본문 그대로 저장합니다.
- **기존 파일**에 응답을 직접 덮어쓰지 않습니다. 사용자 규칙과 순서를 보존하고 요청한 범위만 수정합니다. 교체 범위가 불분명하면 먼저 확인합니다.

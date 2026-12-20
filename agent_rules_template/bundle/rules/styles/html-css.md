# HTML/CSS Style Guide (HTML/CSS 스타일 및 컨벤션 지침)

Google HTML/CSS Style Guide 및 modern web 베스트 프랙티스 기반의 스타일 규격입니다.
기존 프로젝트에서는 설정 파일과 디자인 시스템을 우선하며, 신규 프로젝트에서는 이 문서를 기본 프로필로 사용하고 formatter·linter 설정으로 기계적으로 확정하십시오.

---

## 🌐 1. 일반 규칙 (General Rules)

- **프로토콜 (Protocol)**: 외부 네트워크에서 불러오는 이미지·스크립트 등에는 `HTTPS`를 사용합니다. 같은 출처의 리소스에는 상대 경로를 사용할 수 있으며, 로컬 개발 서버의 프로토콜은 프로젝트 설정을 따릅니다.
- **대소문자**: HTML 태그와 속성명에는 소문자를 권장합니다. 대소문자가 의미를 갖는 식별자, 경로, 속성값과 SVG 이름은 보존하십시오.
- **인코딩 (Encoding)**: BOM이 없는 `UTF-8`을 사용하며 HTML 헤더에 `<meta charset="utf-8">`을 명시합니다.

---

## 📄 2. HTML 스타일 규칙 (HTML Rules)

- **문서 타입 (Doctype)**: 최상단에 `<!doctype html>`을 명시하십시오.
- **시맨틱 태그 (Semantics)**: HTML5 시맨틱 요소(`<article>`, `<section>`, `<nav>`, `<header>`, `<footer>` 등)를 목적에 맞게 적극 활용하십시오.
- **대체 텍스트 (Accessibility)**: 모든 `<img>` 태그에는 `alt` 속성을 필수 지정하십시오.
- **관심사 분리 (Separation of Concerns)**:
  HTML 구조, CSS 표현 및 JS 동작을 적절히 분리하고 불필요한 인라인 style/script를 피하십시오.
  스타일시트와 스크립트의 배치는 프로젝트의 bundler·component architecture 및 기존 관례에 따르십시오.
- **불필요한 type 속성 생략**: `<link rel="stylesheet">` 및 `<script>` 태그에서 `type="text/css"`, `type="text/javascript"` 속성을 생략하십시오.

---

## 🎨 3. CSS 스타일 및 포맷팅 (CSS Rules)

- **클래스 명명 규칙 (Class Naming)**: Meaningful하고 하이픈(`-`)으로 구획된 소문자 명명(Kebab-case)을 사용하십시오.
  - Good: `.video-player`, `.site-navigation`
  - Bad: `.vid`, `.red-text`
- **ID 선택자 자제**: 스타일링 목적으로 ID 선택자(`#id`) 사용을 지양하고 클래스 선택자(`.class`)를 우선 사용하십시오.
- **축약 속성 (Shorthand)**: 가능한 경우 축약 속성(`padding`, `margin`, `font` 등)을 활용하십시오.
- **`!important` 사용 금지**: css 특이도(Specificity) 구조를 깨뜨리는 `!important` 구문 사용을 지양하십시오.
- **일관된 색상 체계 및 Semantic State Color**:
  현재 프로젝트의 기존 디자인 토큰 및 컬러 시스템을 우선합니다.
  브랜드 정체성을 나타내는 강조 색상(Accent Color)과 톤앤매너(회색조 일관성 등)를 일관되게 유지하되, 상태를 전달하는 시맨틱 색상(`success`, `warning`, `error/destructive`, `info`, `progress/status` 등)은 정보 전달과 사용성을 위해 명확하게 구분하여 사용합니다.
  단일 accent 제한을 이유로 시맨틱 상태 색상을 억제하거나 자의적인 채도 수치(예: 채도 80% 미만)를 불필요한 강제 규칙으로 적용하지 마십시오.
- **AI 진부함 방지 (Anti-Default Aesthetics)**: 무의미하고 상투적인 AI 보라색/네온 그라데이션 남발을 지양하고, 브랜드와 목적에 맞는 조화로운 컬러 팔레트를 사용하십시오.
- **속성 선언 순서**:
  CSS 속성 선언 순서는 프로젝트의 formatter(Prettier 등) 또는 stylelint 설정을 우선하고, 설정이 없는 경우 기존 코드베이스의 일관된 관례를 따릅니다. 별도 기준이 없는 신규 파일에서는 논리적 그룹(위치 → 박스모델 → 타이포그래피 → 시각효과) 또는 일관된 기준을 적용할 수 있습니다.
  단지 정렬 순서만을 맞추기 위해 요청과 무관한 기존 CSS 속성 블록을 대량 재정렬(vanity edits)하지 마십시오.

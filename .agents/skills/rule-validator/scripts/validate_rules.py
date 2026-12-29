#!/usr/bin/env python3
"""배포 원본과 생성된 bundle의 무결성을 검사합니다."""

import argparse
import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from datetime import date
from html import unescape
from pathlib import Path
from urllib.parse import unquote

# 프로젝트 루트 디렉터리 설정 (.agents/skills/rule-validator/scripts/ -> 프로젝트 루트)
ROOT_DIR = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT_DIR))
RULES_DIR = ROOT_DIR / "rules"
SKILLS_DIR = ROOT_DIR / "skills"
SUBAGENTS_DIR = ROOT_DIR / "subagents"
BUNDLE_DIR = ROOT_DIR / "agent_rules_template" / "bundle"
from agent_rules_template.scripts.sync import load_json, validate_bundle  # noqa: E402
from scripts import build_dist  # noqa: E402

# 금지된 출력 생략 표현 패턴
FORBIDDEN_PATTERNS = [
    (re.compile(r"\.\.\.\s*\(중략\)\s*\.\.\."), "... (중략) ..."),
    (re.compile(r"//\s*기존\s*(내용|코드)\s*와?\s*동일"), "// 기존 내용과 동일"),
    (re.compile(r"\[나머지\s*부분\s*생략\]"), "[나머지 부분 생략]"),
    (re.compile(r"\(이전\s*코드는\s*위와\s*같음\)"), "(이전 코드는 위와 같음)"),
]

LINK_PATTERN = re.compile(r"\[[^\]]+\]\(\s*(<[^>]+>|[^\s)]+)(?:\s+(?:\"[^\"]*\"|'[^']*'))?\s*\)")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
FENCE = re.compile(r"^[ \t]*(`{3,}|~{3,})")
HEADING = re.compile(r"^ {0,3}#{1,6}[ \t]+(.+)")
HTML_ID = re.compile(r"""<[a-z][\w:-]*\b[^>]*?\s+id\s*=\s*(["'])([^"']+)\1""", re.I)


def _visible_lines(content: str) -> Iterator[tuple[int, str]]:
    """코드 펜스 안의 예시는 제외하고 원본 줄 번호를 유지합니다."""
    fence = ""
    for number, line in enumerate(content.splitlines(), 1):
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not line[marker.end():].strip():
                fence = ""
        elif marker and (marker[1][0] == "~" or "`" not in line[marker.end():]):
            fence = marker[1]
        else:
            yield number, line


def _heading_text(title: str) -> str:
    """인라인 코드의 식별자와 태그 예시는 일반 텍스트로 보존합니다."""
    def plain(text: str) -> str:
        text = re.sub(r"<[^>]+>", "", text)
        text = re.sub(r"(?<!\w)(_+)(.+?)\1(?!\w)", r"\2", text)
        return unescape(text)

    title = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", title)
    parts = []
    start = 0
    for code in INLINE_CODE.finditer(title):
        parts.extend((plain(title[start:code.start()]), code[2]))
        start = code.end()
    parts.append(plain(title[start:]))
    return "".join(parts)


def _section_ids(lines: list[tuple[int, str]]) -> set[str]:
    """프로젝트에서 쓰는 Markdown 제목과 명시적 HTML id를 수집합니다."""
    headings = set()
    explicit = set()
    for _, line in lines:
        explicit.update(m[2] for m in HTML_ID.finditer(INLINE_CODE.sub(" ", line)))
        heading = HEADING.match(line)
        if not heading:
            continue
        title = re.sub(r"\s+#+\s*$", "", heading[1]).strip()
        base = re.sub(r"[^\w -]", "", _heading_text(title).lower()).replace(" ", "-")
        anchor = base
        suffix = 0
        while anchor in headings:
            suffix += 1
            anchor = f"{base}-{suffix}"
        headings.add(anchor)
    return headings | explicit


def check_markdown_files(files: list[Path]) -> list[str]:
    """파일별로 한 번 읽고 원본 줄 번호를 유지하며 예시 코드를 제외합니다."""
    errors = []
    sections: dict[Path, set[str] | None] = {}
    references = []

    def read_document(path: Path, *, check_body: bool) -> None:
        if path in sections:
            return
        sections[path] = None
        relative = path.relative_to(ROOT_DIR)
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as error:
            errors.append(f"[{relative}] UTF-8 인코딩 오류: {error}")
            return
        except OSError as error:
            errors.append(f"[{relative}] 파일 읽기 실패: {error}")
            return

        lines = list(_visible_lines(content))
        sections[path] = _section_ids(lines)
        if not check_body:
            return

        if (
            path.name == "SKILL.md"
            or path.is_relative_to(SUBAGENTS_DIR)
            or path.is_relative_to(BUNDLE_DIR / ".agents/agents")
        ):
            try:
                build_dist.read_frontmatter(path, content=content)
            except ValueError as error:
                errors.append(str(error))

        for number, line in lines:
            line = INLINE_CODE.sub(" ", line)
            for pattern, label in FORBIDDEN_PATTERNS:
                if pattern.search(line):
                    errors.append(f"[{relative}:{number}] 금지된 생략 표현 발견: '{label}'")
            for match in LINK_PATTERN.finditer(line):
                target = match[1].strip().strip("<>")
                if target.lower().startswith(("http://", "https://", "mailto:", "file:", "//")):
                    continue
                location, _, fragment = target.partition("#")
                try:
                    destination = (path.parent / location).resolve() if location else path
                    if not destination.exists():
                        errors.append(f"[{relative}:{number}] 깨진 링크: {target} ({destination})")
                    elif fragment and destination.suffix.lower() == ".md" and destination.is_file():
                        if destination.is_relative_to(ROOT_DIR):
                            references.append((relative, number, target, destination, unquote(fragment)))
                        else:
                            errors.append(f"[{relative}:{number}] 저장소 밖의 절 참조: {target}")
                except (OSError, RuntimeError, ValueError) as error:
                    errors.append(f"[{relative}:{number}] 링크 확인 실패: {target} ({error})")

    # 검사 순서와 무관하게 대상 문서의 인덱스를 재사용합니다.
    for path in files:
        read_document(path, check_body=True)
    for relative, number, target, destination, fragment in references:
        read_document(destination, check_body=False)
        anchors = sections[destination]
        if anchors is not None and fragment not in anchors:
            errors.append(f"[{relative}:{number}] 대상 절을 찾을 수 없습니다: {target}")
    return errors


def check_source_layout() -> list:
    """필수 Core 및 rule 카테고리의 build 포함 여부를 검사합니다."""
    try:
        build_dist.validate_source_layout()
    except (OSError, RuntimeError, ValueError) as error:
        return [f"[source layout] {error}"]
    return []


def check_version_coherence(
    root_dir: Path = ROOT_DIR,
    bundle_dir: Path = BUNDLE_DIR,
    *,
    include_source: bool = True,
    include_bundle: bool = True,
) -> list:
    """배포 버전 원본과 동기화 대상의 일치 여부를 검사합니다."""
    errors = []
    try:
        expected = build_dist.template_version(root_dir)
        declared = {}
        if include_source:
            pyproject_text = (root_dir / "pyproject.toml").read_text(encoding="utf-8")
            project_match = re.search(
                r"(?ms)^\[project\]\s*$.*?^version\s*=\s*[\"']([^\"']+)[\"']",
                pyproject_text,
            )
            readme_text = (root_dir / "README.md").read_text(encoding="utf-8")
            readme_match = re.search(r"현재 버전은 \*\*([^*]+)\*\*", readme_text)
            changelog_text = (root_dir / "CHANGELOG.md").read_text(encoding="utf-8")
            declared.update({
                "pyproject.toml": project_match.group(1) if project_match else None,
                "README.md": readme_match.group(1).strip() if readme_match else None,
            })
        if include_bundle:
            metadata = load_json(bundle_dir / "metadata.json")
            declared["bundle/metadata.json"] = metadata.get("template_version")
        for source, value in declared.items():
            if value != expected:
                errors.append(
                    f"[version] {source}의 버전 {value!r}이 AGENTS.md의 {expected!r}과 일치하지 않습니다."
                )
        if include_source and not re.search(
            rf"(?m)^## \[{re.escape(expected)}\](?:\s|$)", changelog_text
        ):
            errors.append(f"[version] CHANGELOG.md에 [{expected}] 버전 구획이 없습니다.")
    except (OSError, ValueError) as error:
        errors.append(f"[version] 버전 정합성 검사 실패: {error}")
    return errors


def _git(root: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", *args], cwd=root, stderr=subprocess.PIPE, encoding="utf-8"
    ).strip()


def _release_number(version: object) -> tuple[int, ...]:
    part = r"(?:0|[1-9][0-9]*)"
    if not isinstance(version, str) or not re.fullmatch(rf"{part}\.{part}\.{part}", version):
        raise ValueError(f"정식 릴리스 버전은 X.Y.Z 형식이어야 합니다: {version!r}")
    return tuple(map(int, version.split(".")))


def _changelog_sections(text: str) -> list[tuple[str, str]]:
    """코드 예시와 주석을 제외한 변경 이력을 구획 제목과 본문으로 나눕니다."""
    # 인라인 코드로 인용한 주석 시작 기호가 뒤의 버전 구획을 가리지 않게 합니다.
    visible = "\n".join(INLINE_CODE.sub("code", line) for _, line in _visible_lines(text))
    visible = re.sub(r"<!--.*?(?:-->|\Z)", "", visible, flags=re.DOTALL)
    sections = []
    for section in re.split(r"(?m)^ {0,3}##[ \t]+", visible)[1:]:
        title, _, body = section.partition("\n")
        if sections or title.startswith("["):
            sections.append((title.strip(), body.strip()))
    return sections


def _changelog_versions(sections: list[tuple[str, str]]) -> set[str]:
    return {
        match[1] for title, _ in sections
        if (match := re.match(r"^\[([0-9]+\.[0-9]+\.[0-9]+)\]", title))
    }


def _has_change_text(body: str) -> bool:
    for line in body.splitlines():
        if HEADING.match(line) or re.match(r"^ {0,3}\[[^\]]+\]:", line):
            continue
        if re.search(r"\w", re.sub(r"^\s*\d+[.)](?:\s+|$)", "", line)):
            return True
    return False


def _finalized_changelog(sections: list[tuple[str, str]], version: str) -> bool:
    """최신 번호 구획은 하나만 존재하고 날짜가 확정돼야 합니다."""
    titles = [title for title, _ in sections]
    if any("unreleased" in title.lower() for title in titles):
        return False
    if sum(title.startswith(f"[{version}]") for title in titles) != 1:
        return False
    match = re.fullmatch(re.escape(f"[{version}] - ") + r"([0-9]{4}-[0-9]{2}-[0-9]{2})", titles[0])
    if not match:
        return False
    try:
        date.fromisoformat(match[1])
    except ValueError:
        return False
    return True


def check_release_base(base: str, root_dir: Path = ROOT_DIR) -> list[str]:
    """검증한 현재 배포본을 공개 기준 커밋의 소유권·해시 기록과 비교합니다."""
    path = "agent_rules_template/bundle/metadata.json"
    try:
        if not base.strip():
            raise ValueError("공개 기준 커밋을 지정하세요.")
        commit = _git(root_dir, "rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}")
        previous = json.loads(_git(root_dir, "cat-file", "blob", f"{commit}:{path}"))
        if not isinstance(previous, dict):
            raise ValueError("기준 metadata가 JSON object가 아닙니다.")
        current = load_json(root_dir / path)
        old, new = previous.get("template_version"), current.get("template_version")
        errors = []
        if _release_number(new) < _release_number(old):
            errors.append(f"[release] 공개 버전 {old}보다 낮은 버전입니다: {new}")
        elif new == old:
            if current != previous:
                errors.append(f"[release] 공개 버전 {old}와 동일한 번호로 배포 내용이 변경됐습니다.")
            elif _git(
                root_dir, "diff", "--name-only", "--no-ext-diff", commit, "--",
                "agent_rules_template/scripts", "agent_rules_template/__init__.py", "pyproject.toml",
            ):
                print(
                    "[release] CLI·설치·패키징 변경이 있습니다. 공개 계약과 버전 유지 근거를 검토하세요.",
                    file=sys.stderr,
                )

        published = _changelog_sections(_git(root_dir, "cat-file", "blob", f"{commit}:CHANGELOG.md"))
        sections = _changelog_sections((root_dir / "CHANGELOG.md").read_text(encoding="utf-8"))
        missing = _changelog_versions(published) - _changelog_versions(sections)
        if missing:
            print(
                "[release] CHANGELOG.md에서 기존 공개 버전 구획이 사라졌습니다. "
                f"의도한 정리인지 확인하세요: {', '.join(sorted(missing))}",
                file=sys.stderr,
            )
        if sections and sections[0] == ("[Unreleased]", ""):
            sections.pop(0)
        if not _finalized_changelog(sections, new):
            errors.append(f"[release] CHANGELOG.md 최신 [{new}] 구획과 확정 날짜를 확인하세요.")
        elif not _has_change_text(sections[0][1]):
            errors.append(f"[release] CHANGELOG.md [{new}] 구획에 변경 내용을 작성하세요.")
        return errors
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        return [f"[release] 공개 기준 {base!r} 비교 실패: {error}"]


def _bundle_files(directory: Path) -> set[Path]:
    return {p.relative_to(directory) for p in directory.rglob("*") if p.is_file()}


def check_dist_freshness() -> list[str]:
    """실행별 임시 bundle과 현재 배포본의 파일 목록 및 바이트를 대조합니다."""
    try:
        with tempfile.TemporaryDirectory(dir=ROOT_DIR, prefix=".rule-validator-build-") as work:
            generated = Path(work) / "bundle"
            with contextlib.redirect_stdout(io.StringIO()):
                build_dist.build_dist(generated)
            expected = _bundle_files(generated)
            actual = _bundle_files(BUNDLE_DIR)
            missing = sorted(expected - actual)
            unexpected = sorted(actual - expected)
            stale = sorted(
                path for path in expected & actual
                if (generated / path).read_bytes() != (BUNDLE_DIR / path).read_bytes()
            )
    except (OSError, RuntimeError, ValueError) as error:
        return [f"[dist freshness] {error}"]

    differences = []
    if missing:
        differences.append("누락: " + ", ".join(str(path) for path in missing))
    if unexpected:
        differences.append("예상 밖: " + ", ".join(str(path) for path in unexpected))
    if stale:
        differences.append("내용 불일치: " + ", ".join(str(path) for path in stale))
    if differences:
        details = "; ".join(differences)
        return [f"[dist freshness] bundle이 원본과 일치하지 않습니다 ({details}). "
                "'python scripts/build_dist.py'를 실행하십시오."]
    return []


def check_dist_metadata() -> list:
    """원본 layout을 해석하지 않고 bundle 계약을 검증합니다."""
    if not BUNDLE_DIR.exists():
        return ["bundle 디렉터리가 존재하지 않습니다."]
    try:
        validate_bundle(BUNDLE_DIR)
    except (OSError, ValueError, KeyError) as error:
        return [f"[dist metadata] {error}"]
    return []


def collect_source_markdown() -> list[Path]:
    """배포 원본과 루트 헌법의 Markdown 파일을 수집합니다."""
    files = []
    for directory in (RULES_DIR, SKILLS_DIR, SUBAGENTS_DIR):
        files.extend(directory.rglob("*.md"))
    root_agents = ROOT_DIR / "AGENTS.md"
    if root_agents.exists():
        files.append(root_agents)
    return files


def collect_bundle_markdown() -> list[Path]:
    """생성된 bundle의 Markdown 파일을 수집합니다."""
    return list(BUNDLE_DIR.rglob("*.md"))


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="배포 원본과 bundle을 검증합니다.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--pre-build",
        action="store_true",
        help="bundle을 요구하지 않고 배포 원본만 검사합니다.",
    )
    mode.add_argument(
        "--post-build",
        action="store_true",
        help="build 후 생성된 bundle과 원본 동기화를 검사합니다.",
    )
    mode.add_argument(
        "--release-base",
        metavar="COMMIT",
        help="원본과 bundle을 모두 검사하고 지정한 공개 커밋과 릴리스 결과를 비교합니다.",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    run_source = not args.post_build
    run_bundle = not args.pre_build
    all_errors = []

    if run_source:
        source_files = collect_source_markdown()
        print(f"원본 Markdown {len(source_files)}개 검사")
        all_errors.extend(check_source_layout())
        all_errors.extend(check_markdown_files(source_files))
        all_errors.extend(check_version_coherence(include_bundle=False))

    if run_bundle:
        bundle_files = collect_bundle_markdown()
        print(f"Bundle Markdown {len(bundle_files)}개 검사")
        all_errors.extend(check_markdown_files(bundle_files))
        all_errors.extend(check_dist_metadata())
        all_errors.extend(check_version_coherence(include_source=False))
        all_errors.extend(check_dist_freshness())

    if args.release_base is not None and not all_errors:
        all_errors.extend(check_release_base(args.release_base))

    if all_errors:
        print(f"검증 실패 ({len(all_errors)}건)", file=sys.stderr)
        for error in all_errors:
            print(f"  - {error}", file=sys.stderr)
        sys.exit(1)
    print("검증 통과")
    sys.exit(0)


if __name__ == "__main__":
    main()

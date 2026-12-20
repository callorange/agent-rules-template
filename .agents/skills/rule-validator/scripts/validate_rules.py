#!/usr/bin/env python3
"""배포 원본과 생성된 bundle의 무결성을 검사합니다."""

import argparse
import contextlib
import io
import re
import sys
import tempfile
from pathlib import Path

# 프로젝트 루트 디렉터리 설정 (.agents/skills/rule-validator/scripts/ -> 프로젝트 루트)
ROOT_DIR = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT_DIR))
RULES_DIR = ROOT_DIR / "rules"
GUIDES_DIR = ROOT_DIR / "guides"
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
CODE_BLOCK = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE = re.compile(r"`[^`\n]+`")


def check_markdown_files(files: list[Path]) -> list[str]:
    """파일별로 한 번 읽고 원본 줄 번호를 유지하며 예시 코드를 제외합니다."""
    errors = []
    for path in files:
        relative = path.relative_to(ROOT_DIR)
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as error:
            errors.append(f"[{relative}] UTF-8 인코딩 오류: {error}")
            continue
        except OSError as error:
            errors.append(f"[{relative}] 파일 읽기 실패: {error}")
            continue

        if (
            path.name == "SKILL.md"
            or path.is_relative_to(SUBAGENTS_DIR)
            or path.is_relative_to(BUNDLE_DIR / ".agents/agents")
        ):
            try:
                build_dist.read_frontmatter(path, content=content)
            except ValueError as error:
                errors.append(str(error))

        visible = CODE_BLOCK.sub(lambda match: "\n" * match[0].count("\n"), content)
        for number, line in enumerate(visible.splitlines(), 1):
            line = INLINE_CODE.sub(" ", line)
            for pattern, label in FORBIDDEN_PATTERNS:
                if pattern.search(line):
                    errors.append(f"[{relative}:{number}] 금지된 생략 표현 발견: '{label}'")
            for match in LINK_PATTERN.finditer(line):
                target = match[1].strip().strip("<>")
                if target.startswith(("http://", "https://", "mailto:", "#", "file:")):
                    continue
                location = target.partition("#")[0]
                if not location:
                    continue
                try:
                    destination = (path.parent / location).resolve()
                    if not destination.exists():
                        errors.append(f"[{relative}:{number}] 깨진 링크: {target} ({destination})")
                except (OSError, RuntimeError, ValueError) as error:
                    errors.append(f"[{relative}:{number}] 링크 확인 실패: {target} ({error})")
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
    for directory in (RULES_DIR, GUIDES_DIR, SKILLS_DIR, SUBAGENTS_DIR):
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

    if all_errors:
        print(f"검증 실패 ({len(all_errors)}건)", file=sys.stderr)
        for error in all_errors:
            print(f"  - {error}", file=sys.stderr)
        sys.exit(1)
    print("검증 통과")
    sys.exit(0)


if __name__ == "__main__":
    main()

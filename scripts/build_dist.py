#!/usr/bin/env python3
"""공개 원본만 조립해 agent_rules_template/bundle을 생성합니다."""

import re
import shutil
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agent_rules_template.scripts.common import (
    BINARY_HASH_POLICY,
    END_MARKER,
    SCHEMA_VERSION,
    START_MARKER,
    TEXT_HASH_POLICY,
    file_record,
    logical_path,
    managed_block_hash,
    write_json,
)
from agent_rules_template.scripts.sync import validate_bundle

RULES_DIR = PROJECT_ROOT / "rules"
GUIDES_DIR = PROJECT_ROOT / "guides"
SKILLS_DIR = PROJECT_ROOT / "skills"
SUBAGENTS_DIR = PROJECT_ROOT / "subagents"

BUNDLE_DIR = PROJECT_ROOT / "agent_rules_template" / "bundle"

CATEGORY_METADATA = {
    "architecture": "🏛️ 도메인 및 아키텍처 규칙",
    "frameworks": "🛠️ 프레임워크 특화 규칙",
    "packaging": "📦 패키징 및 배포 생태계 규칙",
    "styles": "🎨 언어별 코딩 스타일 가이드 (Google Style Guides)",
}
REQUIRED_CORE_FILES = {
    "01-base.md",
    "02-workflow.md",
    "03-integrity.md",
    "04-standards.md",
    "05-docs-maintenance.md",
}
SEMVER_PATTERN = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")


def template_version(root_dir: Path | None = None) -> str:
    """저장소 헌법의 버전을 bundle version으로 사용합니다."""
    root = PROJECT_ROOT if root_dir is None else root_dir
    content = (root / "AGENTS.md").read_text(encoding="utf-8")
    match = re.search(r"\*\*Version\*\*:\s*([^|\n]+)", content)
    if match is None:
        raise ValueError("AGENTS.md에서 '**Version**' 값을 찾을 수 없습니다.")
    version = match.group(1).strip()
    if not SEMVER_PATTERN.fullmatch(version):
        raise ValueError(f"AGENTS.md의 Version이 유효한 SemVer가 아닙니다: {version!r}")
    return version


def validate_source_layout(rules_dir: Path | None = None) -> None:
    """필수 Core 및 배포 카테고리가 build 설정과 일치하는지 검증합니다."""
    source_rules = rules_dir if rules_dir is not None else RULES_DIR
    core_dir = source_rules / "core"
    if not core_dir.is_dir():
        raise ValueError("필수 디렉터리 'rules/core'가 존재하지 않습니다.")

    missing_core = sorted(
        name for name in REQUIRED_CORE_FILES if not (core_dir / name).is_file()
    )
    if missing_core:
        raise ValueError("필수 Core 모듈 누락: " + ", ".join(missing_core))

    actual_categories = {
        path.name for path in source_rules.iterdir()
        if path.is_dir() and path.name != "core" and not path.name.startswith(".")
    }
    configured_categories = set(CATEGORY_METADATA)
    missing_categories = sorted(configured_categories - actual_categories)
    unknown_categories = sorted(actual_categories - configured_categories)
    problems = []
    if missing_categories:
        problems.append("설정된 카테고리 디렉터리 누락: " + ", ".join(missing_categories))
    if unknown_categories:
        problems.append("build 설정에 없는 rule 카테고리: " + ", ".join(unknown_categories))
    if problems:
        raise ValueError("; ".join(problems))


def build_metadata(bundle_dir: Path) -> None:
    """완성된 bundle의 canonical ownership metadata를 작성합니다."""
    managed_files: dict[str, dict[str, str]] = {}
    bundle_paths = sorted(
        bundle_dir.rglob("*"),
        key=lambda path: path.relative_to(bundle_dir).as_posix(),
    )
    for path in bundle_paths:
        relative_path = path.relative_to(bundle_dir)
        if not path.is_file() or relative_path in {Path("AGENTS.md"), Path("metadata.json")}:
            continue
        relative = logical_path(relative_path)
        if relative != relative_path.as_posix():
            raise ValueError(f"NFC가 아닌 bundle 경로: {relative_path}")
        if relative in managed_files:
            raise ValueError(f"NFC-normalized distribution path collision: {relative}")
        managed_files[relative] = file_record(path)
    agents = bundle_dir / "AGENTS.md"
    write_json(bundle_dir / "metadata.json", {
        "schema_version": SCHEMA_VERSION,
        "template_version": template_version(),
        "hash_policy": {"text": TEXT_HASH_POLICY, "binary": BINARY_HASH_POLICY},
        "managed_block": {
            "file": "AGENTS.md",
            "start_marker": START_MARKER,
            "end_marker": END_MARKER,
            "sha256": managed_block_hash(agents),
        },
        "managed_files": managed_files,
    })

def read_frontmatter(path: Path, *, content: str | None = None) -> dict[str, str]:
    """배포 카탈로그에서 사용하는 한 줄짜리 필수 필드를 읽습니다."""
    if content is None:
        content = path.read_text(encoding="utf-8")
    lines = content.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError(f"{path}: YAML Frontmatter 시작 구분자가 없습니다.")
    fields = {}
    for line in lines[1:]:
        if line.rstrip() == "---":
            break
        key, separator, value = line.partition(":")
        if not separator or key not in ("name", "description"):
            continue
        value = value.strip()
        if key in fields:
            raise ValueError(f"{path}: {key} 필드가 중복되었습니다.")
        if value.startswith(("'", '"')):
            if len(value) < 2 or value[-1] != value[0]:
                raise ValueError(f"{path}: {key} 따옴표가 닫히지 않았습니다.")
            value = value[1:-1].strip()
        elif value.startswith(("|", ">", "#")):
            raise ValueError(f"{path}: {key} 필드에는 한 줄 값이 필요합니다.")
        fields[key] = value
    else:
        raise ValueError(f"{path}: YAML Frontmatter 종료 구분자가 없습니다.")
    for key in ("name", "description"):
        if not fields.get(key):
            raise ValueError(f"{path}: {key} 필드가 없거나 비어 있습니다.")
    return fields


def render_agents() -> str:
    """Core 모듈을 순서대로 합치고 공개 규칙과 스킬의 경로를 연결합니다."""
    lines = [
        START_MARKER,
        "",
        "# AGENTS.md - Unified Agent Execution Rules & Governance",
        "",
        "이 `AGENTS.md`에 공통 지침이 포함되어 있습니다. 작업에 필요한 기술별 규칙만 아래 경로에서 추가로 읽습니다.",
        "아래 지침 우선순위에 따라 프로젝트의 구체적인 설정과 `Project Rules`를 공용 기본값보다 우선합니다.",
        "",
        "---",
        ""
    ]

    core_files = sorted((RULES_DIR / "core").glob("*.md"))
    for core_file in core_files:
        text = core_file.read_text(encoding="utf-8").strip()
        # 병합된 형제 문서의 절 링크는 같은 문서 안의 앵커로 바꿉니다.
        for sibling in core_files:
            text = text.replace(f"({sibling.name}#", "(#")
        lines.extend([text, "\n---\n"])

    lines.append("## 📚 기술 스택별 특화 및 온디맨드 규칙 모듈 (Read-on-Demand)")
    lines.append("")
    lines.append("이 문서의 「온디맨드 규칙 활성화 계약」에 따라 아래 경로에서 관련 규칙을 찾습니다. 파일명만으로 판단하기 어려우면 해당 디렉터리의 관련 후보만 확인합니다.")
    lines.append("")

    for category, title in CATEGORY_METADATA.items():
        lines.append(f"- [{title}](rules/{category}/)")

    lines.extend([
        "", "", "## 선택형 공용 스킬 카탈로그", "",
        "사용 조건이 현재 요청과 일치할 때만 해당 SKILL.md를 읽습니다. "
        "이 목록은 프로그램의 네이티브 스킬 또는 서브에이전트 등록을 의미하지 않습니다.",
        "",
    ])
    for skill in sorted(SKILLS_DIR.glob("*/SKILL.md")):
        if skill.parent.name.startswith("."):
            continue
        fields = read_frontmatter(skill)
        lines.append(
            f"- [{fields['name']}](.agents/skills/{skill.parent.name}/SKILL.md): "
            f"{fields['description']}"
        )

    lines.extend([
        "",
        "---",
        "",
        "## Template Managed Content",
        "",
        "- 이 문서에서 `agent-rules-template:managed:start`와 `agent-rules-template:managed:end` 주석 사이가 공통 지침 관리 영역입니다.",
        "- 관리 영역과 설치 도구가 관리하는 파일은 직접 편집하거나 formatter, fixer, code action으로 변경하지 마십시오.",
        "- 프로젝트별 규칙과 예외는 관리 영역 밖의 `Project Rules` 또는 프로젝트에서 직접 관리하는 규칙 파일에 작성합니다.",
        "- 공통 지침과 다른 동작이 필요하면 해당 범위에 더 구체적인 프로젝트 규칙을 적용합니다.",
        "- 파일별 관리 여부는 설치 디렉터리의 `.agent-rules-template.json`에 기록된 `managed_files`로 확인합니다.",
        "",
        END_MARKER,
    ])
    return "\n".join(lines) + "\n"


def copy_assets(bundle: Path) -> None:
    """공개 원본만 복사하고 저장소 내부의 .agents는 배포 대상에서 격리합니다."""
    for category in CATEGORY_METADATA:
        shutil.copytree(RULES_DIR / category, bundle / "rules" / category)
    if GUIDES_DIR.exists():
        shutil.copytree(GUIDES_DIR, bundle / "guides")

    for source, name in ((SKILLS_DIR, "skills"), (SUBAGENTS_DIR, "agents")):
        if not source.exists():
            continue
        target = bundle / ".agents" / name
        target.mkdir(parents=True)
        for item in source.iterdir():
            if item.name.startswith("."):
                continue
            if item.is_dir():
                shutil.copytree(item, target / item.name)
            else:
                shutil.copy2(item, target / item.name)


def _publish(staged: Path, target: Path) -> None:
    """교체에 실패하면 이전 bundle을 복원하고 복원 실패 시 백업을 남깁니다."""
    if not target.exists():
        staged.rename(target)
        return

    # 임시 디렉터리 정리 중에도 복구본이 삭제되지 않도록 밖에 둡니다.
    backup = staged.parent.with_name(staged.parent.name + "-previous")
    target.rename(backup)
    try:
        staged.rename(target)
    except BaseException:
        try:
            backup.rename(target)
        except OSError as error:
            raise RuntimeError(f"기존 bundle 복원 실패. 백업 위치: {backup}") from error
        raise
    try:
        shutil.rmtree(backup)
    except OSError as error:
        print(f"WARNING: 교체 완료 후 이전 bundle 정리 실패: {backup} ({error})", file=sys.stderr)


def build_dist(output_dir: Path | None = None) -> None:
    """대상과 같은 파일시스템에서 bundle을 완성하고 검증한 뒤 교체합니다."""
    validate_source_layout()
    for source in (RULES_DIR, GUIDES_DIR, SKILLS_DIR, SUBAGENTS_DIR):
        for path in source.rglob("*"):
            relative = path.relative_to(source)
            if logical_path(relative) != relative.as_posix():
                raise ValueError(f"NFC가 아닌 source 경로: {path}")

    target = output_dir if output_dir is not None else BUNDLE_DIR
    if target.is_symlink() or (target.exists() and not target.is_dir()):
        raise ValueError(f"bundle 출력 경로가 일반 디렉터리가 아닙니다: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent, prefix=".bundle-") as work:
        staged = Path(work) / "bundle"
        staged.mkdir()
        (staged / "AGENTS.md").write_text(render_agents(), encoding="utf-8")
        copy_assets(staged)
        build_metadata(staged)
        validate_bundle(staged)
        _publish(staged, target)
    print(f"Bundle 생성 완료: {target}")


if __name__ == "__main__":
    build_dist()

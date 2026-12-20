#!/usr/bin/env python3
"""
scripts/build_dist.py
AI 에이전트 및 개발자를 위한 bundle 배포 아티팩트 자동 조립 스크립트.

⚠️ [헌법 가드: 내부 vs 배포 아티팩트 격리]
이 레포지토리 자체의 개발·유지보수 전용 메타 스킬/서브에이전트인 `/.agents/` 디렉터리는 절대 dist/ 에 direct 복사되지 않습니다.
배포 아티팩트는 공용 원본인 `/skills/` 및 `/subagents/` 에서만 읽어 타 프로젝트 호환 구조(`dist/.agents/`)로 패키징됩니다.
"""

import re
import shutil
import sys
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

RULES_DIR = PROJECT_ROOT / "rules"
GUIDES_DIR = PROJECT_ROOT / "guides"
SKILLS_DIR = PROJECT_ROOT / "skills"
SUBAGENTS_DIR = PROJECT_ROOT / "subagents"

BUNDLE_DIR = PROJECT_ROOT / "agent_rules_template" / "bundle"

CATEGORY_METADATA = {
    "architecture": ("🏛️ 도메인 및 아키텍처 규칙", "Architecture & Domain Rules"),
    "frameworks": ("🛠️ 프레임워크 특화 규칙", "Framework Specific Rules"),
    "packaging": ("📦 패키징 및 배포 생태계 규칙", "Packaging & Ecosystem Rules"),
    "styles": ("🎨 언어별 코딩 스타일 가이드 (Google Style Guides)", "Language Style Guides")
}
REQUIRED_CORE_FILES = {
    "01-base.md",
    "02-workflow.md",
    "03-integrity.md",
    "04-standards.md",
    "05-docs-maintenance.md",
}
SEMVER_PATTERN = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")


def template_version() -> str:
    """저장소 헌법의 버전을 bundle version으로 사용합니다."""
    content = (PROJECT_ROOT / "AGENTS.md").read_text(encoding="utf-8")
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
    normalized_paths: set[str] = set()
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
        if relative in normalized_paths:
            raise ValueError(f"NFC-normalized distribution path collision: {relative}")
        normalized_paths.add(relative)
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

def read_frontmatter(path: Path) -> dict[str, str]:
    """배포 카탈로그에서 사용하는 한 줄짜리 필수 필드를 읽습니다."""
    lines = path.read_text(encoding="utf-8").splitlines()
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


def build_dist(output_dir: Path | None = None):
    """단일 canonical bundle을 생성하고 필요하면 지정 경로에 생성합니다."""
    validate_source_layout()
    template_version()
    # metadata만 NFC로 바뀌는 불일치를 기존 bundle 제거 전에 차단합니다.
    for source in (RULES_DIR, GUIDES_DIR, SKILLS_DIR, SUBAGENTS_DIR):
        for path in source.rglob("*"):
            relative = path.relative_to(source)
            if logical_path(relative) != relative.as_posix():
                raise ValueError(f"NFC가 아닌 source 경로: {path}")
    dist_dir = output_dir if output_dir is not None else BUNDLE_DIR
    dist_rules_dir = dist_dir / "rules"
    dist_guides_dir = dist_dir / "guides"
    dist_agents_skills_dir = dist_dir / ".agents" / "skills"
    dist_agents_agents_dir = dist_dir / ".agents" / "agents"

    print("🚀 Starting dist/ bundle assembly...")

    # 1. dist 디렉토리 초기화 (Clean Build)
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    dist_dir.mkdir(parents=True, exist_ok=True)
    dist_rules_dir.mkdir(parents=True, exist_ok=True)

    # 2. dist/AGENTS.md 헤더 생성
    agents_md_content = [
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

    # 3. rules/core/* 마크다운 파일 동적 수집 및 병합 (01-, 02- 숫자 접두사 순서 보장)
    core_dir = RULES_DIR / "core"
    if core_dir.exists():
        ordered_core_files = sorted(core_dir.glob("*.md"))
        for core_file in ordered_core_files:
            print(f"  + Merging core module: {core_file.name}")
            file_text = core_file.read_text(encoding="utf-8").strip()
            # rules/core/ 에 작성된 상위 카테고리 마크다운 상대 경로 정제 (../architecture/ -> rules/architecture/)
            file_text = file_text.replace("../architecture/", "rules/architecture/")
            # 통합 AGENTS.md 안에서는 Core 형제 문서의 section 링크를 동일 문서 anchor로 변환
            for sibling_core_file in ordered_core_files:
                file_text = file_text.replace(f"({sibling_core_file.name}#", "(#")
            agents_md_content.append(file_text)
            agents_md_content.append("\n---\n")
    else:
        print("  ⚠️ Warning: rules/core directory not found!")

    # 4. On-Demand 기술 스택 링킹 섹션 동적 생성
    agents_md_content.append("## 📚 기술 스택별 특화 및 온디맨드 규칙 모듈 (Read-on-Demand)")
    agents_md_content.append("")
    agents_md_content.append("이 문서의 「온디맨드 규칙 활성화 계약」에 따라 아래 경로에서 관련 규칙을 찾습니다. 파일명만으로 판단하기 어려우면 해당 디렉터리의 관련 후보만 확인합니다.")
    agents_md_content.append("")

    for cat_name, (cat_title_kr, _) in CATEGORY_METADATA.items():
        cat_dir = RULES_DIR / cat_name
        if not cat_dir.exists():
            continue

        agents_md_content.append(f"- [{cat_title_kr}](rules/{cat_name}/)")

    agents_md_content.append("")

    agents_md_content.extend([
        "", "## 선택형 공용 스킬 카탈로그", "",
        "사용 조건이 현재 요청과 일치할 때만 해당 SKILL.md를 읽습니다. "
        "이 목록은 프로그램의 네이티브 스킬 또는 서브에이전트 등록을 의미하지 않습니다.",
        "",
    ])
    for skill in sorted(SKILLS_DIR.glob("*/SKILL.md")):
        if skill.parent.name.startswith("."):
            continue
        fields = read_frontmatter(skill)
        agents_md_content.append(
            f"- [{fields['name']}](.agents/skills/{skill.parent.name}/SKILL.md): "
            f"{fields['description']}"
        )

    # 5. dist/AGENTS.md 저장
    final_agents_md_path = dist_dir / "AGENTS.md"
    agents_md_content.extend([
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
    final_agents_md_path.write_text("\n".join(agents_md_content).strip() + "\n", encoding="utf-8")
    print(f"✅ Generated: {final_agents_md_path}")

    # 6. rules/architecture, packaging, styles 디렉토리를 dist/rules/ 아래로 복사
    for cat_name in CATEGORY_METADATA.keys():
        src_cat = RULES_DIR / cat_name
        dest_cat = dist_rules_dir / cat_name
        if src_cat.exists():
            shutil.copytree(src_cat, dest_cat)
            print(f"  + Copied category module: {cat_name} -> dist/rules/{cat_name}")

    # 7. 비규범적 설계 참고 자료를 dist/guides/로 1:1 복사합니다.
    # 이 파일들은 dist/AGENTS.md에 병합하지 않으며, 필요할 때만 선택적으로 참조합니다.
    if GUIDES_DIR.exists():
        shutil.copytree(GUIDES_DIR, dist_guides_dir)
        print("  + Copied optional guides -> dist/guides")

    # 8. 공용 배포용 원본(skills/, subagents/)을 타 프로젝트 배포용 구조(dist/.agents/skills/, dist/.agents/agents/)로 패키징
    # (주의: 이 프로젝트 자체의 내부 전용 메타 디렉터리 PROJECT_ROOT/.agents 는 절대 가져오지 않음)
    if SKILLS_DIR.exists():
        dist_agents_skills_dir.mkdir(parents=True, exist_ok=True)
        for item in SKILLS_DIR.iterdir():
            if item.name.startswith("."):
                continue
            dest_item_agents = dist_agents_skills_dir / item.name
            if item.is_dir():
                shutil.copytree(item, dest_item_agents)
                print(f"  + Packaged public skill: {item.name} -> dist/.agents/skills/{item.name}")
            else:
                shutil.copy2(item, dest_item_agents)
                print(f"  + Packaged public skill file: {item.name} -> dist/.agents/skills/{item.name}")

    if SUBAGENTS_DIR.exists():
        dist_agents_agents_dir.mkdir(parents=True, exist_ok=True)
        for item in SUBAGENTS_DIR.iterdir():
            if item.name.startswith("."):
                continue
            dest_item = dist_agents_agents_dir / item.name
            if item.is_dir():
                shutil.copytree(item, dest_item)
            else:
                shutil.copy2(item, dest_item)
            print(f"  + Packaged public subagent: {item.name} -> dist/.agents/agents/{item.name}")

    build_metadata(dist_dir)
    print(f"✅ Generated: {dist_dir / 'metadata.json'}")
    print("🎉 dist/ bundle assembly completed successfully!")

if __name__ == "__main__":
    build_dist()

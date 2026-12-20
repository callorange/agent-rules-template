"""번들 metadata만 사용해 소비 프로젝트를 안전하게 동기화합니다."""

from __future__ import annotations

import argparse
from contextlib import ExitStack, contextmanager
import io
import json
import os
import re
import shutil
import sys
import tempfile
import uuid
from pathlib import Path
from typing import Any, Iterator

from .common import (
    BINARY_HASH_POLICY,
    END_MARKER,
    SCHEMA_VERSION,
    START_MARKER,
    TEXT_HASH_POLICY,
    file_record,
    logical_path,
    managed_block,
    managed_block_hash,
    safe_relative,
)

LOCAL_METADATA = ".agent-rules-template.json"
PROJECT_RULES_HEADING = "# Project Rules"
PROJECT_RULES_GUIDANCE = (
    "이 섹션의 규칙은 이 프로젝트에만 적용합니다.\n"
    "같은 적용 범위에서 위 Template Managed Content의 일반 규칙과 충돌하면 "
    "이 섹션의 더 구체적인 규칙을 우선합니다."
)
PROJECT_RULES_GUIDANCE_ADDED = "project_rules_guidance_added"
IS_WINDOWS = os.name == "nt"

PROTECTED_DIRS = frozenset({
    Path("."),
    Path("rules"),
    Path("rules/core"),
    Path("rules/architecture"),
    Path("rules/frameworks"),
    Path("rules/packaging"),
    Path("rules/styles"),
    Path("guides"),
    Path(".agents"),
    Path(".agents/skills"),
    Path(".agents/agents"),
})


@contextmanager
def _staged_writes(
    project: Path, writes: dict[Path, bytes], deletes: list[Path]
) -> Iterator[dict[Path, Path]]:
    """POSIX는 private staging을, Windows는 대상 부모 ACL 상속을 유지합니다."""
    targets = list(dict.fromkeys([*writes, *deletes]))
    if not IS_WINDOWS:
        with tempfile.TemporaryDirectory(
            prefix=".agent-rules-stage-", dir=project
        ) as temporary:
            staging = Path(temporary)
            staged = {path: staging / str(index) for index, path in enumerate(targets)}
            for path, data in writes.items():
                staged[path].write_bytes(data)
            yield staged
        return

    directories: dict[Path, Path] = {}
    try:
        staged = {}
        for index, path in enumerate(targets):
            staging = directories.get(path.parent)
            if staging is None:
                staging = path.parent / f".agent-rules-stage-{uuid.uuid4().hex}"
                staging.mkdir()
                directories[path.parent] = staging
            staged[path] = staging / str(index)
        for path, data in writes.items():
            staged[path].write_bytes(data)
        yield staged
    finally:
        for staging in directories.values():
            if staging.exists():
                shutil.rmtree(staging)


def load_json(path: Path) -> dict[str, Any]:
    """읽기 실패·잘못된 JSON을 sync 계약 오류로 보고합니다."""
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"metadata를 읽을 수 없습니다: {path}") from error
    if not isinstance(value, dict):
        raise ValueError("metadata는 JSON object여야 합니다")
    return value


def inside(root: Path, relative: str) -> Path:
    """번들 참조가 root 밖으로 resolve되면 거부합니다."""
    path = (root / safe_relative(relative)).resolve()
    if path.parent != root.resolve() and root.resolve() not in path.parents:
        raise ValueError(f"프로젝트 밖 경로는 허용되지 않습니다: {relative}")
    return path


def local_target(root: Path, relative: str) -> Path:
    """각 경로 요소의 NFC logical key를 유일한 실제 이름에 대응시킵니다."""
    current = root
    for part in safe_relative(relative).parts:
        if current.exists() and not current.is_dir():
            raise ValueError(f"부모 경로가 directory가 아닙니다: {relative}")
        matches = (
            [p for p in current.iterdir() if logical_path(Path(p.name)) == part]
            if current.is_dir()
            else []
        )
        if len(matches) > 1:
            raise ValueError(f"NFC logical path collision: {relative}")
        current = matches[0] if matches else current / part
        if current.is_symlink() or current.resolve() != current.absolute():
            raise ValueError(f"링크 경로는 허용되지 않습니다: {relative}")
        if root.resolve() not in current.resolve().parents:
            raise ValueError(f"프로젝트 밖 경로: {relative}")
    return current


def validate_baseline(local: dict[str, Any]) -> None:
    """불완전한 baseline을 새 설치로 오인하지 않도록 거부합니다."""
    required = {
        "schema_version",
        "installed_version",
        "hash_policy",
        "managed_block",
        "managed_files",
    }
    if (
        not required <= local.keys()
        or type(local["schema_version"]) is not int
        or local["schema_version"] != SCHEMA_VERSION
    ):
        raise ValueError("불완전하거나 지원하지 않는 local metadata입니다")
    if (
        not isinstance(local["installed_version"], str)
        or not local["installed_version"].strip()
    ):
        raise ValueError("installed version이 없습니다")
    if local["hash_policy"] != {"text": TEXT_HASH_POLICY, "binary": BINARY_HASH_POLICY}:
        raise ValueError("지원하지 않는 local hash policy입니다")
    if (
        PROJECT_RULES_GUIDANCE_ADDED in local
        and type(local[PROJECT_RULES_GUIDANCE_ADDED]) is not bool
    ):
        raise ValueError("Project Rules 안내 상태가 올바르지 않습니다")
    block = local["managed_block"]
    if not isinstance(block, dict) or not valid_hash(block.get("sha256")):
        raise ValueError("managed block baseline이 손상되었습니다")
    validate_records(local["managed_files"])


def valid_hash(value: Any) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def validate_records(files: Any) -> None:
    """파일 baseline 형식과 제어 파일·부모 자식 경로 중첩을 검사합니다."""
    if not isinstance(files, dict):
        raise ValueError("managed_files는 object여야 합니다")
    paths = set()
    for raw, record in files.items():
        path = safe_relative(raw)
        if (
            raw in {"AGENTS.md", "metadata.json", LOCAL_METADATA}
            or not isinstance(record, dict)
            or record.get("type") not in {"text", "binary"}
            or not valid_hash(record.get("sha256"))
        ):
            raise ValueError(f"managed file baseline이 손상되었습니다: {raw}")
        paths.add(path)
    if any(parent in paths for path in paths for parent in path.parents):
        raise ValueError("managed file 경로가 중첩됩니다")


def validate_bundle(bundle: Path) -> dict[str, Any]:
    """실제 NFC 파일 집합과 metadata의 버전·hash 계약을 검증합니다."""
    metadata = load_json(bundle / "metadata.json")
    required = {
        "schema_version",
        "template_version",
        "hash_policy",
        "managed_block",
        "managed_files",
    }
    if (
        not required <= metadata.keys()
        or not isinstance(metadata["template_version"], str)
        or not metadata["template_version"]
    ):
        raise ValueError("필수 bundle metadata가 누락되었습니다")
    if (
        type(metadata["schema_version"]) is not int
        or metadata["schema_version"] != SCHEMA_VERSION
        or metadata["hash_policy"]
        != {"text": TEXT_HASH_POLICY, "binary": BINARY_HASH_POLICY}
    ):
        raise ValueError("지원하지 않는 metadata schema 또는 hash policy입니다")
    block = metadata["managed_block"]
    if (
        not isinstance(block, dict)
        or block.get("file") != "AGENTS.md"
        or block.get("start_marker") != START_MARKER
        or block.get("end_marker") != END_MARKER
    ):
        raise ValueError("managed block metadata가 올바르지 않습니다")
    agents = bundle / "AGENTS.md"
    if not agents.is_file() or managed_block_hash(agents) != block.get("sha256"):
        raise ValueError("bundle AGENTS.md hash가 metadata와 다릅니다")
    files = metadata["managed_files"]
    validate_records(files)
    actual = set()
    for path in bundle.rglob("*"):
        relative = path.relative_to(bundle)
        if path.is_symlink() or logical_path(relative) != relative.as_posix():
            raise ValueError(f"NFC가 아니거나 링크인 bundle 경로: {relative}")
        if path.is_file() and relative.as_posix() not in {"AGENTS.md", "metadata.json"}:
            actual.add(relative.as_posix())
    if actual != set(files):
        raise ValueError("실제 bundle 파일 목록과 metadata가 다릅니다")
    if not isinstance(files, dict):
        raise ValueError("managed_files는 object여야 합니다")
    seen: set[str] = set()
    for raw, expected in files.items():
        relative = safe_relative(raw)
        normalized = logical_path(relative)
        if (
            normalized in seen
            or normalized != raw
            or not isinstance(expected, dict)
            or expected.get("type") not in {"text", "binary"}
        ):
            raise ValueError(f"유효하지 않은 managed 경로: {raw}")
        seen.add(normalized)
        source = inside(bundle, raw)
        if not source.is_file() or file_record(source) != expected:
            raise ValueError(f"bundle managed file hash가 다릅니다: {raw}")
    return metadata


def local_modifications(
    project: Path, local: dict[str, Any], replace: bool = False
) -> list[str]:
    """Actual과 baseline을 비교하며 명시적 AGENTS 교체만 비교에서 제외합니다."""
    changes: list[str] = []
    block = local.get("managed_block", {})
    agents = local_target(project, "AGENTS.md")
    if (
        not replace
        and block
        and (not agents.is_file() or managed_block_hash(agents) != block.get("sha256"))
    ):
        changes.append("AGENTS.md managed block")
    for raw, expected in local.get("managed_files", {}).items():
        target = local_target(project, raw)
        if not target.is_file() or file_record(target).get("sha256") != expected.get(
            "sha256"
        ):
            changes.append(raw)
    return changes


def project_rules_skeleton(eol: str = "\n") -> str:
    """Project-owned 안내를 포함한 새 Project Rules 골격을 만듭니다."""
    return (
        PROJECT_RULES_HEADING
        + eol
        + eol
        + PROJECT_RULES_GUIDANCE.replace("\n", eol)
        + eol
    )


def add_project_rules_guidance(current: str) -> str:
    """기존 Project Rules에 안내가 없을 때만 현재 줄바꿈으로 추가합니다."""
    if PROJECT_RULES_GUIDANCE in current.replace("\r\n", "\n"):
        return current
    eol = "\r\n" if "\r\n" in current else "\n"
    heading = re.search(r"(?m)^# Project Rules(?:\r?\n|$)", current)
    guidance = PROJECT_RULES_GUIDANCE.replace("\n", eol)
    if heading:
        return current[: heading.end()] + eol + guidance + eol + eol + current[heading.end() :]
    separator = "" if not current or current.endswith(("\n", "\r")) else eol
    return current + separator + eol + project_rules_skeleton(eol)


def render_agents(
    template: Path, existing: Path | None, replace: bool, add_guidance: bool
) -> str:
    """Project-owned 영역의 줄바꿈을 보존하며 managed block을 갱신합니다."""
    block = managed_block(template.read_text(encoding="utf-8-sig"))
    if existing is None or replace:
        return block + "\n\n" + project_rules_skeleton()
    with existing.open(encoding="utf-8", newline="") as stream:
        current = stream.read()
    if START_MARKER in current or END_MARKER in current:
        rendered = current.replace(managed_block(current), block)
        return add_project_rules_guidance(rendered) if add_guidance else rendered
    notice = "<!--\n기존 AGENTS.md의 내용을 보존하여 아래에 이동했습니다.\nTemplate managed rules와 의미가 중복될 수 있으므로 필요하면 LLM으로 정리하십시오.\n-->"
    return (
        block
        + "\n\n"
        + project_rules_skeleton()
        + "\n"
        + notice
        + "\n\n"
        + current
    )


def find_orphan_directories(
    old_files: set[str], new_files: set[str]
) -> list[Path]:
    """이전 버전에는 있었지만 새 템플릿의 managed_files에는 더 이상 파일이 없는 디렉터리를 찾습니다."""
    removed_files = old_files - new_files
    new_paths = [Path(f) for f in new_files]
    candidates: set[Path] = set()

    for raw in removed_files:
        parent = Path(raw).parent
        topmost_orphan = None
        while parent != Path(".") and parent not in PROTECTED_DIRS:
            if not any(np == parent or parent in np.parents for np in new_paths):
                topmost_orphan = parent
            parent = parent.parent
        if topmost_orphan is not None:
            candidates.add(topmost_orphan)

    filtered = [
        p
        for p in candidates
        if not any(other != p and other in p.parents for other in candidates)
    ]
    return sorted(filtered, key=lambda p: p.as_posix())


def preflight(
    project: Path,
    bundle: Path,
    metadata: dict[str, Any],
    local: dict[str, Any],
    force: bool,
    replace: bool = False,
    kept_files: set[str] | None = None,
    cleaned_files: set[str] | None = None,
) -> None:
    """쓰기 전에 타입·소유권·경로 충돌과 managed 수정 여부를 검사합니다."""
    if local and (
        local.get("schema_version") != SCHEMA_VERSION
        or local.get("hash_policy") != metadata["hash_policy"]
    ):
        raise ValueError("지원하지 않는 local metadata입니다")
    old, new = set(local.get("managed_files", {})), set(metadata["managed_files"])
    targets = [
        local_target(project, raw) for raw in old | new | {"AGENTS.md", LOCAL_METADATA}
    ]
    if len(set(targets)) != len(targets):
        raise ValueError("동일한 실제 대상 경로가 중복됩니다")
    for target in targets:
        if target.exists() and not target.is_file():
            raise ValueError(f"대상 경로가 file이 아닙니다: {target}")
    changes = local_modifications(project, local, replace) if local else []
    if kept_files:
        changes = [c for c in changes if c not in kept_files]
    if cleaned_files:
        changes = [c for c in changes if c not in cleaned_files]
    if changes and not force:
        raise ValueError(
            "Local modifications detected; no files changed:\n- " + "\n- ".join(changes)
        )
    old, new = set(local.get("managed_files", {})), set(metadata["managed_files"])
    ownership_conflicts: list[str] = []
    for raw in sorted(new):
        target = local_target(project, raw)
        if raw not in old and target.exists():
            if file_record(target) != metadata["managed_files"][raw]:
                ownership_conflicts.append(raw)
        parent = target.parent
        while parent != project:
            if parent.exists() and not parent.is_dir():
                raise ValueError(f"부모 경로가 directory가 아닙니다: {raw}")
            parent = parent.parent
    if ownership_conflicts:
        raise ValueError(
            "Project-owned 파일과 충돌합니다:\n- "
            + "\n- ".join(ownership_conflicts)
        )
    for raw in old - new:
        target = local_target(project, raw)
        if target.exists() and target.is_dir():
            raise ValueError(f"managed file 경로가 directory입니다: {raw}")


def sync(
    project: Path,
    bundle: Path,
    force: bool = False,
    replace: bool = False,
    clean_orphans: bool | None = None,
) -> None:
    """검증된 bundle을 적용하고 성공한 결과만 새 baseline으로 기록합니다."""
    metadata = validate_bundle(bundle)
    project = project.resolve()
    project.mkdir(parents=True, exist_ok=True)
    local_path = local_target(project, LOCAL_METADATA)
    local = load_json(local_path) if local_path.exists() else {}
    if local_path.exists():
        validate_baseline(local)
    elif local_target(project, "AGENTS.md").is_file():
        current = local_target(project, "AGENTS.md").read_text(encoding="utf-8-sig")
        if START_MARKER in current or END_MARKER in current:
            raise ValueError("기존 managed 설치의 local metadata가 없습니다")

    old, new = set(local.get("managed_files", {})), set(metadata["managed_files"])
    orphan_dirs = find_orphan_directories(old, new)
    existing_orphans = [
        d for d in orphan_dirs if local_target(project, d.as_posix()).is_dir()
    ]

    dirs_to_clean: list[Path] = []
    dirs_to_keep: list[Path] = []
    approved_clean_files: set[str] = set()

    for d in existing_orphans:
        target_dir = local_target(project, d.as_posix())
        should_clean = clean_orphans
        if should_clean is None:
            if sys.stdin.isatty():
                disk_files = [p for p in target_dir.rglob("*") if p.is_file()]
                user_files = [
                    p
                    for p in disk_files
                    if logical_path(p.relative_to(project)) not in old
                ]
                mod_files = [
                    raw
                    for raw in old
                    if (Path(raw) == d or d in Path(raw).parents)
                    and local_target(project, raw).is_file()
                    and file_record(local_target(project, raw)).get("sha256")
                    != local.get("managed_files", {}).get(raw, {}).get("sha256")
                ]
                print(
                    f"\n[?] 이전 템플릿의 디렉터리 '{d.as_posix()}'가 이번 릴리스에서 제외되었습니다.",
                    file=sys.stderr,
                )
                print(
                    "    • 삭제 (y): 해당 폴더와 내부 파일을 디스크에서 정리합니다.",
                    file=sys.stderr,
                )
                print(
                    "    • 유지 (n): 파일을 삭제하지 않고 '프로젝트 소유(Project-owned)' 자산으로 보존합니다.",
                    file=sys.stderr,
                )
                if user_files:
                    print(
                        f"    ⚠️ 주의: 폴더 내부에 사용자가 추가한 파일 {len(user_files)}개가 포함되어 있습니다.",
                        file=sys.stderr,
                    )
                if mod_files:
                    print(
                        f"    ⚠️ 주의: 로컬에서 수정된 파일 {len(mod_files)}개가 포함되어 있습니다.",
                        file=sys.stderr,
                    )
                ans = input("해당 디렉터리를 삭제하시겠습니까? [y/N]: ").strip().lower()
                should_clean = ans in {"y", "yes"}
            else:
                should_clean = False

        if should_clean:
            dirs_to_clean.append(d)
            approved_clean_files.update(
                raw for raw in old if Path(raw) == d or d in Path(raw).parents
            )
        else:
            dirs_to_keep.append(d)

    kept_files = {
        raw
        for raw in old
        if any(Path(raw) == kd or kd in Path(raw).parents for kd in dirs_to_keep)
    }

    preflight(
        project,
        bundle,
        metadata,
        local,
        force,
        replace,
        kept_files=kept_files,
        cleaned_files=approved_clean_files,
    )
    agents = local_target(project, "AGENTS.md")
    if replace and agents.exists():
        print(
            "WARNING:\nAGENTS.md will be replaced.\nExisting Project Rules will be removed.",
            file=sys.stderr,
        )
    rendered = render_agents(
        bundle / "AGENTS.md",
        agents if agents.exists() else None,
        replace,
        not local.get(PROJECT_RULES_GUIDANCE_ADDED, False),
    )
    writes = {agents: rendered.encode("utf-8")}
    writes.update(
        {local_target(project, raw): inside(bundle, raw).read_bytes() for raw in new}
    )
    cleaned_orphan_files = {
        raw
        for raw in (old - new)
        if any(Path(raw) == cd or cd in Path(raw).parents for cd in dirs_to_clean)
    }
    deletes = [
        local_target(project, raw)
        for raw in (old - new)
        if raw not in kept_files and raw not in cleaned_orphan_files
    ]
    dir_deletes = [local_target(project, d.as_posix()) for d in dirs_to_clean]
    baseline = {
        "schema_version": SCHEMA_VERSION,
        "installed_version": metadata["template_version"],
        "hash_policy": metadata["hash_policy"],
        "managed_block": {"sha256": metadata["managed_block"]["sha256"]},
        "managed_files": metadata["managed_files"],
        PROJECT_RULES_GUIDANCE_ADDED: True,
    }
    writes[local_path] = (
        json.dumps(baseline, ensure_ascii=False, indent=2) + "\n"
    ).encode("utf-8")
    apply_changes(project, writes, deletes, metadata, dir_deletes=dir_deletes)


def apply_changes(
    project: Path,
    writes: dict[Path, bytes],
    deletes: list[Path],
    metadata: dict[str, Any],
    dir_deletes: list[Path] | None = None,
) -> None:
    """변경을 원자적으로 적용한 뒤 고아 디렉터리를 best-effort로 정리합니다."""
    originals = {
        path: path.read_bytes() if path.exists() else None
        for path in [*writes, *deletes]
    }
    changed = []
    created = []
    staged_orphans: list[tuple[Path, Path]] = []
    try:
        if dir_deletes:
            for d in dir_deletes:
                if d.is_dir():
                    staged_d = d.parent / f".agent-rules-orphan-{d.name}-{uuid.uuid4().hex}"
                    d.rename(staged_d)
                    staged_orphans.append((d, staged_d))

        for path in writes:
            missing = []
            parent = path.parent
            while not parent.exists():
                missing.append(parent)
                parent = parent.parent
            for directory in reversed(missing):
                directory.mkdir()
                created.append(directory)

        with _staged_writes(project, writes, deletes) as staged:
            try:
                for path in deletes:
                    if path.exists():
                        path.unlink()
                        changed.append(path)
                for path in writes:
                    local_target(project, logical_path(path.relative_to(project)))
                    # baseline은 결과 검증 이후 마지막으로 교체합니다.
                    if path == local_target(project, LOCAL_METADATA):
                        if managed_block_hash(
                            local_target(project, "AGENTS.md")
                        ) != metadata["managed_block"]["sha256"] or any(
                            file_record(local_target(project, raw)) != record
                            for raw, record in metadata["managed_files"].items()
                        ):
                            raise RuntimeError("설치 결과 검증에 실패했습니다")
                    os.replace(staged[path], path)
                    changed.append(path)
            except BaseException:
                for path in reversed(changed):
                    if originals[path] is None:
                        path.unlink(missing_ok=True)
                    else:
                        backup = staged[path].parent / "restore"
                        backup.write_bytes(originals[path])
                        os.replace(backup, path)
                for original_d, staged_d in reversed(staged_orphans):
                    if staged_d.exists() and not original_d.exists():
                        staged_d.rename(original_d)
                raise

    except BaseException:
        for original_d, staged_d in reversed(staged_orphans):
            if staged_d.exists() and not original_d.exists():
                staged_d.rename(original_d)
        for directory in reversed(created):
            if directory.exists():
                directory.rmdir()
        raise

    # 트랜잭션이 성공적으로 커밋된 이후, staged orphan 디렉터리를 물리 삭제합니다.
    # 이 단계의 실패는 이미 완료된 동기화 트랜잭션을 롤백하지 않고 잔여 임시 경로를 경고로 안내합니다.
    for original_d, staged_d in staged_orphans:
        if staged_d.is_dir():
            try:
                shutil.rmtree(staged_d)
            except OSError as error:
                print(
                    f"\nWARNING:\n템플릿 동기화는 정상 완료되었지만 삭제 승인된 고아 디렉터리의 물리 정리를 완료하지 못했습니다.\n"
                    f"남은 임시 경로: {staged_d}\n"
                    f"원인: {error}",
                    file=sys.stderr,
                )


def uninstall_project(project: Path, *, check_only: bool = False) -> None:
    """baseline과 일치하는 자산만 제거하고 수정·추가 파일은 보존합니다."""
    project = project.resolve()
    baseline_path = local_target(project, LOCAL_METADATA)
    if not baseline_path.exists():
        agents = local_target(project, "AGENTS.md")
        if agents.exists():
            text = agents.read_text(encoding="utf-8-sig")
            if START_MARKER in text or END_MARKER in text:
                raise ValueError("설치 metadata 없이 managed marker가 남아 있습니다")
        if not check_only:
            print(f"제거할 설치 기록이 없습니다: {project}")
        return
    baseline = load_json(baseline_path)
    validate_baseline(baseline)
    writes = {}
    deletes = []
    preserved = []
    for raw, record in baseline["managed_files"].items():
        path = local_target(project, raw)
        if path.exists():
            if file_record(path) == record:
                deletes.append(path)
            else:
                preserved.append(path)
    agents = local_target(project, "AGENTS.md")
    if agents.exists():
        data = agents.read_bytes()
        text = data.decode("utf-8")
        if START_MARKER in text or END_MARKER in text:
            block = managed_block(text)
            if managed_block_hash(agents) == baseline["managed_block"]["sha256"]:
                remainder = text.replace(block, "", 1)
                if remainder.lstrip("\ufeff").strip() in {
                    "", project_rules_skeleton().strip()
                }:
                    deletes.append(agents)
                else:
                    writes[agents] = remainder.encode("utf-8")
            else:
                preserved.append(agents)
        else:
            preserved.append(agents)
    deletes.append(baseline_path)
    if check_only:
        return
    apply_changes(project, writes, deletes, {})
    directories = {parent for path in deletes for parent in path.parents
                   if parent != project and project in parent.parents}
    for directory in sorted(directories, key=lambda p: len(p.parts), reverse=True):
        if directory.is_dir() and not any(directory.iterdir()):
            directory.rmdir()
    for path in preserved:
        print(f"수정된 파일을 보존했습니다: {path}")
    print(f"Template 설치를 제거했습니다: {project}. 사용자 추가 파일은 보존됩니다.")


def main(argv: list[str] | None = None) -> int:
    """설치가 끝난 뒤에도 출력 인코딩 때문에 CLI가 실패하지 않도록 합니다."""
    with ExitStack() as stack:
        for stream in (sys.stdout, sys.stderr):
            # surrogateescape도 코드 페이지 밖의 일반 유니코드 문자는 처리하지 못한다.
            if isinstance(stream, io.TextIOWrapper) and stream.errors in (
                "strict", "surrogateescape", "surrogatepass"
            ):
                stack.callback(stream.reconfigure, errors=stream.errors)
                stream.reconfigure(errors="backslashreplace")
        return _run_cli(argv)


def _run_cli(argv: list[str] | None) -> int:
    parser = argparse.ArgumentParser(
        description="프로젝트 또는 전역에 공용 규칙을 설치·업데이트하거나 제거합니다.",
        epilog="예: agent-rules | agent-rules -g | agent-rules --uninstall -g",
    )
    basic = parser.add_argument_group("설치 범위와 동작")
    scope = basic.add_mutually_exclusive_group()
    scope.add_argument("-p", "--project", type=Path, help="대상 프로젝트 (기본: 현재 디렉터리)")
    scope.add_argument("-g", "--global", dest="global_install", action="store_true",
                       help="전역 범위 선택 (기본: 프로젝트, 제거에도 적용)")
    basic.add_argument("-a", "--agent", action="append",
                       choices=("codex", "claude-code", "antigravity"),
                       help="전역 대상 프로그램 (생략: 모두, 반복 지정 가능)")
    basic.add_argument("--uninstall", action="store_true",
                       help="선택 범위의 설치 제거. -g -a 지정 시 해당 연결만 해제")
    basic.add_argument("-f", "--force", action="store_true",
                       help="설치·업데이트 시 수정된 관리 영역 복원")
    advanced = parser.add_argument_group("고급 옵션")
    advanced.add_argument("--bundle", type=Path, help="설치 원본 bundle 경로")
    advanced.add_argument("--replace", action="store_true",
                         help="프로젝트 AGENTS.md 재생성 (Project Rules도 삭제)")
    orphan_group = advanced.add_mutually_exclusive_group()
    orphan_group.add_argument(
        "--clean-orphans",
        dest="clean_orphans",
        action="store_true",
        default=None,
        help="업데이트에서 제외된 이전 디렉터리와 내부 사용자 파일 삭제 (기본: 보존)",
    )
    orphan_group.add_argument(
        "--keep-orphans",
        dest="clean_orphans",
        action="store_false",
        default=None,
        help=argparse.SUPPRESS,
    )
    parser.add_argument(
        "-y",
        "--yes",
        action="store_true",
        help=argparse.SUPPRESS,
    )
    args = parser.parse_args(argv)
    if args.agent and not args.global_install:
        parser.error("--agent는 --global에서만 사용할 수 있습니다")
    if args.global_install and args.replace:
        parser.error("--replace는 전역 모드에서 사용할 수 없습니다")
    if args.uninstall and (
        args.force or args.replace or args.clean_orphans is not None or args.yes or args.bundle
    ):
        parser.error("--uninstall에 복원·정리 옵션을 함께 사용할 수 없습니다")
    args.bundle = args.bundle or Path(__file__).resolve().parents[1] / "bundle"
    clean_orphans = args.clean_orphans if args.clean_orphans is not None else args.yes
    if args.yes:
        print("WARNING: --yes는 호환 옵션입니다. 삭제 의사는 --clean-orphans로 지정하십시오.",
              file=sys.stderr)
    try:
        if args.global_install:
            from .global_install import install_global

            install_global(args.bundle, args.agent, uninstall=args.uninstall,
                           force=args.force, clean_orphans=clean_orphans)
            return 0
        args.project = args.project or Path.cwd()
        if args.uninstall:
            uninstall_project(args.project)
            return 0
        sync(
            args.project,
            args.bundle,
            force=args.force,
            replace=args.replace,
            clean_orphans=clean_orphans,
        )
    except (OSError, ValueError, RuntimeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"Synchronized agent rules into {args.project.resolve()}")
    return 0

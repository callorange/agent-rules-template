"""공용 bundle과 도구별 전역 지침 연결을 별도로 관리합니다."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys

from .common import END_MARKER as END, START_MARKER as START, sha256_bytes
from .sync import _staged_writes, load_json, sync, uninstall_project

AGENTS = ("codex", "claude-code", "antigravity")
STATE = ".global-connections.json"


def _check_path(path: Path) -> None:
    """개인 설정의 링크 대상을 의도치 않게 수정하지 않습니다."""
    if path.resolve() != path.absolute():
        raise ValueError(f"전역 연결의 링크·우회 경로는 지원하지 않습니다: {path}")
    for item in (path, *path.parents):
        if item.is_symlink() or (
            hasattr(item, "is_junction") and item.is_junction()
        ):
            raise ValueError(f"전역 연결의 링크 경로는 지원하지 않습니다: {item}")
    if path.exists() and not path.is_file():
        raise ValueError(f"파일 경로가 아닙니다: {path}")


def _targets(home: Path) -> dict[str, Path]:
    def config(variable: str, default: Path) -> Path:
        value = os.environ.get(variable)
        path = Path(value).expanduser() if value else default
        if not path.is_absolute():
            raise ValueError(f"{variable}는 절대경로여야 합니다")
        return path

    return {
        "codex": config("CODEX_HOME", home / ".codex") / "AGENTS.md",
        "claude-code": config("CLAUDE_CONFIG_DIR", home / ".claude") / "CLAUDE.md",
        "antigravity": home / ".gemini" / "GEMINI.md",
    }


def _span(text: str) -> tuple[int, int] | None:
    if START not in text and END not in text:
        return None
    if text.count(START) != 1 or text.count(END) != 1:
        raise ValueError("전역 marker가 정확히 하나씩 있어야 합니다")
    start, end = text.index(START), text.index(END)
    if end < start:
        raise ValueError("전역 marker 순서가 올바르지 않습니다")
    return start, end + len(END)


def _block(root: Path) -> str:
    # 경로는 문서 데이터로 기록하며 셸 명령이나 도구별 import 문법으로 실행하지 않습니다.
    location = json.dumps((root / "AGENTS.md").as_posix(), ensure_ascii=False)
    return "\n".join((
        START,
        "## 개인 공용 하네스 연결",
        "현재 작업 프로젝트에 .agent-rules-template.json과 Template managed AGENTS.md가 "
        "함께 있으면 프로젝트 설치본을 사용하고 이 전역 설치본은 중복 적용하지 않습니다.",
        f"그 외에는 작업 시작 시 다음 JSON 문자열이 나타내는 파일을 읽습니다: {location}",
        "해당 AGENTS.md의 rules/, guides/, .agents/ 참조는 그 파일의 부모 디렉터리를 "
        "기준으로 해석합니다. 프로젝트 문서 탐색과 검증 명령은 현재 작업 프로젝트가 기준입니다.",
        "프로젝트의 구체적인 지침과 설정을 우선합니다. 명시적인 개인 예외는 프로젝트 지침과 "
        "충돌하지 않는 범위에서 공용 기본값보다 우선합니다. "
        "플랫폼·시스템 제약과 사용자의 직접 지시 우선순위는 유지합니다.",
        "스킬 카탈로그의 사용 조건에 맞는 .agents/skills/의 SKILL.md만 읽고 활용합니다. "
        "이는 네이티브 스킬·서브에이전트 등록이 아닙니다.",
        "공용 자산을 작업 프로젝트에 복사하지 않습니다. 진입 파일을 읽을 수 없으면 "
        "적용했다고 추측하지 말고 해당 경로와 원인을 보고합니다.",
        END,
    ))


def _read_state(path: Path) -> list[dict[str, str]]:
    _check_path(path)
    if not path.exists():
        return []
    state = load_json(path)
    records = state.get("connections")
    if state.get("schema_version") != 1 or not isinstance(records, list):
        raise ValueError("전역 연결 metadata가 손상되었습니다")
    seen = set()
    seen_agents = set()
    for record in records:
        if not isinstance(record, dict) or set(record) != {
            "agent", "path", "block", "prefix", "suffix"
        } or not all(isinstance(value, str) for value in record.values()):
            raise ValueError("전역 연결 record가 손상되었습니다")
        path_value = Path(record["path"])
        if record["agent"] not in AGENTS or not path_value.is_absolute():
            raise ValueError("전역 연결 대상이 잘못되었습니다")
        expected_name = {"codex": "AGENTS.md", "claude-code": "CLAUDE.md",
                         "antigravity": "GEMINI.md"}[record["agent"]]
        if (path_value.name != expected_name or record["path"] in seen
                or record["agent"] in seen_agents):
            raise ValueError("전역 연결 대상이 중복되거나 잘못되었습니다")
        if _span(record["block"]) != (0, len(record["block"])):
            raise ValueError("전역 연결 baseline이 잘못되었습니다")
        if record["prefix"].strip() or record["suffix"].strip():
            raise ValueError("전역 연결 구분자가 잘못되었습니다")
        seen.add(record["path"])
        seen_agents.add(record["agent"])
    return records


def _edit(path: Path, record: dict[str, str] | None, block: str | None,
          force: bool) -> tuple[bytes, dict[str, str] | None]:
    """관리 블록 외 byte와 UTF-8 BOM·줄바꿈을 보존합니다."""
    _check_path(path)
    data = path.read_bytes() if path.exists() else b""
    text = data.decode("utf-8")
    if "\0" in text:
        raise ValueError(f"UTF-8 텍스트가 아닙니다: {path}")
    span = _span(text)
    eol = "\r\n" if "\r\n" in text else "\n"
    if span:
        if record is None:
            raise ValueError(f"전역 연결 baseline이 없습니다: {path}")
        start, end = span
        actual = text[start:end]
        if sha256_bytes(actual.encode(), "text") != sha256_bytes(
            record["block"].encode(), "text"
        ) and not force:
            raise ValueError(f"전역 관리 블록이 수정되었습니다: {path}")
    elif record and block is not None and not force:
        raise ValueError(f"전역 관리 블록이 제거되었습니다: {path}")

    if block is None:
        if span:
            prefix, suffix = record["prefix"], record["suffix"]
            if prefix and text[:start].endswith(prefix):
                start -= len(prefix)
            if suffix and text[end:].startswith(suffix):
                end += len(suffix)
            text = text[:start] + text[end:]
        return text.encode("utf-8"), None

    block = block.replace("\n", eol)
    if span:
        text = text[:start] + block + text[end:]
        prefix, suffix = record["prefix"], record["suffix"]
    else:
        prefix = "" if not text or text.endswith("\n") else eol
        suffix = eol
        text += prefix + block + suffix
    return text.encode("utf-8"), {
        "path": str(path), "block": block, "prefix": prefix, "suffix": suffix,
    }


def _apply(writes: dict[Path, bytes], root: Path) -> None:
    """연결 단계의 실패는 연결 파일과 metadata를 함께 복구합니다."""
    backups = {path: path.read_bytes() if path.exists() else None for path in writes}
    for path in writes:
        path.parent.mkdir(parents=True, exist_ok=True)
    changed = []
    try:
        with _staged_writes(root, writes, []) as staged:
            for path in writes:
                # POSIX에서도 서로 다른 filesystem의 전역 설정 위치를 지원합니다.
                changed.append(path)
                path.write_bytes(staged[path].read_bytes())
    except OSError as error:
        failures = []
        for path in reversed(changed):
            try:
                if backups[path] is None:
                    path.unlink(missing_ok=True)
                else:
                    path.write_bytes(backups[path])
            except OSError:
                failures.append(str(path))
        if failures:
            raise RuntimeError(f"연결 실패 후 복구하지 못한 파일: {failures}") from error
        raise


def install_global(bundle: Path, agents: list[str] | None = None, *,
                   uninstall: bool = False, force: bool = False,
                   clean_orphans: bool | None = None) -> None:
    """전역 설치를 관리하며 대상 프로그램을 지정한 제거는 연결만 해제합니다."""
    home = Path.home().resolve()
    root = home / ".agent-rules-template"
    state_path = root / STATE
    records = _read_state(state_path)
    if uninstall and agents is None:
        uninstall_project(root, check_only=True)
    selected = set(agents or AGENTS)
    targets = _targets(home) if not uninstall else {}
    writes = {}
    remaining = []
    for record in records:
        agent = record["agent"]
        if agent not in selected:
            remaining.append(record)
            continue
        path = Path(record["path"])
        if not uninstall and path != targets[agent]:
            raise ValueError(f"{agent} 설정 경로가 변경되었습니다. 먼저 --global "
                             f"--uninstall --agent {agent}로 이전 연결을 해제하십시오: {path}")
        if uninstall:
            rendered, _ = _edit(path, record, None, False)
            if path.exists():
                writes[path] = rendered
    if uninstall and not records:
        # baseline 없는 marker를 발견해도 소유권을 추측하여 삭제하지 않습니다.
        for path in _targets(home).values():
            _check_path(path)
            if path.exists() and _span(path.read_bytes().decode("utf-8")):
                raise ValueError(f"전역 연결 metadata 없이 marker가 남아 있습니다: {path}")
        if agents is not None:
            print("등록된 전역 연결이 없습니다.")
            return
    if not uninstall:
        for agent in AGENTS:
            if agent not in selected:
                continue
            path = targets[agent]
            if root == path or root in path.parents:
                raise ValueError(f"전역 연결 파일은 bundle 내부에 둘 수 없습니다: {path}")
            if agent == "codex":
                override = path.with_name("AGENTS.override.md")
                _check_path(override)
                if override.exists() and override.read_text(encoding="utf-8-sig").strip():
                    raise ValueError(f"Codex가 AGENTS.md 대신 읽는 override가 있습니다: {override}")
            record = next((r for r in records if r["agent"] == agent), None)
            rendered, updated = _edit(path, record, _block(root), force)
            writes[path] = rendered
            remaining.append({"agent": agent, **updated})
    state = {"schema_version": 1, "connections": remaining}
    if not uninstall or state_path.exists():
        writes[state_path] = (json.dumps(state, ensure_ascii=False, indent=2) + "\n").encode()
    if not uninstall:
        sync(root, bundle, force=force, clean_orphans=clean_orphans)
    try:
        if writes:
            _apply(writes, root)
    except (OSError, RuntimeError):
        if not uninstall:
            print(f"bundle 갱신은 완료되었지만 전역 연결은 실패했습니다: {root}", file=sys.stderr)
        raise
    if uninstall and agents is None:
        uninstall_project(root)
        state_path.unlink(missing_ok=True)
        if root.is_dir():
            if any(root.iterdir()):
                print(f"사용자 파일이 남은 전역 경로를 보존했습니다: {root}")
            else:
                root.rmdir()
    print("전역 연결을 해제했습니다." if uninstall else
          f"전역 bundle 및 연결을 갱신했습니다: {root}. 새 세션에서 로딩을 확인하십시오.")

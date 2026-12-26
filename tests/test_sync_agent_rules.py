from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from agent_rules_template.scripts.common import (
    canonical_text_bytes,
    file_record,
    write_json,
)
from agent_rules_template.scripts.sync import LOCAL_METADATA, sync, validate_bundle


class SyncTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = ROOT / ".sync-test-work" / self.id().rsplit(".", 1)[-1]
        if self.base.exists():
            shutil.rmtree(self.base)
        self.base.mkdir(parents=True)
        self.bundle = self.base / "bundle"
        shutil.copytree(ROOT / "agent_rules_template" / "bundle", self.bundle)
        self.project = self.base / "project"

    def tearDown(self) -> None:
        shutil.rmtree(self.base)

    def metadata(self):
        return json.loads((self.bundle / "metadata.json").read_text(encoding="utf-8"))

    def test_installed_rules_resolve_common_sections(self) -> None:
        """프로젝트에 설치된 문서만으로 공통 지침과 참조 절을 찾을 수 있어야 한다."""
        sync(self.project, self.bundle)
        agents = self.project / "AGENTS.md"
        instructions = agents.read_text(encoding="utf-8")
        headings = [line for line in instructions.splitlines() if line.startswith("#")]
        self.assertFalse((self.project / "guides").exists())
        guide = "rules/guides/prompt-context-engineering.md"
        self.assertIn(f"]({guide})", instructions)
        self.assertTrue((self.project / guide).is_file())
        links = set(re.findall(r"\]\(([^)]+)\)", instructions))
        for category in (self.project / "rules").iterdir():
            if category.is_dir():
                prefix = f"rules/{category.name}/"
                self.assertIn(prefix, links)
                examples = [link for link in links if link.startswith(prefix) and link.endswith(".md")]
                self.assertTrue(examples, prefix)
                for link in examples:
                    self.assertTrue((self.project / link).is_file(), link)
        self.assertIn("rules/architecture/library-package.md", links)
        self.assertIn("rules/architecture/external-integration.md", links)
        self.assertIn("rules/architecture/cli.md", links)
        self.assertIn("rules/packaging/ci-cd.md", links)
        for name in ("dependency-update-advisor", "project-governance"):
            skill = f".agents/skills/{name}/SKILL.md"
            self.assertIn(skill, links)
            self.assertIn(skill, self.metadata()["managed_files"])
            self.assertTrue((self.project / skill).is_file())
        self.assertIn("#코드-문서화와-주석", links)
        self.assertIn("## 코드 문서화와 주석", headings)
        for path in [agents, *(self.project / "rules").rglob("*.md")]:
            with self.subTest(path=path.relative_to(self.project)):
                text = path.read_text(encoding="utf-8")
                self.assertNotIn("rules/core/", text)
                self.assertNotIn("scripts/build_dist.py", text)
                self.assertNotRegex(text, r"(?<!\w)Core(?:와|의|를|는| 기준| 활성화)")
                for title in re.findall(r"(?:이 문서|`AGENTS\.md`)의 「([^」]+)」", text):
                    self.assertTrue(any(title in h for h in headings), title)

    def test_installed_workflows_resolve_from_their_entry_points(self) -> None:
        """공통 지침에서 절차별 규칙을 찾고 Git 규칙에서만 전략 가이드로 이어진다."""
        sync(self.project, self.bundle)
        instructions = (self.project / "AGENTS.md").read_text(encoding="utf-8")
        managed = self.metadata()["managed_files"]
        for heading, name in (
            ("## 작업별 규칙 선택 및 적용 기준", "local-development"),
            ("## 위험 기반 독립 검토", "independent-review"),
            ("## 커밋과 버전 관리", "release"),
            ("## 커밋과 버전 관리", "git"),
            ("### 브랜치 관리", "git"),
            ("## 프로젝트 거버넌스 문서", "governance"),
        ):
            with self.subTest(heading=heading, name=name):
                section = instructions.split(heading + "\n", 1)[1].split("\n## ", 1)[0]
                if heading == "## 커밋과 버전 관리":
                    # 브랜치 관리의 Git 링크가 커밋 절차의 진입점 누락을 가리지 않도록 한다.
                    section = section.split("\n### ", 1)[0]
                relative = f"rules/workflows/{name}.md"
                self.assertIn(f"]({relative})", section)
                self.assertIn(relative, managed)
                self.assertTrue((self.project / relative).is_file())

        release = self.project / "rules/workflows/release.md"
        release_text = release.read_text(encoding="utf-8")
        for relative, title in (
            ("rules/packaging/ci-cd.md", "배포와 복구"),
            ("rules/architecture/monorepo.md", "패키지와 릴리스 경계"),
        ):
            target = f"../{relative.removeprefix('rules/')}#{title.replace(' ', '-')}"
            self.assertIn(f"]({target})", release_text)
            self.assertIn(relative, managed)
            document = self.project / relative
            self.assertIn(f"## {title}", document.read_text(encoding="utf-8").splitlines())
        self.assertIn("](governance.md)", release_text)

        self.assertNotIn("branching-strategies.md", instructions)
        git = self.project / "rules/workflows/git.md"
        targets = {
            (git.parent / link).resolve()
            for link in re.findall(r"\]\(([^)]+)\)", git.read_text(encoding="utf-8"))
        }
        for relative in ("rules/guides/branching-strategies.md", "rules/workflows/governance.md"):
            target = self.project / relative
            self.assertIn(target.resolve(), targets)
            self.assertTrue(target.is_file())

    def test_install_leaves_project_guides_alone(self) -> None:
        readme = self.project / "guides/README.md"
        readme.parent.mkdir(parents=True)
        readme.write_bytes(b"team guide\r\n")
        sync(self.project, self.bundle)
        self.assertEqual(readme.read_bytes(), b"team guide\r\n")
        self.assertTrue((self.project / "rules/guides/README.md").is_file())

    def test_new_managed_path_collision_is_never_overwritten(self) -> None:
        raw = next(iter(self.metadata()["managed_files"]))
        target = self.project / raw
        target.parent.mkdir(parents=True)
        target.write_text("owned\n", encoding="utf-8")
        for force in (False, True):
            with self.assertRaisesRegex(ValueError, "Project-owned"):
                sync(self.project, self.bundle, force=force)
        self.assertEqual(target.read_text(encoding="utf-8"), "owned\n")

    def test_traversal_and_absolute_paths_are_rejected(self) -> None:
        metadata = self.metadata()
        raw = next(iter(metadata["managed_files"]))
        record = metadata["managed_files"].pop(raw)
        metadata["managed_files"]["../victim.md"] = record
        write_json(self.bundle / "metadata.json", metadata)
        with self.assertRaises(ValueError):
            validate_bundle(self.bundle)

    def test_malformed_metadata_rejected_before_write(self) -> None:
        metadata = self.metadata()
        metadata.pop("template_version")
        write_json(self.bundle / "metadata.json", metadata)
        with self.assertRaises(ValueError):
            sync(self.project, self.bundle)
        self.assertFalse((self.project / "AGENTS.md").exists())

    def test_parent_file_conflict_has_no_partial_apply(self) -> None:
        self.project.mkdir()
        (self.project / "AGENTS.md").write_text("project\n", encoding="utf-8")
        (self.project / "rules").write_text("file", encoding="utf-8")
        with self.assertRaises(ValueError):
            sync(self.project, self.bundle)
        self.assertEqual((self.project / "AGENTS.md").read_text(encoding="utf-8"), "project\n")

    def test_update_force_replace_and_owned_files(self) -> None:
        sync(self.project, self.bundle)
        agents = self.project / "AGENTS.md"
        agents.write_text(
            agents.read_text(encoding="utf-8") + "Project rule\r\n",
            encoding="utf-8",
            newline="",
        )
        raw = next(iter(self.metadata()["managed_files"]))
        target = self.project / raw
        target.write_text("changed\n", encoding="utf-8")
        owned = self.project / "rules" / "project.md"
        owned.write_text("owned", encoding="utf-8")
        with self.assertRaises(ValueError):
            sync(self.project, self.bundle, replace=True)
        sync(self.project, self.bundle, force=True)
        self.assertIn(b"Project rule\r\n", agents.read_bytes())
        self.assertEqual(owned.read_text(encoding="utf-8"), "owned")
        sync(self.project, self.bundle, force=True, replace=True)
        self.assertNotIn("Project rule", agents.read_text(encoding="utf-8"))

    def test_text_nfc_bom_eol_and_binary_hash(self) -> None:
        self.assertEqual(
            canonical_text_bytes("café\r\n\r\n".encode()),
            canonical_text_bytes(b"\xef\xbb\xbfcafe\xcc\x81\n"),
        )
        binary = self.base / "binary.bin"
        binary.write_bytes(b"\0data\n")
        self.assertEqual(file_record(binary)["type"], "binary")

    def test_nested_names_are_managed(self) -> None:
        nested = self.bundle / "rules" / "AGENTS.md"
        nested.write_text("nested", encoding="utf-8")
        metadata = self.metadata()
        metadata["managed_files"]["rules/AGENTS.md"] = file_record(nested)
        write_json(self.bundle / "metadata.json", metadata)
        validate_bundle(self.bundle)
        sync(self.project, self.bundle)
        self.assertTrue((self.project / "rules" / "AGENTS.md").exists())


class WheelTests(unittest.TestCase):
    def test_bundle_includes_agents_and_metadata_files(self) -> None:
        bundle = ROOT / "agent_rules_template" / "bundle"
        metadata = json.loads((bundle / "metadata.json").read_text(encoding="utf-8"))
        self.assertTrue((bundle / ".agents").is_dir())
        self.assertTrue(
            all((bundle / raw).is_file() for raw in metadata["managed_files"])
        )

    def test_built_wheel_contains_every_managed_file(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix=".wheel-regression-", dir=ROOT)
        output = Path(temporary.name)
        cache = output / "cache"
        try:
            # 이전 빌드의 잔여물을 재현하되 개발자의 build/에는 손대지 않는다.
            source = output / "source"
            for directory in ("agent_rules_template", "scripts"):
                shutil.copytree(ROOT / directory, source / directory)
            for name in ("pyproject.toml", "LICENSE.md", "README.md"):
                shutil.copy2(ROOT / name, source / name)
            stale = source / "build/lib/agent_rules_template/bundle/retired-rule.md"
            stale.parent.mkdir(parents=True)
            stale.write_bytes(b"retired")

            environment = os.environ | {"UV_CACHE_DIR": str(cache)}
            result = subprocess.run(
                ["uv", "build", "--wheel", "--out-dir", str(output)],
                cwd=source,
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )
            if result.returncode:
                self.fail(result.stderr)
            wheel = next(output.glob("*.whl"))
            metadata = json.loads(
                (ROOT / "agent_rules_template" / "bundle" / "metadata.json").read_text(encoding="utf-8")
            )
            with zipfile.ZipFile(wheel) as archive:
                names = {entry.filename for entry in archive.infolist() if not entry.is_dir()}
                license_path = next(n for n in names if n.endswith(".dist-info/licenses/LICENSE.md"))
                self.assertEqual(archive.read(license_path), (ROOT / "LICENSE.md").read_bytes())
                bundle = ROOT / "agent_rules_template" / "bundle"
                for path in bundle.rglob("*"):
                    if path.is_file():
                        self.assertEqual(
                            archive.read(
                                "agent_rules_template/bundle/"
                                + path.relative_to(bundle).as_posix()
                            ),
                            path.read_bytes(),
                        )
                self.assertFalse(any(name.startswith("scripts/") for name in names))
            expected = {
                "agent_rules_template/bundle/AGENTS.md",
                "agent_rules_template/bundle/metadata.json",
            }
            expected |= {
                f"agent_rules_template/bundle/{path}"
                for path in metadata["managed_files"]
            }
            self.assertEqual(
                expected,
                {name for name in names if name.startswith("agent_rules_template/bundle/")},
            )
            self.assertTrue(any("/bundle/.agents/" in name for name in names))
            consumer = output / "consumer"
            command = [
                "uvx",
                "--offline",
                "--python",
                sys.executable,
                "--from",
                str(wheel),
                "agent-rules",
            ]
            for arguments in (
                ["--help"],
                ["--project", str(consumer)],
                ["--project", str(consumer)],
            ):
                result = subprocess.run(
                    command + arguments,
                    cwd=output,
                    env=environment,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((consumer / LOCAL_METADATA).is_file())
        finally:
            temporary.cleanup()

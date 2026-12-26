"""실제 사용자 설정 대신 임시 홈에서 전역 설치 계약을 검증합니다."""

import contextlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent_rules_template.scripts import global_install as global_rules
from agent_rules_template.scripts.common import START_MARKER, END_MARKER, managed_block
from agent_rules_template.scripts.sync import main, sync, uninstall_project, LOCAL_METADATA

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "agent_rules_template/bundle"


class GlobalInstallTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="agent-global-")
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name).resolve() / "개인 home"
        self.home.mkdir()
        self.addCleanup(patch.stopall)
        patch.object(Path, "home", return_value=self.home).start()
        patch.dict(os.environ, {"CODEX_HOME": "", "CLAUDE_CONFIG_DIR": ""}).start()
        self.root = self.home / ".agent-rules-template"
        self.targets = global_rules._targets(self.home)

    def run_global(self, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()):
            global_rules.install_global(BUNDLE, **kwargs)

    def test_install_update_uninstall_preserves_personal_bytes(self):
        originals = {}
        for agent, path in self.targets.items():
            path.parent.mkdir(parents=True)
            originals[agent] = b"\xef\xbb\xbf# Personal\r\nKeep without final newline"
            path.write_bytes(originals[agent])
        project = self.home / "company project"
        project.mkdir()
        (project / "code.py").write_bytes(b"print('unchanged')\n")
        before = list(project.iterdir())
        self.run_global()
        self.run_global()
        instructions = (self.root / "AGENTS.md").read_text(encoding="utf-8")
        self.assertFalse((self.root / "guides").exists())
        prompt = "rules/guides/prompt-context-engineering.md"
        self.assertIn(f"]({prompt})", instructions)
        self.assertTrue((self.root / prompt).is_file())
        cli = "rules/architecture/cli.md"
        self.assertIn(f"]({cli})", instructions)
        self.assertTrue((self.root / cli).is_file())
        for name in ("dependency-update-advisor", "project-governance"):
            skill = f".agents/skills/{name}/SKILL.md"
            self.assertIn(f"]({skill})", instructions)
            self.assertTrue((self.root / skill).is_file())
        for name in ("git", "release", "independent-review", "governance", "local-development"):
            relative = f"rules/workflows/{name}.md"
            self.assertIn(f"]({relative})", instructions)
            self.assertTrue((self.root / relative).is_file())
        release = self.root / "rules/workflows/release.md"
        release_text = release.read_text(encoding="utf-8")
        monorepo = "../architecture/monorepo.md"
        self.assertIn(f"]({monorepo}#패키지와-릴리스-경계)", release_text)
        self.assertTrue((release.parent / monorepo).is_file())
        self.assertIn("](governance.md)", release_text)
        git = self.root / "rules/workflows/git.md"
        guide = "../guides/branching-strategies.md"
        self.assertIn(f"]({guide})", git.read_text(encoding="utf-8"))
        self.assertTrue((git.parent / guide).is_file())
        for path in self.targets.values():
            data = path.read_bytes()
            self.assertEqual(data.count(global_rules.START.encode()), 1)
            self.assertIn((self.root / "AGENTS.md").as_posix().encode(), data)
            path.write_bytes(data + b"# Added later\r\n")
        self.assertEqual(before, list(project.iterdir()))
        self.assertEqual((project / "code.py").read_bytes(), b"print('unchanged')\n")
        self.run_global(uninstall=True)
        self.run_global(uninstall=True)
        for agent, path in self.targets.items():
            self.assertEqual(path.read_bytes(), originals[agent] + b"# Added later\r\n")
        self.assertFalse(self.root.exists())

    def test_selected_agents_and_uninstalled_empty_files(self):
        self.run_global(agents=["codex"])
        self.assertFalse(self.targets["claude-code"].exists())
        self.run_global(agents=["antigravity"])
        self.run_global(uninstall=True, agents=["codex"])
        self.assertEqual(self.targets["codex"].read_bytes(), b"")
        text = self.targets["antigravity"].read_text(encoding="utf-8")
        self.assertIn(global_rules.START, text)
        self.assertIn(self.root.as_posix(), text)
        self.assertTrue((self.root / "AGENTS.md").is_file())
        self.run_global(uninstall=True)
        self.assertEqual(self.targets["antigravity"].read_bytes(), b"")

    def test_project_and_global_share_markers_and_preserve_other_tools(self):
        project = self.home / "project"
        sync(project, BUNDLE)
        local_block = managed_block((project / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertTrue(local_block.startswith(START_MARKER))
        self.assertTrue(local_block.endswith(END_MARKER))
        path = self.targets["codex"]
        path.parent.mkdir()
        other = (b"<!-- codebase-memory-mcp:start -->\r\n"
                 b"Keep other instructions\r\n<!-- codebase-memory-mcp:end -->\r\n")
        path.write_bytes(other)
        self.run_global(agents=["codex"])
        connection = managed_block(path.read_text(encoding="utf-8"))
        self.assertIn((self.root / "AGENTS.md").as_posix(), connection)
        self.assertEqual(path.read_bytes().count(START_MARKER.encode()), 1)
        self.run_global(uninstall=True)
        self.assertEqual(path.read_bytes(), other)

    def test_project_block_is_not_adopted_as_global_connection(self):
        path = self.targets["codex"]
        path.parent.mkdir()
        original = (BUNDLE / "AGENTS.md").read_bytes()
        path.write_bytes(original)
        with self.assertRaisesRegex(ValueError, "baseline"):
            self.run_global(agents=["codex"], force=True)
        self.assertEqual(path.read_bytes(), original)

    def test_modified_block_is_protected_and_force_restores_only_block(self):
        self.run_global()
        path = self.targets["codex"]
        data = path.read_bytes().replace("개인 공용".encode(), b"Edited")
        path.write_bytes(data + b"personal\n")
        with self.assertRaisesRegex(ValueError, "수정"):
            self.run_global()
        with self.assertRaisesRegex(ValueError, "수정"):
            self.run_global(uninstall=True)
        self.run_global(force=True)
        self.assertTrue(path.read_bytes().endswith(b"personal\n"))

    def test_malformed_marker_blocks_all_writes_even_with_force(self):
        path = self.targets["antigravity"]
        path.parent.mkdir()
        path.write_text(global_rules.START, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "marker"):
            self.run_global(force=True)
        self.assertFalse(self.root.exists())
        self.assertFalse(self.targets["codex"].exists())

    def test_override_blocks_install_but_not_uninstall(self):
        self.run_global(agents=["codex"])
        override = self.targets["codex"].with_name("AGENTS.override.md")
        override.write_text("personal override", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "override"):
            self.run_global()
        self.run_global(uninstall=True)
        self.assertEqual(override.read_text(encoding="utf-8"), "personal override")

    def test_configured_paths_and_changed_location(self):
        codex = self.home / "설정 codex"
        claude = self.home / "설정 claude"
        with patch.dict(os.environ, {"CODEX_HOME": str(codex),
                                     "CLAUDE_CONFIG_DIR": str(claude)}):
            self.run_global()
        self.assertTrue((codex / "AGENTS.md").exists())
        self.assertTrue((claude / "CLAUDE.md").exists())
        with self.assertRaisesRegex(ValueError, "경로가 변경"):
            self.run_global()
        self.run_global(uninstall=True)
        self.assertEqual((codex / "AGENTS.md").read_bytes(), b"")
        self.assertEqual((claude / "CLAUDE.md").read_bytes(), b"")

    def test_missing_and_corrupt_baseline_never_adopts_marker(self):
        self.run_global()
        state = self.root / global_rules.STATE
        original = state.read_bytes()
        state.unlink()
        with self.assertRaisesRegex(ValueError, "baseline"):
            self.run_global(force=True)
        with self.assertRaisesRegex(ValueError, "metadata"):
            self.run_global(uninstall=True)
        state.write_bytes(b"{}")
        with self.assertRaisesRegex(ValueError, "metadata"):
            self.run_global(uninstall=True)
        state.write_bytes(original)
        self.run_global(uninstall=True)

    def test_connection_failure_restores_files_and_reports_bundle_state(self):
        self.run_global()
        paths = [*self.targets.values(), self.root / global_rules.STATE]
        before = {path: path.read_bytes() for path in paths}
        write_bytes = Path.write_bytes
        failed = False

        def fail_once(path, data):
            nonlocal failed
            if path == self.targets["claude-code"] and not failed:
                failed = True
                write_bytes(path, b"partial")
                raise OSError("injected failure")
            return write_bytes(path, data)

        errors = io.StringIO()
        with patch.object(Path, "write_bytes", fail_once), contextlib.redirect_stderr(errors):
            with self.assertRaises(OSError):
                self.run_global()
        for path in paths:
            self.assertEqual(path.read_bytes(), before[path])
        self.assertIn("bundle 갱신은 완료", errors.getvalue())

    def test_symlink_target_is_rejected(self):
        path = self.targets["codex"]
        path.parent.mkdir()
        original = self.home / "personal.md"
        original.write_text("keep", encoding="utf-8")
        try:
            path.symlink_to(original)
        except OSError:
            self.skipTest("symlink 권한이 없는 환경")
        with self.assertRaisesRegex(ValueError, "링크"):
            self.run_global()
        self.assertEqual(original.read_text(encoding="utf-8"), "keep")

    def test_cli_contract(self):
        invalid = [
            ["--global", "--project", "project"], ["--agent", "codex"],
            ["--global", "--replace"],
            ["--global", "--uninstall", "--force"],
            ["--global", "--uninstall", "--keep-orphans"],
            ["--global", "--uninstall", "-y"],
            ["--global", "--uninstall", "--bundle", "bundle"],
        ]
        for args in invalid:
            with self.subTest(args=args), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as result:
                    main(args)
                self.assertEqual(result.exception.code, 2)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["--global", "--agent", "codex"]), 0)
            self.assertEqual(main(["--global", "--uninstall"]), 0)

    def test_invalid_encoding_and_relative_config_leave_bundle_uninstalled(self):
        path = self.targets["claude-code"]
        path.parent.mkdir()
        path.write_bytes("개인 지침".encode("utf-16"))
        with self.assertRaises(UnicodeError):
            self.run_global()
        self.assertFalse(self.root.exists())
        self.assertEqual(path.read_bytes(), "개인 지침".encode("utf-16"))
        with patch.dict(os.environ, {"CODEX_HOME": "relative/config"}):
            with self.assertRaisesRegex(ValueError, "절대경로"):
                self.run_global(agents=["codex"])

    def test_bundle_conflict_does_not_create_connections(self):
        self.run_global(agents=["codex"])
        rule = self.root / "rules/styles/python.md"
        rule.write_text("personal edit", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.run_global()
        self.assertFalse(self.targets["claude-code"].exists())
        self.assertEqual(rule.read_text(encoding="utf-8"), "personal edit")

    def test_config_cannot_overwrite_bundle_entrypoint(self):
        with patch.dict(os.environ, {"CODEX_HOME": str(self.root)}):
            with self.assertRaisesRegex(ValueError, "bundle 내부"):
                self.run_global(agents=["codex"])
        self.assertFalse(self.root.exists())

    def test_catalog_references_all_public_skills(self):
        text = (BUNDLE / "AGENTS.md").read_text(encoding="utf-8")
        for skill in (ROOT / "skills").glob("*/SKILL.md"):
            self.assertIn(f".agents/skills/{skill.parent.name}/SKILL.md", text)
            description = next(line.removeprefix("description: ")
                               for line in skill.read_text(encoding="utf-8").splitlines()
                               if line.startswith("description: "))
            self.assertIn(description, text)

    def test_project_uninstall_preserves_user_content_and_modified_files(self):
        project = self.home / "project"
        project.mkdir()
        agents = project / "AGENTS.md"
        agents.write_bytes(b"# Personal\r\nKeep\r\n")
        sync(project, BUNDLE)
        modified = project / "rules/styles/python.md"
        modified.write_bytes(b"custom\n")
        added = project / "rules/my-rule.md"
        added.write_bytes(b"added\n")
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main(["--uninstall", "-p", str(project)]), 0)
        self.assertNotIn(START_MARKER.encode(), agents.read_bytes())
        self.assertIn(b"# Personal\r\nKeep\r\n", agents.read_bytes())
        self.assertEqual(modified.read_bytes(), b"custom\n")
        self.assertEqual(added.read_bytes(), b"added\n")
        self.assertIn(str(modified), output.getvalue())
        self.assertFalse((project / LOCAL_METADATA).exists())
        self.assertFalse((project / "rules/guides").exists())

    def test_fresh_project_uninstall_is_repeatable_and_keeps_project_directory(self):
        project = self.home / "project"
        sync(project, BUNDLE)
        with contextlib.redirect_stdout(io.StringIO()):
            with patch.object(Path, "cwd", return_value=project):
                self.assertEqual(main(["--uninstall"]), 0)
            uninstall_project(project)
        self.assertTrue(project.is_dir())
        self.assertEqual(list(project.iterdir()), [])

    def test_uninstall_failure_restores_managed_files_and_baseline(self):
        project = self.home / "project"
        project.mkdir()
        agents = project / "AGENTS.md"
        agents.write_bytes(b"personal\n")
        sync(project, BUNDLE)
        before = {p.relative_to(project): p.read_bytes()
                  for p in project.rglob("*") if p.is_file()}
        replace = os.replace
        failed = False

        def fail_once(source, destination):
            nonlocal failed
            if Path(destination) == agents and not failed:
                failed = True
                raise OSError("injected removal failure")
            return replace(source, destination)

        with patch("os.replace", side_effect=fail_once):
            with self.assertRaises(OSError):
                uninstall_project(project)
        after = {p.relative_to(project): p.read_bytes()
                 for p in project.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def test_cli_output_preserves_stream_encoding_and_error_policy(self):
        project = self.home / "project"
        for encoding, errors in (
            ("cp1252", "strict"),
            ("cp1252", "surrogateescape"),
            ("cp1252", "surrogatepass"),
            ("utf-8", "strict"),
        ):
            with self.subTest(encoding=encoding, errors=errors), io.TextIOWrapper(
                io.BytesIO(), encoding=encoding, errors=errors
            ) as stream:
                with contextlib.redirect_stdout(stream):
                    self.assertEqual(main(["-p", str(project)]), 0)
                    with self.assertRaises(SystemExit) as result:
                        main(["--help"])
                self.assertEqual(result.exception.code, 0)
                self.assertEqual(stream.errors, errors)
                self.assertEqual(stream.encoding, encoding)
                stream.flush()
                self.assertIn(
                    str(project).encode(encoding, "backslashreplace"),
                    stream.buffer.getvalue(),
                )
                self.assertTrue((project / LOCAL_METADATA).is_file())

    def test_short_options_and_default_orphan_policy(self):
        with patch("agent_rules_template.scripts.sync.sync") as install:
            self.assertEqual(main(["-p", str(self.home / "project"), "-f"]), 0)
            self.assertIsNone(install.call_args.kwargs["clean_orphans"])
            self.assertTrue(install.call_args.kwargs["force"])
        with patch.object(global_rules, "install_global") as install:
            self.assertEqual(main(["-g", "-a", "codex"]), 0)
            self.assertEqual(install.call_args.args[1], ["codex"])
            self.assertIsNone(install.call_args.kwargs["clean_orphans"])
        output = io.StringIO()
        with contextlib.redirect_stdout(output), self.assertRaises(SystemExit):
            main(["-h"])
        self.assertIn("--uninstall", output.getvalue())
        self.assertNotIn("--yes", output.getvalue())
        self.assertIn("--keep-orphans", output.getvalue())

    def test_global_uninstall_keeps_modified_bundle_files(self):
        self.run_global()
        modified = self.root / "rules/styles/python.md"
        modified.write_bytes(b"custom\n")
        added = self.root / "notes.txt"
        added.write_bytes(b"notes\n")
        self.run_global(uninstall=True)
        self.assertEqual(modified.read_bytes(), b"custom\n")
        self.assertEqual(added.read_bytes(), b"notes\n")
        self.assertFalse((self.root / global_rules.STATE).exists())
        self.assertFalse((self.root / LOCAL_METADATA).exists())
        for path in self.targets.values():
            self.assertNotIn(START_MARKER.encode(), path.read_bytes())

    def test_global_removal_preflight_protects_connections_on_damaged_bundle(self):
        self.run_global()
        entry = self.root / "AGENTS.md"
        entry.write_bytes(entry.read_bytes().replace(END_MARKER.encode(), b"broken"))
        before = {p: p.read_bytes() for p in self.targets.values()}
        with self.assertRaisesRegex(ValueError, "marker"):
            self.run_global(uninstall=True)
        self.assertEqual(before, {p: p.read_bytes() for p in self.targets.values()})

    def test_modified_project_block_is_preserved_during_removal(self):
        project = self.home / "project"
        sync(project, BUNDLE)
        agents = project / "AGENTS.md"
        original = agents.read_bytes().replace(b"# AGENTS.md", b"# Personal AGENTS.md")
        agents.write_bytes(original)
        with contextlib.redirect_stdout(io.StringIO()):
            uninstall_project(project)
        self.assertEqual(agents.read_bytes(), original)
        self.assertFalse((project / LOCAL_METADATA).exists())

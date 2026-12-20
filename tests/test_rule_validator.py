"""규칙 validator의 배포 계약 회귀를 검증합니다."""

import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "repository_rule_validator",
    ROOT / ".agents/skills/rule-validator/scripts/validate_rules.py",
)
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


class RuleValidatorTests(unittest.TestCase):
    def test_skill_catalog_and_validator_share_frontmatter_checks(self):
        build = VALIDATOR.build_dist
        with tempfile.TemporaryDirectory(dir=ROOT) as raw:
            skill = Path(raw) / "SKILL.md"
            skill.write_text(
                '---\nname: sample\ndescription: "A --- B: C"\n---\n', encoding="utf-8"
            )
            self.assertEqual(build.read_frontmatter(skill)["description"], "A --- B: C")
            self.assertEqual(VALIDATOR.check_markdown_files([skill]), [])
            for source in (
                "name: sample\ndescription: text\n---",
                "---\nname: sample\ndescription: text",
                "---\nname:\ndescription: text\n---",
                "---\nname: sample\ndescription: |-\n  text\n---",
                "---\nname: sample\nname: other\ndescription: text\n---",
                "---\nname: sample\n---\ndescription: outside",
            ):
                with self.subTest(source=source):
                    skill.write_text(source, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "SKILL.md") as error:
                        build.read_frontmatter(skill)
                    self.assertEqual(VALIDATOR.check_markdown_files([skill]), [str(error.exception)])

    def test_markdown_checks_share_one_read_and_keep_source_line_numbers(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as raw:
            skill = Path(raw) / "SKILL.md"
            skill.write_text(
                "---\nname: example\ndescription: sample\n---\n"
                "```md\n[ignored](missing.md)\n... (중략) ...\n```\n"
                "`[ignored](missing.md)`\n[broken](missing.md)\n... (중략) ...\n",
                encoding="utf-8",
            )
            with patch.object(Path, "read_text", wraps=skill.read_text) as read:
                errors = VALIDATOR.check_markdown_files([skill])
            read.assert_called_once_with(encoding="utf-8")
            self.assertEqual(len(errors), 2)
            self.assertIn("SKILL.md:10]", errors[0])
            self.assertIn("SKILL.md:11]", errors[1])

    def test_markdown_read_errors_are_reported_once_per_file(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as raw:
            skill = Path(raw) / "SKILL.md"
            skill.write_bytes(b"\xff")
            errors = VALIDATOR.check_markdown_files([skill, Path(raw) / "missing.md"])
            self.assertEqual(len(errors), 2)
            self.assertIn("UTF-8", errors[0])
            self.assertIn("missing.md", errors[1])

    def test_version_coherence_reports_each_mismatched_source(self):
        with tempfile.TemporaryDirectory(prefix=".validator-version-", dir=ROOT) as raw:
            project = Path(raw)
            bundle = project / "bundle"
            bundle.mkdir()
            (project / "AGENTS.md").write_text("**Version**: 3.0.0 |", encoding="utf-8")
            (project / "pyproject.toml").write_text(
                '[project]\nversion = "2.0.0"\n', encoding="utf-8"
            )
            (project / "README.md").write_text(
                "현재 버전은 **1.0.0**입니다.", encoding="utf-8"
            )
            (project / "CHANGELOG.md").write_text(
                "## [Unreleased]\n", encoding="utf-8"
            )
            (bundle / "metadata.json").write_text(
                json.dumps({"template_version": "0.0.0"}), encoding="utf-8"
            )

            errors = VALIDATOR.check_version_coherence(project, bundle)

        self.assertEqual(len(errors), 4)
        self.assertTrue(any("pyproject.toml" in error for error in errors))
        self.assertTrue(any("README.md" in error for error in errors))
        self.assertTrue(any("metadata.json" in error for error in errors))
        self.assertTrue(any("CHANGELOG.md" in error for error in errors))

    def test_pre_build_version_check_does_not_require_bundle(self):
        with tempfile.TemporaryDirectory(prefix=".validator-source-", dir=ROOT) as raw:
            project = Path(raw)
            (project / "AGENTS.md").write_text("**Version**: 3.0.0 |", encoding="utf-8")
            (project / "pyproject.toml").write_text(
                '[project]\nversion = "3.0.0"\n', encoding="utf-8"
            )
            (project / "README.md").write_text(
                "현재 버전은 **3.0.0**입니다.", encoding="utf-8"
            )
            (project / "CHANGELOG.md").write_text(
                "## [3.0.0]\n", encoding="utf-8"
            )

            errors = VALIDATOR.check_version_coherence(
                project,
                project / "missing-bundle",
                include_bundle=False,
            )

        self.assertEqual(errors, [])

    def test_post_build_version_check_only_requires_agents_and_metadata(self):
        with tempfile.TemporaryDirectory(prefix=".validator-bundle-", dir=ROOT) as raw:
            project = Path(raw)
            bundle = project / "bundle"
            bundle.mkdir()
            (project / "AGENTS.md").write_text("**Version**: 3.0.0 |", encoding="utf-8")
            (bundle / "metadata.json").write_text(
                json.dumps({"template_version": "3.0.0"}), encoding="utf-8"
            )

            errors = VALIDATOR.check_version_coherence(
                project,
                bundle,
                include_source=False,
            )

        self.assertEqual(errors, [])

    def test_invalid_version_and_non_object_metadata_are_reported(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as raw:
            root = Path(raw)
            for version, message in (("invalid", "SemVer"), ("3.0.0", "metadata")):
                with self.subTest(version=version):
                    (root / "AGENTS.md").write_text(f"**Version**: {version}", encoding="utf-8")
                    (root / "metadata.json").write_text("[]", encoding="utf-8")
                    errors = VALIDATOR.check_version_coherence(root, root, include_source=False)
                    self.assertEqual(len(errors), 1)
                    self.assertIn(message, errors[0])

    def test_freshness_failure_cleans_only_its_own_workspace(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as raw:
            root = Path(raw)
            existing = root / ".rule-validator-build"
            existing.mkdir()
            marker = existing / "keep"
            marker.write_bytes(b"keep")
            with (
                patch.object(VALIDATOR, "ROOT_DIR", root),
                patch.object(VALIDATOR.build_dist, "build_dist", side_effect=OSError("failed")),
            ):
                errors = VALIDATOR.check_dist_freshness()
            self.assertEqual(errors, ["[dist freshness] failed"])
            self.assertEqual(marker.read_bytes(), b"keep")
            self.assertEqual(list(root.iterdir()), [existing])

    def test_stale_bundle_is_a_validation_error(self):
        with tempfile.TemporaryDirectory() as raw:
            bundle = Path(raw) / "bundle"
            shutil.copytree(ROOT / "agent_rules_template/bundle", bundle)
            agents = bundle / "AGENTS.md"
            agents.write_bytes(agents.read_bytes() + b"stale\n")

            with patch.object(VALIDATOR, "BUNDLE_DIR", bundle):
                errors = VALIDATOR.check_dist_freshness()

        self.assertTrue(errors)
        self.assertTrue(any("일치하지 않습니다" in error for error in errors))

    def test_pre_build_mode_does_not_run_bundle_checks(self):
        with (
            patch.object(VALIDATOR, "collect_source_markdown", return_value=[]),
            patch.object(VALIDATOR, "check_source_layout", return_value=[]),
            patch.object(VALIDATOR, "check_markdown_files", return_value=[]),
            patch.object(VALIDATOR, "check_version_coherence", return_value=[]),
            patch.object(VALIDATOR, "check_dist_metadata", return_value=[]) as metadata,
            patch.object(VALIDATOR, "check_dist_freshness", return_value=[]) as freshness,
            self.assertRaises(SystemExit) as exit_status,
        ):
            VALIDATOR.main(["--pre-build"])

        self.assertEqual(exit_status.exception.code, 0)
        metadata.assert_not_called()
        freshness.assert_not_called()

    def test_post_build_mode_does_not_run_source_layout_check(self):
        with (
            patch.object(VALIDATOR, "collect_bundle_markdown", return_value=[]),
            patch.object(VALIDATOR, "check_markdown_files", return_value=[]),
            patch.object(VALIDATOR, "check_dist_metadata", return_value=[]),
            patch.object(VALIDATOR, "check_version_coherence", return_value=[]),
            patch.object(VALIDATOR, "check_dist_freshness", return_value=[]),
            patch.object(VALIDATOR, "check_source_layout", return_value=[]) as source_layout,
            self.assertRaises(SystemExit) as exit_status,
        ):
            VALIDATOR.main(["--post-build"])

        self.assertEqual(exit_status.exception.code, 0)
        source_layout.assert_not_called()


if __name__ == "__main__":
    unittest.main()

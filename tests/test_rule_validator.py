"""규칙 validator의 배포 계약 회귀를 검증합니다."""

import importlib.util
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import quote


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

    def test_section_links_survive_core_merge_and_detect_renamed_heading(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as raw:
            root = Path(raw)
            target = root / "library-package.md"
            target.write_text("## 의존성 관리\n", encoding="utf-8")
            sources = [root / f"package-{name}.md" for name in ("npm", "python")]
            link = "[관리](library-package.md#의존성-관리)\n"
            for source in sources:
                source.write_text("# 안내\n" + link, encoding="utf-8")
            merged = root / "AGENTS.md"
            merged.write_text(link.replace("library-package.md", "") + "## 의존성 관리\n", encoding="utf-8")
            files = [*sources, merged, target]
            self.assertEqual(VALIDATOR.check_markdown_files(files), [])
            target.write_text("## 의존성 관리와 검증\n", encoding="utf-8")
            merged.write_text("[관리](#의존성-관리)\n## 의존성 관리와 검증\n", encoding="utf-8")
            errors = VALIDATOR.check_markdown_files(files)
            self.assertEqual(len(errors), 3)
            for location in ("package-npm.md:2", "package-python.md:2", "AGENTS.md:1"):
                self.assertTrue(any(location in error and "#의존성-관리" in error for error in errors))

    def test_section_ids_and_examples(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as raw:
            doc = Path(raw) / "guide.md"
            doc.write_text(
                "# **API**와 `Git` 사용법!\n## 범위\n## 범위\n<a id=\"CustomID\"></a>\n"
                f"[제목](#{quote('api와-git-사용법')}) [둘째](#범위-1) [명시](#CustomID)\n"
                "~~~md\n# example\n[예제](#bad)\n~~~\n"
                "`<a id='fake'>` `[예제](#bad)` [외부](https://example.org/#skip)\n"
                "[없음](#범위-2) [없음](#example) [없음](#fake) [없음](#customid)\n",
                encoding="utf-8",
            )
            errors = VALIDATOR.check_markdown_files([doc])
            self.assertEqual(len(errors), 4, errors)
            for fragment in ("#범위-2", "#example", "#fake", "#customid"):
                self.assertTrue(any("guide.md:11]" in e and fragment in e for e in errors))

    def test_code_examples_do_not_hide_following_checks_or_change_heading_text(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as raw:
            doc = Path(raw) / "guide.md"
            doc.write_text(
                "# `__init__`\n## `<name>`\n[valid](#__init__) [valid](#name)\n"
                "1. Example\n\n    ```md\n    [example](dummy.md)\n    ```\n\n"
                "```[example](dummy.md)```\n[real](missing.md)\n... (중략) ...\n[broken](#init)\n",
                encoding="utf-8",
            )
            errors = VALIDATOR.check_markdown_files([doc])
            self.assertEqual(len(errors), 3, errors)
            for number in (11, 12, 13):
                self.assertTrue(any(f"guide.md:{number}]" in error for error in errors))

    def test_section_targets_are_read_once_and_bad_targets_reported_once(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as raw:
            root = Path(raw)
            doc = root / "index.md"
            other = root / "other.md"
            other.write_text("## One\n## Two\n", encoding="utf-8")
            doc.write_text("[a](other.md#one) [b](other.md#two)\n", encoding="utf-8")
            for files in ([doc], [doc, other], [other, doc]):
                with patch.object(Path, "read_text", autospec=True, side_effect=Path.read_text) as read:
                    self.assertEqual(VALIDATOR.check_markdown_files(files), [])
                    self.assertCountEqual([call.args[0] for call in read.call_args_list], [doc, other])
            other.write_bytes(b"\xff")
            errors = VALIDATOR.check_markdown_files([doc, other])
            self.assertEqual(len(errors), 1)
            self.assertIn("UTF-8", errors[0])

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


class ReleaseComparisonTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.metadata = self.root / "agent_rules_template/bundle/metadata.json"
        self.metadata.parent.mkdir(parents=True)
        self.changelog = self.root / "CHANGELOG.md"
        self.base = {
            "template_version": "6.9.0",
            "schema_version": 1,
            "managed_block": {"sha256": "old"},
            "managed_files": {"a.md": {"sha256": "old"}},
        }
        self.published_log = "## [6.9.0] - 2026-12-27\n- 기존 변경\n"

    def compare(self, version="6.9.0", *, log=None, cli=False, **changes):
        current = dict(self.base, template_version=version, **changes)
        self.metadata.write_text(json.dumps(current), encoding="utf-8")
        if log is None:
            log = f"## [Unreleased]\n\n## [{version}] - 2026-12-29\n\n### Changed\n- 내용\n"
            if version != self.base["template_version"]:
                log += self.published_log
        self.changelog.write_text(log, encoding="utf-8")

        def git(root, command, *args):
            commit = "a" * 40
            if command == "rev-parse":
                return commit
            if command == "diff":
                return "sync.py" if cli else ""
            self.assertEqual(command, "cat-file")
            return {
                ("blob", f"{commit}:agent_rules_template/bundle/metadata.json"): json.dumps(self.base),
                ("blob", f"{commit}:CHANGELOG.md"): self.published_log,
            }[args]

        with patch.object(VALIDATOR, "_git", side_effect=git):
            return VALIDATOR.check_release_base("origin/main", self.root)

    def test_same_version_rejects_changed_distribution(self):
        for change in (
            {"managed_block": {"sha256": "new"}},
            {"managed_files": {}},
            {"managed_files": {"a.md": {"sha256": "new"}}},
            {"managed_files": {**self.base["managed_files"], "b.md": {"sha256": "new"}}},
            {"schema_version": 2},
        ):
            with self.subTest(change=change):
                self.assertIn("동일", " ".join(self.compare(**change)))

    def test_compare_against_published_version_not_previous_work(self):
        self.assertEqual(self.compare(), [])
        for content in ("first", "second"):
            self.assertEqual(self.compare("6.10.0", managed_block={"sha256": content}), [])

    def test_rejects_regression_and_invalid_public_versions(self):
        for version in ("6.8.9", "6.09.0", "6.9.0-rc1", "6.9.0+dev"):
            with self.subTest(version=version):
                self.assertTrue(self.compare(version))

    def test_latest_entry_must_be_final_and_unique(self):
        entry = "## [6.9.0] - 2026-12-29\n\n### Changed\n- 변경\n"
        for log in (
            "## [6.9.0] - Unreleased\n",
            "## [6.9.0] - 2026-02-30\n",
            "## [6.10.0] - Unreleased\n" + entry,
            "## [Unreleased]\n- 미확정\n" + entry,
            "## [Unreleased]\n## Changed\n- 미확정\n" + entry,
            entry + "- 마커 `<!--` 보존\n" + entry,
            entry + entry,
            entry + "## [Unreleased]\n- 미확정\n",
            entry + "  ## [6.9.0] - Unreleased\n",
            entry + "## [6.8.0] - Unreleased\n",
        ):
            with self.subTest(log=log):
                self.assertIn("CHANGELOG", " ".join(self.compare(log=log)))
        self.assertEqual(self.compare(log=entry), [])
        self.assertEqual(self.compare(log=entry + "\n```\n## [6.9.0] - Unreleased\n```\n"), [])

    def test_latest_release_needs_change_text(self):
        title = "## [6.10.0] - 2026-12-29\n"
        for body in (
            "", " \t", "### Changed", "### Added\n- <!-- 작성 예정 -->", "1. <!-- 작성 예정 -->",
            "<!--\n- 보이지 않는 내용\n-->", "~~~md\n- 예시\n~~~",
            "[release]: https://example.invalid",
        ):
            with self.subTest(body=body):
                log = title + body + "\n" + self.published_log
                self.assertIn("변경 내용", " ".join(self.compare("6.10.0", log=log)))
        for body in ("설치 오류를 수정했습니다.", "1. 설치 오류를 수정했습니다.", "- `<!--` 마커를 보존합니다."):
            with self.subTest(body=body), patch("sys.stderr", new_callable=io.StringIO) as stderr:
                self.assertEqual(self.compare("6.10.0", log=title + body + "\n" + self.published_log), [])
                self.assertEqual(stderr.getvalue(), "")

    def test_missing_published_sections_warn_without_blocking(self):
        self.published_log += "## [6.8.0] - 2026-12-25\n- 이전 변경\n## [6.7.0] - 2026-12-24\n- 이전 변경\n"
        log = (
            "## [6.10.0] - 2026-12-29\n- 변경\n"
            "~~~\n## [6.9.0]\n~~~\n<!--\n## [6.7.0]\n-->\n"
            "## [6.8.0]\n- 정정\n"
        )
        with patch("sys.stderr", new_callable=io.StringIO) as stderr:
            self.assertEqual(self.compare("6.10.0", log=log), [])
        warning = stderr.getvalue()
        self.assertIn("6.9.0", warning)
        self.assertIn("6.7.0", warning)
        self.assertNotIn("6.8.0", warning)

    def test_editing_history_keeps_numbered_sections(self):
        self.published_log += "## [6.8.0] - 2026-12-25\n- 이전 변경\n"
        with patch("sys.stderr", new_callable=io.StringIO) as stderr:
            self.assertEqual(self.compare(log=self.published_log.replace("이전 변경", "내용 정정")), [])
        self.assertEqual(stderr.getvalue(), "")

    def test_cli_only_change_requests_review_without_forcing_version(self):
        with patch("sys.stderr", new_callable=io.StringIO) as stderr:
            self.assertEqual(self.compare(cli=True), [])
        self.assertIn("CLI", stderr.getvalue())

    def test_unavailable_base_fails_closed(self):
        with patch.object(VALIDATOR, "_git", side_effect=OSError("unavailable")):
            self.assertIn("release", " ".join(VALIDATOR.check_release_base("bad", self.root)))

    def test_comparison_is_opt_in_and_also_checks_source_and_bundle(self):
        with (
            patch.object(VALIDATOR, "check_release_base", return_value=["[release] failed"]) as compare,
            patch.object(VALIDATOR, "check_version_coherence", return_value=[]) as versions,
            patch.object(VALIDATOR, "check_dist_freshness", return_value=[]) as freshness,
            patch("sys.stderr", new_callable=io.StringIO),
            patch("sys.stdout", new_callable=io.StringIO),
        ):
            with self.assertRaises(SystemExit) as first:
                VALIDATOR.main([])
            self.assertEqual(first.exception.code, 0)
            compare.assert_not_called()
            versions.reset_mock()
            freshness.reset_mock()
            with self.assertRaises(SystemExit) as final:
                VALIDATOR.main(["--release-base", "origin/main"])
            self.assertEqual(final.exception.code, 1)
            compare.assert_called_once_with("origin/main")
            self.assertEqual(versions.call_count, 2)
            freshness.assert_called_once()


if __name__ == "__main__":
    unittest.main()

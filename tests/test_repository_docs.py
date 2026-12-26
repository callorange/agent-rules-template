"""저장소 사용 안내의 로컬 링크와 절 참조를 검사합니다."""

import unittest

from tests.test_rule_validator import ROOT, VALIDATOR


class RepositoryDocsTests(unittest.TestCase):
    def test_readme_and_usage_guides(self):
        files = [ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md"))]
        errors = VALIDATOR.check_markdown_files(files)
        self.assertFalse(errors, "\n".join(errors))

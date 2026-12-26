"""HTTP 호출과 백업 시각을 고정해 두 스크립트의 파일 보호 계약을 검증합니다."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1] / "skills/gitignore-generator/scripts"
START = b"# >>> gitignore-generator managed section start >>>"
END = b"# <<< gitignore-generator managed section end <<<"
BOM = b"\xef\xbb\xbf"
API = "https://www.toptal.com/developers/gitignore/api/"
WINDOWS = sys.platform == "win32"

BASH_STUB = r"""
date() {
    if [[ $1 == +%Y%m%d_%H%M%S ]]; then printf '%s' "$STAMP"; else command date "$@"; fi
}
curl() {
    printf '%s' "${!#}" > request
    if [[ -f edit ]]; then cat edit > .gitignore; fi
    while [[ $# -gt 0 && $1 != --output ]]; do shift; done
    if [[ $# == 0 ]]; then cat response; return; fi
    cat response > "$2"
    printf '%s' "$HTTP_CODE"
    if [[ "$*" == *"%{content_type}"* ]]; then printf ':%s' "$MEDIA_TYPE"; fi
    return "$STATUS"
}
source "$GENERATOR" "$@"
"""
PS_STUB = r"""
$ErrorActionPreference = 'Stop'
function Get-Date($Format) {
    if ($Format -eq 'yyyyMMdd_HHmmss') { return $env:STAMP }
    return [DateTime]::Now.ToString($Format)
}
function Invoke-WebRequest {
    param($Uri, $TimeoutSec, [switch]$UseBasicParsing)
    [IO.File]::WriteAllText('request', [string]$Uri)
    if (Test-Path edit) { [IO.File]::Copy('edit', '.gitignore', $true) }
    if ($env:STATUS -eq '1') { throw 'Transfer failed' }
    $bytes = [IO.File]::ReadAllBytes('response')
    $headers = @{ "Content-Type" = $env:MEDIA_TYPE }
    if ($env:STATUS -eq '18') { $headers['Content-Length'] = $bytes.Length + 1 }
    return @{
        RawContentStream = [IO.MemoryStream]::new($bytes)
        StatusCode = [int]$env:HTTP_CODE
        Headers = $headers
    }
}
$params = @{}
if ($env:KEYS) { $params.Targets = $env:KEYS } else { $params.List = $true }
if ($env:EXACT_KEYS) { $params.Exact = $true }
if ($env:DEST) { $params.Output = $env:DEST }
if ($env:SKIP_BACKUP) { $params.NoBackup = $true }
& $env:GENERATOR @params
"""


class GeneratorContract:
    engine: str

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.target = self.root / ".gitignore"
        self.request = self.root / "request"

    def generate(
        self, *, targets="py", output="", backup=True, response=b"*.pyc\r\n",
        status=0, http_code=200, media_type="", exact=False, stamp="20261227_000000", success=True,
    ):
        (self.root / "response").write_bytes(response)
        self.request.unlink(missing_ok=True)
        env = dict(
            os.environ, STATUS=str(status), HTTP_CODE=str(http_code), MEDIA_TYPE=media_type, STAMP=stamp,
        )
        if self.engine == "bash":
            bash = "bash"
            if WINDOWS:
                bash = str(Path(os.environ["ProgramFiles"]) / "Git/bin/bash.exe")
            script = SCRIPTS / "gitignore.sh"
            cmd = [bash, "--noprofile", "--norc", "-c", BASH_STUB, "test"]
            cmd.extend(["-t", targets] if targets else ["-l"])
            if exact:
                cmd.append("-e")
            if output:
                cmd.extend(["-o", output])
            if not backup:
                cmd.append("-n")
        else:
            script = SCRIPTS / "gitignore.ps1"
            env.update(
                KEYS=targets, EXACT_KEYS="1" if exact else "", DEST=output, SKIP_BACKUP="" if backup else "1",
            )
            cmd = [self.engine, "-NoProfile", "-NonInteractive", "-Command", PS_STUB]
        result = subprocess.run(
            cmd, cwd=self.root, capture_output=True, timeout=30,
            env={**env, "GENERATOR": script.as_posix()},
        )
        self.assertEqual(result.returncode == 0, success, (result.stdout, result.stderr))
        self.assertFalse(list(self.root.glob(".gitignore-generator.*")))
        if not success:
            self.assertTrue(result.stderr)
        return result.stdout

    def backups(self):
        return [p.read_bytes() for p in self.root.glob("*.bak_*")]

    def test_list_and_aliases(self):
        self.assertIn(b"python,node", self.generate(targets="", response=b"python,node"))
        self.assertEqual(self.request.read_text(), API + "list")
        self.assertFalse(self.target.exists())
        self.generate(targets=" Py,VSCode,mac,dotnet,react,jetbrains", response=BOM + b"*.pyc\n")
        expected = "python,visualstudiocode,macos,dotnetcore,reactnative,node,jetbrains+all"
        self.assertEqual(self.request.read_text(), API + expected)
        data = self.target.read_bytes()
        self.assertTrue(data.startswith(START + b"\n"))
        self.assertTrue(data.endswith(b"*.pyc\n" + END + b"\n"))
        self.assertNotIn(b"\r", data)
        self.assertEqual(self.backups(), [])

    def test_exact_targets_and_reserved_names(self):
        names = "react,jetbrains,c++,jetbrains+all,objective-c"
        rules = b"[abc].log\n*.json\n!important.html\n"
        self.generate(targets=names, exact=True, response=rules)
        self.assertEqual(self.request.read_text(), API + names)
        original = self.target.read_bytes()
        self.assertIn(rules, original)
        for keys in (" LIST ", "C#,windows", "list?format=json"):
            with self.subTest(keys=keys):
                self.generate(targets=keys, success=False)
                self.assertFalse(self.request.exists())
                self.assertEqual(self.target.read_bytes(), original)
                self.assertEqual(self.backups(), [])

    def test_repeated_replacement_preserves_outside_bytes(self):
        for prefix, eol, suffix in [
            (b"custom-rule\r\n\r\n", b"\r\n", b"\r\nfooter-rule\r\n"),
            (BOM, b"\n", b""),
            (BOM + "사용자\n\n".encode(), b"\r\n", b"\n\nfinal\r\nlast"),
        ]:
            with self.subTest(prefix=prefix):
                self.target.write_bytes(prefix + eol.join([START, b"old-rule", END]) + suffix)
                for _ in range(2):
                    self.generate(backup=False)
                    data = self.target.read_bytes()
                    self.assertEqual(data.count(START), 1)
                    self.assertEqual(data.count(END), 1)
                    self.assertTrue(data.startswith(prefix + START + eol))
                    self.assertTrue(data.endswith(eol + b"*.pyc" + eol + END + suffix))
                    block = data[len(prefix):data.index(END)]
                    self.assertNotIn(b"old-rule", block)
                    self.assertNotIn(b"\n", block.replace(eol, b""))
        self.assertEqual(self.backups(), [])

    def test_append_preserves_inline_comments_and_backups(self):
        path = self.root / "한 글 [1].ignore"
        original = b"# example " + START + b"\r\nprivate\r\n# example " + END + b"\nlast"
        path.write_bytes(original)
        self.generate(output=path.name)
        first = path.read_bytes()
        self.assertTrue(first.startswith(original + b"\r\n\r\n" + START + b"\r\n"))
        self.generate(output=path.name)
        self.assertEqual(path.read_bytes().splitlines().count(START), 1)
        self.assertCountEqual(self.backups(), [original, first])
        self.assertTrue((self.root / (path.name + ".bak_20261227_000000_1")).is_file())

    def test_backup_failure_does_not_replace_original(self):
        self.target.write_bytes(b"private")
        self.generate(stamp="missing/directory", success=False)
        self.assertEqual(self.request.read_text(), API + "python")
        self.assertEqual(self.target.read_bytes(), b"private")
        self.assertEqual(set(self.root.iterdir()), {self.target, self.request, self.root / "response"})

    def test_empty_file(self):
        self.target.write_bytes(b"")
        self.generate()
        self.assertTrue(self.target.read_bytes().startswith(START))
        self.assertEqual(self.backups(), [b""])

    def test_only_exact_marker_lines_count(self):
        original = START.upper() + b"\n" + END + b" \r\nprivate\n"
        self.target.write_bytes(original)
        self.generate(backup=False)
        self.assertTrue(self.target.read_bytes().startswith(original + b"\n" + START + b"\n"))
        self.assertEqual(self.backups(), [])

    def test_unsafe_input_stops_before_request(self):
        for body in [
            START, END, END + b"\n" + START, START + b"\n" + START + b"\n" + END,
            START + b"\n" + END + b"\n" + END, (START + b"\n" + END + b"\n") * 2,
            b"\xff", b"\x00", b"old\rvalue",
        ]:
            with self.subTest(body=body):
                original = BOM + body + b"\nprivate\n"
                self.target.write_bytes(original)
                self.generate(success=False)
                self.assertFalse(self.request.exists())
                self.assertEqual(self.target.read_bytes(), original)
                self.assertEqual(self.backups(), [])

    def test_failed_response_preserves_original(self):
        original = b"user\n" + START + b"\nold\n" + END
        self.target.write_bytes(original)
        for response, status in [
            (b"partial", 18), (b"", 1), (b"", 0), (b" \r\n", 0), (b"#!! ERROR: unknown", 0),
            (b"*.log\n" + END, 0), (b"\xff", 0), (b"rule\x00", 0),
            (BOM, 0), (b" <!DOCTYPE html>\n<html>", 0), (b"<html>error", 0), (b"<html/>", 0),
            (b"<!-- gateway -->\n<html>error</html>", 0), (b'{"error":"retry"}', 0),
        ]:
            with self.subTest(response=response):
                self.generate(response=response, status=status, success=False)
                self.assertEqual(self.request.read_text(), API + "python")
                self.assertEqual(self.target.read_bytes(), original)
                self.assertEqual(self.backups(), [])
        self.generate(media_type="application/problem+json; charset=utf-8", success=False)
        self.assertEqual(self.target.read_bytes(), original)
        self.assertEqual(self.backups(), [])
        self.generate(http_code=206, success=False)
        self.assertEqual(self.target.read_bytes(), original)
        self.assertEqual(self.backups(), [])

    def test_concurrent_change_is_not_overwritten(self):
        (self.root / "edit").write_bytes(b"new user content")
        for existing in (False, True):
            with self.subTest(existing=existing):
                if existing:
                    self.target.write_bytes(b"old")
                self.generate(success=False)
                self.assertEqual(self.target.read_bytes(), b"new user content")
                self.assertEqual(self.backups(), [])

    def test_directory_is_not_an_output_file(self):
        self.target.mkdir()
        self.generate(success=False, backup=False)
        self.assertFalse(self.request.exists())
        self.assertEqual(list(self.target.iterdir()), [])

    def test_symlink_is_not_replaced(self):
        other = self.root / "other"
        try:
            self.target.symlink_to(other)
        except OSError as exc:
            if WINDOWS and exc.winerror == 1314:
                self.skipTest("Windows의 symlink 생성 권한이 필요합니다.")
            raise
        for exists in (False, True):
            if exists:
                other.write_bytes(b"private")
            self.generate(success=False)
            self.assertTrue(self.target.is_symlink())
            self.assertFalse(self.request.exists())
            self.assertEqual(other.exists(), exists)


class BashTests(GeneratorContract, unittest.TestCase):
    engine = "bash"


class PowerShellContract(GeneratorContract):
    def test_non_filesystem_output(self):
        self.target.write_bytes(b"private")
        self.generate(output="Env:.gitignore", success=False)
        self.assertFalse(self.request.exists())
        self.assertEqual(self.target.read_bytes(), b"private")


@unittest.skipUnless(WINDOWS or shutil.which("pwsh"), "PowerShell 7이 설치되지 않았습니다.")
class PowerShellTests(PowerShellContract, unittest.TestCase):
    engine = "pwsh"


@unittest.skipUnless(WINDOWS, "Windows PowerShell 5.1 전용")
class WindowsPowerShellTests(PowerShellContract, unittest.TestCase):
    engine = "powershell"


if __name__ == "__main__":
    unittest.main()

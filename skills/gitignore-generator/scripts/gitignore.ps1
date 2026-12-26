<#
.SYNOPSIS
    gitignore.io API를 호출하여 .gitignore 파일을 생성 및 안전하게 병합하는 PowerShell 스크립트.

.DESCRIPTION
    - 기존 UTF-8 파일의 구역 밖 바이트를 보존. 교체 시 시작 마커의 개행, 추가 시 주 개행 사용.
    - 신규 파일은 UTF-8(BOM 없음), LF로 생성.
    - 마커(# >>> gitignore-generator managed section start >>>) 기반 관리 구역만 교체.
    - 타임스탬프 기반 백업 생성.

.PARAMETER Targets
    gitignore.io API에 전달할 템플릿 키워드 목록 (콤마 구분). 예: "python,visualstudiocode,windows"

.PARAMETER Output
    생성 또는 병합할 gitignore 파일 경로. 기본값: ".gitignore"

.PARAMETER List
    지원하는 템플릿 목록을 조회하여 콘솔에 출력.

.PARAMETER Exact
    별칭을 변환하지 않고 공식 템플릿 이름을 사용.

.PARAMETER NoBackup
    기존 파일의 백업만 생략.

.EXAMPLE
    .\gitignore.ps1 -Targets "python,visualstudiocode,windows"
    .\gitignore.ps1 -Targets "node,jetbrains" -Output ".gitignore"
    .\gitignore.ps1 -List
#>

[CmdletBinding()]
param (
    [Parameter(Position=0)]
    [string]$Targets,

    [Parameter(Position=1)]
    [string]$Output = ".gitignore",

    [switch]$List,

    [switch]$NoBackup,

    [switch]$Exact
)

$ErrorActionPreference = "Stop"

$MARKER_START = "# >>> gitignore-generator managed section start >>>"
$MARKER_END   = "# <<< gitignore-generator managed section end <<<"

$api = "https://www.toptal.com/developers/gitignore/api"
$utf8 = [Text.UTF8Encoding]::new($false, $true)
if ($List) {
    $response = Invoke-WebRequest -Uri "$api/list" -UseBasicParsing -TimeoutSec 10
    Write-Host $utf8.GetString($response.RawContentStream.ToArray())
    exit 0
}

if ([string]::IsNullOrWhiteSpace($Targets) -or $Targets -match "[`r`n]") {
    throw "Specify -Targets or -List"
}

# 별칭(Alias) 매핑 처리
$aliasMap = @{
    "vscode"   = "visualstudiocode"
    "mac"      = "macos"
    "py"       = "python"
    "dotnet"   = "dotnetcore"
    "react"    = "reactnative,node"
    "jetbrains"= "jetbrains+all"
}

$targetList = $Targets.Split(',') | ForEach-Object {
    $t = $_.Trim().ToLowerInvariant()
    if (!$t) { return }
    if ($t -eq 'list' -or $t -cnotmatch '^[a-z0-9_+~-][a-z0-9_+.~-]*$') {
        throw "Invalid template name. Use -List to list templates."
    }
    if (!$Exact -and $aliasMap.ContainsKey($t)) {
        $aliasMap[$t]
    } else {
        $t
    }
}
$cleanTargets = $targetList -join ","
if (!$cleanTargets) { throw "Missing template names" }

function Test-OutputFile([string]$Path) {
    try {
        $attributes = [IO.File]::GetAttributes($Path)
    } catch [IO.FileNotFoundException] {
        return $false
    }
    if ($attributes -band [IO.FileAttributes]'Directory, ReparsePoint, ReadOnly, Device') {
        throw "Expected a writable regular file: $Path"
    }
    return $true
}

function ConvertFrom-TemplateBytes([byte[]]$Bytes) {
    $text = $utf8.GetString($Bytes)
    if ($text -match "`0|`r(?!`n)") { throw "Binary input or unsupported line endings" }
    return $text
}

function Assert-OriginalUnchanged {
    if (!(Test-OutputFile $targetPath) -or
        !$original.Equals($utf8.GetString([IO.File]::ReadAllBytes($targetPath)))) {
        throw "Output changed during generation"
    }
}

# PowerShell의 현재 위치가 프로세스 작업 디렉터리와 다를 수 있다.
$provider = $drive = $null
$targetPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath(
    $Output, [ref]$provider, [ref]$drive
)
if ($provider.Name -ne 'FileSystem') { throw "Expected a filesystem path" }
$exists = Test-OutputFile $targetPath
$original = ""
if ($exists) {
    $original = ConvertFrom-TemplateBytes ([IO.File]::ReadAllBytes($targetPath))
}

# BOM은 사용자 영역에 두고, 독립된 줄에 있는 마커만 대소문자까지 일치시킨다.
$prefix = ""
if ($original.Length -gt 0 -and $original[0] -eq [char]0xFEFF) {
    $prefix = [string][char]0xFEFF
}
$content = $original.Substring($prefix.Length)
$startPattern = "(?m)^" + [regex]::Escape($MARKER_START) + '(?=\r?$)'
$endPattern = "(?m)^" + [regex]::Escape($MARKER_END) + '(?=\r?$)'
$starts = [regex]::Matches($content, $startPattern)
$ends = [regex]::Matches($content, $endPattern)
$newline = "`n"
if ($starts.Count -eq 0 -and $ends.Count -eq 0) {
    $crlf = [regex]::Matches($content, "`r`n").Count
    $lf = [regex]::Matches($content, "(?<!`r)`n").Count
    if ($crlf -gt $lf -or ($crlf -eq $lf -and $content -match "^[^`n]*`r`n")) {
        $newline = "`r`n"
    }
    $prefix += $content
    if ($content.Length -gt 0) {
        if (!$content.EndsWith("`n")) { $prefix += $newline }
        $prefix += $newline
    }
    $suffix = $newline
} elseif ($starts.Count -eq 1 -and $ends.Count -eq 1 -and $starts[0].Index -lt $ends[0].Index) {
    $prefix += $content.Substring(0, $starts[0].Index)
    $suffix = $content.Substring($ends[0].Index + $MARKER_END.Length)
    if ($content[$starts[0].Index + $MARKER_START.Length] -eq "`r") { $newline = "`r`n" }
} else {
    throw "Expected one ordered pair of managed section markers"
}

$response = Invoke-WebRequest -Uri "$api/$cleanTargets" -UseBasicParsing -TimeoutSec 10
if ($response.StatusCode -ne 200) { throw "Template download failed" }
# Windows PowerShell 5.1은 본문이 도중에 끊겨도 성공을 반환할 수 있다.
$length = $response.Headers['Content-Length']
if ($null -ne $length -and [long]($length -join '') -ne $response.RawContentStream.Length) {
    throw "Incomplete gitignore.io response"
}
$body = (ConvertFrom-TemplateBytes $response.RawContentStream.ToArray()).TrimStart([char]0xFEFF)
if ([string]::IsNullOrWhiteSpace($body) -or $body.Contains("#!! ERROR:") -or
    ($response.Headers['Content-Type'] -join '') -match '^(text/html|application/(xhtml\+xml|([\w.-]+\+)?json))([;\s]|$)' -or
    $body -match '(?s)^\s*(<!--.*-->\s*)?<(!doctype\s+)?html\b' -or
    $body -match '^\s*\{\s*"(errors?|message)"\s*:' -or
    $body -cmatch $startPattern -or $body -cmatch $endPattern) {
    throw "Invalid gitignore.io response"
}
$body = $body.Replace("`r`n", "`n").TrimEnd("`n").Replace("`n", $newline)
$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$block = $MARKER_START, "# Generated by gitignore-generator on $timestamp", "# Targets: $cleanTargets",
    $body, $MARKER_END -join $newline
$bytes = $utf8.GetBytes($prefix + $block + $suffix)

# 기존 파일을 직접 열어 덮어쓰지 않는다. 생성에 성공한 임시 파일만 정리한다.
$temp = [IO.Path]::Combine([IO.Path]::GetDirectoryName($targetPath), [IO.Path]::GetRandomFileName())
$stream = [IO.File]::Open($temp, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
try {
    try {
        $stream.Write($bytes, 0, $bytes.Length)
    } finally {
        $stream.Dispose()
    }

    if ($exists) {
        Assert-OriginalUnchanged
        if (!$NoBackup) {
            $base = "$targetPath.bak_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
            $backup = $base
            $i = 0
            while ([IO.File]::Exists($backup) -or [IO.Directory]::Exists($backup)) {
                $i++
                $backup = "${base}_$i"
            }
            [IO.File]::Copy($targetPath, $backup, $false)
            Write-Host "[INFO] Created backup: $backup"
            Assert-OriginalUnchanged
        }
        [IO.File]::Replace($temp, $targetPath, [System.Management.Automation.Language.NullString]::Value)
    } else {
        [IO.File]::Move($temp, $targetPath)
    }
} finally {
    [IO.File]::Delete($temp)
}
Write-Host "[SUCCESS] Successfully updated $targetPath"

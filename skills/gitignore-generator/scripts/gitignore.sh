#!/usr/bin/env bash

set -euo pipefail
shopt -u nocasematch

MARKER_START="# >>> gitignore-generator managed section start >>>"
MARKER_END="# <<< gitignore-generator managed section end <<<"

TARGETS=""
OUTPUT_FILE=".gitignore"
SHOW_LIST=0
NO_BACKUP=0
EXACT=0

usage() {
    echo "Usage: $0 [-t targets] [-o output_file] [-l] [-n] [-e]"
    echo "  -t targets     Comma-separated gitignore.io targets (e.g. 'python,vscode,windows')"
    echo "  -o output      Output file path (default: .gitignore)"
    echo "  -l             List available gitignore.io templates"
    echo "  -n             No backup"
    echo "  -e             Use official template names without expanding aliases"
    exit 1
}

while getopts "t:o:lne" opt; do
    case "$opt" in
        t) TARGETS="$OPTARG" ;;
        o) OUTPUT_FILE="$OPTARG" ;;
        l) SHOW_LIST=1 ;;
        n) NO_BACKUP=1 ;;
        e) EXACT=1 ;;
        *) usage ;;
    esac
done

fail() {
    printf '[ERROR] %s\n' "$1" >&2
    exit 1
}

API="https://www.toptal.com/developers/gitignore/api"
if (( SHOW_LIST )); then
    curl -q -fsS --max-time 10 "$API/list"
    printf '\n'
    exit 0
fi

[[ -n "$TARGETS" && -n "$OUTPUT_FILE" ]] || usage
[[ "$TARGETS" != *$'\n'* && "$TARGETS" != *$'\r'* ]] || usage
IFS=',' read -ra keys <<< "$TARGETS"
CLEAN_TARGETS=""
for key in "${keys[@]}"; do
    key=$(printf '%s' "$key" | LC_ALL=C tr '[:upper:]' '[:lower:]' | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')
    [[ -n "$key" ]] || continue
    # 경로에 안전한 문자만 허용한다. +는 c++처럼 이름의 일부다.
    [[ "$key" =~ ^[a-z0-9_+~-][a-z0-9_+.~-]*$ && "$key" != list ]] ||
        fail "Invalid template name. Use -l to list templates."
    if (( ! EXACT )); then
        case "$key" in
            vscode) key=visualstudiocode ;;
            mac) key=macos ;;
            py) key=python ;;
            dotnet) key=dotnetcore ;;
            react) key=reactnative,node ;;
            jetbrains) key=jetbrains+all ;;
        esac
    fi
    CLEAN_TARGETS="${CLEAN_TARGETS}${CLEAN_TARGETS:+,}$key"
done
[[ -n "$CLEAN_TARGETS" ]] || usage

# 같은 디렉터리의 전용 임시 공간에서 원본과 새 파일을 준비한다.
[[ "$OUTPUT_FILE" != -* ]] || OUTPUT_FILE="./$OUTPUT_FILE"
check_target() {
    [[ ! -L "$OUTPUT_FILE" && ( ! -e "$OUTPUT_FILE" || ( -f "$OUTPUT_FILE" && -w "$OUTPUT_FILE" ) ) ]] ||
        fail "Expected a writable regular file: $OUTPUT_FILE"
}
check_target
work=$(mktemp -d "$(dirname "$OUTPUT_FILE")/.gitignore-generator.XXXXXXXX")
trap 'rm -f "$work/original" "$work/response" "$work/result"; rmdir "$work"' EXIT

# read -d ''는 NUL을 만나면 성공하고 EOF에서는 실패한다. 개행을 포함한 바이트 수도 확인한다.
read_text() {
    local LC_ALL=C size
    iconv -f UTF-8 -t UTF-16LE < "$1" > /dev/null || fail "Invalid UTF-8"
    size=$(wc -c < "$1")
    if IFS= read -r -d '' text < "$1" || [[ ${#text} -ne size ]]; then
        fail "Binary or incomplete input"
    fi
    [[ "${text//$'\r\n'/}" != *$'\r'* ]] || fail "Unsupported line endings"
}

# 오프셋은 BOM을 제외한 바이트 단위다. 종료 마커 뒤의 개행도 사용자 영역에 남긴다.
split_original() {
    local LC_ALL=C line offset=0 start=-1 end=-1 lf=0 crlf=0 ending first=""
    local bom=$'\xef\xbb\xbf'
    prefix=""
    suffix=""
    newline=$'\n'
    if [[ "$text" == "$bom"* ]]; then
        prefix=$bom
        text=${text#"$bom"}
    fi
    while IFS= read -r line; do
        ending=$'\n'
        if [[ "$line" == *$'\r' ]]; then
            ending=$'\r\n'
            line=${line%$'\r'}
            crlf=$((crlf + 1))
        elif (( offset + ${#line} < ${#text} )); then
            lf=$((lf + 1))
        fi
        first=${first:-$ending}
        if [[ "$line" == "$MARKER_START" ]]; then
            (( start == -1 )) || fail "Duplicate start marker"
            start=$offset
            newline=$ending
        elif [[ "$line" == "$MARKER_END" ]]; then
            (( start >= 0 && end == -1 )) || fail "Unexpected end marker"
            end=$((offset + ${#line}))
        fi
        offset=$((offset + ${#line} + ${#ending}))
    done <<< "$text"

    if (( start >= 0 )); then
        (( end >= 0 )) || fail "Missing end marker"
        prefix+="${text:0:start}"
        suffix=${text:end}
    else
        if (( crlf > lf )) || { (( crlf == lf )) && [[ "$first" == $'\r\n' ]]; }; then
            newline=$'\r\n'
        fi
        prefix+="$text"
        if [[ -n "$text" ]]; then
            [[ "$text" == *$'\n' ]] || prefix+="$newline"
            prefix+="$newline"
        fi
        suffix=$newline
    fi
}

text=""
if [[ -f "$OUTPUT_FILE" ]]; then
    cp -p "$OUTPUT_FILE" "$work/original"
    read_text "$work/original"
fi
split_original

status=$(curl -q -fgsS --max-time 10 --output "$work/response" --write-out '%{http_code}:%{content_type}' "$API/$CLEAN_TARGETS") ||
    fail "Template download failed"
[[ "$status" == 200:* ]] || fail "Unexpected HTTP status: ${status%%:*}"
media='^(text/html|application/(xhtml\+xml|([[:alnum:]._-]+\+)?json))([;[:space:]]|$)'
if (shopt -s nocasematch; [[ "${status#*:}" =~ $media ]]); then
    fail "Unexpected response type"
fi
read_text "$work/response"
while [[ "$text" == $'\xef\xbb\xbf'* ]]; do text=${text#$'\xef\xbb\xbf'}; done
response=${text//$'\r\n'/$'\n'}
[[ -n "${response//[[:space:]]/}" && "$response" != *"#!! ERROR:"* ]] || fail "Invalid gitignore.io response"
html='^[[:space:]]*(<!--.*-->[[:space:]]*)?<(!doctype[[:space:]]+)?html([^[:alnum:]_]|$)'
json_error='^[[:space:]]*\{[[:space:]]*"(errors?|message)"[[:space:]]*:'
if (shopt -s nocasematch; [[ "$response" =~ $html || "$response" =~ $json_error ]]); then
    fail "Unexpected HTML or JSON response"
fi
for marker in "$MARKER_START" "$MARKER_END"; do
    [[ $'\n'$response$'\n' != *$'\n'"$marker"$'\n'* ]] || fail "Unexpected marker in response"
done
while [[ "$response" == *$'\n' ]]; do response=${response%$'\n'}; done

if [[ -f "$work/original" ]]; then
    cp -p "$work/original" "$work/result"
fi
timestamp=$(date +"%Y-%m-%d %H:%M:%S")
{
    printf '%s%s%s' "$prefix" "$MARKER_START" "$newline"
    printf '%s%s' "# Generated by gitignore-generator on $timestamp" "$newline"
    printf '%s%s' "# Targets: $CLEAN_TARGETS" "$newline"
    printf '%s%s' "${response//$'\n'/$newline}" "$newline"
    printf '%s%s' "$MARKER_END" "$suffix"
} > "$work/result"

# mv -n은 기존 경로를 건너뛰어도 성공할 수 있다.
publish_new() {
    [[ ! -e "$2" && ! -L "$2" ]] || fail "Output already exists: $2"
    mv -n "$1" "$2"
    [[ ! -e "$1" ]] || fail "Could not create: $2"
}

check_target
if [[ -f "$work/original" ]]; then
    cmp -s "$work/original" "$OUTPUT_FILE" || fail "Output changed during generation"
    if (( ! NO_BACKUP )); then
        base="$OUTPUT_FILE.bak_$(date +'%Y%m%d_%H%M%S')"
        backup=$base
        i=0
        while [[ -e "$backup" || -L "$backup" ]]; do
            i=$((i + 1))
            backup="${base}_$i"
        done
        publish_new "$work/original" "$backup"
        printf '[INFO] Created backup: %s\n' "$backup"
        check_target
        cmp -s "$backup" "$OUTPUT_FILE" || fail "Output changed during backup"
    fi
    mv -f "$work/result" "$OUTPUT_FILE"
else
    publish_new "$work/result" "$OUTPUT_FILE"
fi
printf '[SUCCESS] Successfully updated %s\n' "$OUTPUT_FILE"

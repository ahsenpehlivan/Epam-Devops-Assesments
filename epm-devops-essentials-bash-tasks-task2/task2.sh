#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "Usage: $0 path/to/output.txt" >&2
  exit 1
fi

INPUT_FILE="$1"

if [ ! -f "$INPUT_FILE" ]; then
  echo "File not found: $INPUT_FILE" >&2
  exit 1
fi

# İlk satır: [ Asserts Samples ], 1..7 tests
header_line=$(head -n1 "$INPUT_FILE")
testName=$(printf '%s\n' "$header_line" | sed -n 's/^\[ \(.*\) \],.*$/\1/p')

json_escape() {
  # JSON için \ ve " kaçışı, newline'ları tek satıra çevir
  local s=$1
  s=${s//\\/\\\\}
  s=${s//\"/\\\"}
  s=${s//$'\n'/ }
  printf '%s' "$s"
}

# Test satırlarını, iki tane "------" arasından çek
tests_block=$(awk '
  BEGIN { in_block=0 }
  /^-+/ {
    if (in_block==0) { in_block=1; next }
    else { in_block=0 }
  }
  in_block==1 { print }
' "$INPUT_FILE")

# Özet satırı: dosyanın son satırı
summary_line=$(tail -n1 "$INPUT_FILE")

success=$(printf '%s\n' "$summary_line" | sed -E 's/^([0-9]+).*/\1/')
failed=$(printf '%s\n' "$summary_line" | sed -E 's/.*,\s*([0-9]+)\s+tests failed,.*/\1/')
rating=$(printf '%s\n' "$summary_line" | sed -E 's/.*rated as ([0-9]+(\.[0-9]+)?)%,.*/\1/')
total_duration=$(printf '%s\n' "$summary_line" | sed -E 's/.*spent ([0-9]+ms).*/\1/')

OUTPUT_FILE="output.json"

{
  printf '{\n'
  printf '  "testName": "%s",\n' "$(json_escape "$testName")"
  printf '  "tests": [\n'

  first=1
  while IFS= read -r line; do
    [ -z "$line" ] && continue

    # Objeler arası virgül
    if [ "$first" -eq 0 ]; then
      printf ',\n'
    fi
    first=0

    # Durum: ok → true, not ok → false
    status=true
    if printf '%s\n' "$line" | grep -qE '^not ok[[:space:]]'; then
      status=false
    elif printf '%s\n' "$line" | grep -qE '^ok[[:space:]]'; then
      status=true
    else
      status=false
    fi

    # Süre: sondaki ", 7ms" kısmından
    duration=$(printf '%s\n' "$line" | sed -E 's/.*,\s*([0-9]+ms).*/\1/')

    # Sondaki ", <duration>" kısmını at
    prefix=$(printf '%s\n' "$line" | sed -E 's/,\s*[0-9]+ms.*$//')

    # Başındaki "ok/not ok + numara" kısmını at → name
    name=$(printf '%s\n' "$prefix" | sed -E 's/^(not ok|ok)[[:space:]]+[0-9]+[[:space:]]+//')

    printf '    {\n'
    printf '      "name": "%s",\n' "$(json_escape "$name")"
    printf '      "status": %s,\n' "$status"
    printf '      "duration": "%s"\n' "$(json_escape "$duration")"
    printf '    }'
  done <<< "$tests_block"

  printf '\n  ],\n'
  printf '  "summary": {\n'
  printf '    "success": %s,\n' "$success"
  printf '    "failed": %s,\n' "$failed"
  printf '    "rating": %s,\n' "$rating"
  printf '    "duration": "%s"\n' "$total_duration"
  printf '  }\n'
  printf '}\n'
} > "$OUTPUT_FILE"

# İstersen çıktıyı ekrana da basıyor
cat "$OUTPUT_FILE"
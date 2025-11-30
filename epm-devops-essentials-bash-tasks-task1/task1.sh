#!/usr/bin/env bash
# set -eo pipefail  # basitlik için sıkı hata modunu kapattık

# Kullanım kontrolü
if [ "$#" -ne 1 ]; then
  echo "Usage: $0 path/to/accounts.csv" >&2
  exit 1
fi

input="$1"

if [ ! -f "$input" ]; then
  echo "Input file not found: $input" >&2
  exit 1
fi

# Çıktı dosyasını, input ile aynı klasöre yaz
input_dir="$(dirname "$input")"
output="${input_dir}/accounts_new.csv"

# Tüm satırları hafızaya al (iki geçişli işlem için)
mapfile -t lines < "$input"

# Bash associative array ve index bazlı diziler
declare -A base_count      # base e-posta → kaç adet var
declare -a base_by_index   # her satır için base e-posta
declare -a newname_by_idx  # her satır için düzeltilmiş isim
declare -a loc_by_idx      # her satır için location_id

# trailing \r temizleyici yardımcı fonksiyon
strip_cr() {
  local s="$1"
  s="${s%$'\r'}"
  printf '%s' "$s"
}

# İsimleri "Proper Case" yap: her kelimenin ilk harfi büyük, kalan küçük
to_proper_case() {
  local str="$1"
  local word res=""

  for word in $str; do
    # Tam kelimeyi önce küçük harfe çevir
    local w="${word,,}"

    # Eğer içinde '-' varsa, her parçayı ayrı ayrı proper case yap
    if [[ "$w" == *-* ]]; then
      local IFS='-'
      local parts
      read -ra parts <<< "$w"
      local j
      for j in "${!parts[@]}"; do
        local p="${parts[j]}"
        if [ -n "$p" ]; then
          local f="${p:0:1}"
          local r="${p:1}"
          parts[$j]="${f^^}${r}"
        fi
      done
      IFS='-'
      w="${parts[*]}"
    else
      # Normal kelime: ilk harf büyük, kalan küçük
      local f="${w:0:1}"
      local r="${w:1}"
      w="${f^^}${r}"
    fi

    res+="${res:+ }$w"
  done

  printf '%s' "$res"
}

# İsimden base email üret: ilk harf + soyisim (hepsi küçük)
base_email_from_name() {
  local name="$1"
  local -a words=()
  local first_word last_word first_initial base

  # baştaki ve sondaki boşlukları kırp
  name="${name#"${name%%[![:space:]]*}"}"
  name="${name%"${name##*[![:space:]]}"}"

  read -r -a words <<< "$name"
  if [ "${#words[@]}" -eq 0 ]; then
    printf ''
    return
  fi

  first_word="${words[0]}"
  last_word="${words[${#words[@]}-1]}"

  first_initial="${first_word:0:1}"
  base="${first_initial}${last_word}"
  base=${base,,}  # tamamını küçük

  printf '%s' "$base"
}

# === 1. GEÇİŞ: base email’leri say ===
for (( i=1; i<${#lines[@]}; i++ )); do   # 0: header
  line="$(strip_cr "${lines[$i]}")"
  [ -z "$line" ] && continue

  # İlk üç sütun: id,location_id,name
  IFS=',' read -r id location name rest <<< "$line"

  # location_id sakla
  loc_by_idx[$i]="$location"

  # isim formatını düzelt
  proper_name="$(to_proper_case "$name")"
  newname_by_idx[$i]="$proper_name"

  # base email hesapla
  base="$(base_email_from_name "$proper_name")"
  base_by_index[$i]="$base"

  if [ -n "$base" ]; then
    base_count["$base"]=$(( ${base_count["$base"]:-0} + 1 ))
  fi
done

# === 2. GEÇİŞ: accounts_new.csv oluştur ===
{
  # Header satırı
  header="$(strip_cr "${lines[0]}")"
  echo "$header"

  for (( i=1; i<${#lines[@]}; i++ )); do
    line="$(strip_cr "${lines[$i]}")"
    [ -z "$line" ] && { echo; continue; }

    # İlk üç sütunu yine ayır
    IFS=',' read -r id location name rest <<< "$line"

    # line = id,location,name,title,email,department
    prefix="${id},${location},${name},"
    title_and_others="${line#"$prefix"}"

    # son sütun: department
    department="${title_and_others##*,}"
    tmp="${title_and_others%,*}"

    # sondan ikinci: eski email
    old_email="${tmp##*,}"
    # geriye kalan: title
    title="${tmp%,*}"

    proper_name="${newname_by_idx[$i]}"
    base="${base_by_index[$i]}"
    loc="${loc_by_idx[$i]}"

    # email local part hesapla
    new_email=""
    if [ -n "$base" ]; then
      count=${base_count[$base]:-0}
      if [ "$count" -gt 1 ]; then
        local_part="${base}${loc}"
      else
        local_part="$base"
      fi
      new_email="${local_part}@abc.com"
    fi

    # Yeni satırı yaz
    printf '%s,%s,%s,%s,%s,%s\n' \
      "$id" "$loc" "$proper_name" "$title" "$new_email" "$department"
  done
} > "$output"

echo "Created: $output"

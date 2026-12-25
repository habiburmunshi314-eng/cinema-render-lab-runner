#!/usr/bin/env bash
# Generic private transport only. Never upload render data as public Actions artifacts.
set -euo pipefail
umask 077
export GH_PROMPT_DISABLED=1
: "${LAB_REPO:=habiburmunshi314-eng/content-factory-lab}"
: "${GITHUB_RUN_ID:?missing run identifier}"
: "${LAB_REF:?missing pinned lab commit}"
[[ "$GITHUB_RUN_ID" =~ ^[0-9]+$ && "$LAB_REF" =~ ^[0-9a-f]{40}$ ]] || { echo "Invalid pinned run coordinates" >&2; exit 2; }
TAG="ms50-secure-${GITHUB_RUN_ID}"
[[ -n "${GH_TOKEN:-}" ]] || { echo "Private exchange credential unavailable" >&2; exit 2; }
[[ "$(gh api "repos/$LAB_REPO" --jq '.private' 2>/dev/null)" == true ]] || { echo "Private target verification failed" >&2; exit 3; }

validate_name() { [[ "$1" =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]{0,80}$ ]] && [[ "$1" != *..* ]]; }
create_release() {
  if ! gh release view "$TAG" -R "$LAB_REPO" >/dev/null 2>&1; then
    gh release create "$TAG" -R "$LAB_REPO" --target "$LAB_REF" --prerelease \
      --title "Private MS50 isolated render ${GITHUB_RUN_ID}" \
      --notes "Private staging, diagnostics, and verified final package for this isolated test." >/dev/null
  fi
  verify_release
}
verify_release() {
  # The tag is isolated per run; fail closed if it does not resolve to this exact SHA.
  actual="$(gh api "repos/$LAB_REPO/commits/$TAG" --jq '.sha')"
  [[ "$actual" == "$LAB_REF" ]] || { echo "Private staging release has wrong target" >&2; exit 4; }
}
put_file() {
  local name="$1" src="$2" tmp cleanup
  validate_name "$name" && [[ -f "$src" && ! -L "$src" ]] || { echo "Invalid private exchange input" >&2; exit 4; }
  if [[ ! -s "$src" ]]; then
    if [[ "$name" == *-log ]]; then
      echo "No diagnostic output; skipping empty log."
      return 0
    fi
    echo "Empty private exchange payload rejected" >&2
    exit 4
  fi
  tmp="$(mktemp -d)"
  printf -v cleanup 'rm -rf -- %q' "$tmp"
  trap "$cleanup" EXIT
  # Individual release assets are limited in size; use fixed chunk names and a manifest.
  split -b 500M -d -a 4 -- "$src" "$tmp/$name.part-"
  (cd "$tmp" && sha256sum -- "$name".part-* > "$name.sha256")
  # Upload manifest LAST. Incomplete assets are never considered valid.
  gh release upload "$TAG" "$tmp/$name".part-* -R "$LAB_REPO" --clobber >/dev/null
  gh release upload "$TAG" "$tmp/$name.sha256" -R "$LAB_REPO" --clobber >/dev/null
  rm -rf "$tmp"; trap - EXIT
}
get_file() {
  local name="$1" dst="$2" tmp cleanup
  validate_name "$name" || exit 4
  tmp="$(mktemp -d)"
  printf -v cleanup 'rm -rf -- %q' "$tmp"
  trap "$cleanup" EXIT
  gh release download "$TAG" -R "$LAB_REPO" --pattern "$name.sha256" --dir "$tmp" >/dev/null
  # Verify exact ordered names, safe relative paths and hashes before downloading.
  python3 - "$tmp/$name.sha256" "$name" <<'PY'
import pathlib,re,sys
p,name=sys.argv[1:]
lines=pathlib.Path(p).read_text().splitlines()
if not lines: raise SystemExit("Empty manifest")
for i,line in enumerate(lines):
    if not re.fullmatch(r"[a-f0-9]{64}  "+re.escape(name)+r"\.part-"+f"{i:04d}",line):
        raise SystemExit("Invalid private exchange manifest")
PY
  while read -r digest part; do
    gh release download "$TAG" -R "$LAB_REPO" --pattern "$part" --dir "$tmp" >/dev/null
  done < "$tmp/$name.sha256"
  (cd "$tmp" && sha256sum --check --strict -- "$name.sha256" >/dev/null)
  mkdir -p "$(dirname "$dst")"
  # The validated manifest controls ordering; stale chunks cannot enter the archive.
  : > "$dst.partial"
  while read -r digest part; do cat -- "$tmp/$part" >> "$dst.partial"; done < "$tmp/$name.sha256"
  mv -- "$dst.partial" "$dst"
  rm -rf "$tmp"; trap - EXIT
}
case "${1:-}" in
  create) create_release ;;
  put) [[ $# == 3 ]] || exit 2; create_release; put_file "$2" "$3" ;;
  get) [[ $# == 3 ]] || exit 2; verify_release; get_file "$2" "$3" ;;
  publish) [[ $# == 2 && -f "$2" && -s "$2" && ! -L "$2" ]] || exit 2; verify_release
    if [[ "$(stat -c%s "$2")" -lt 1900000000 ]]; then
      gh release upload "$TAG" "$2" -R "$LAB_REPO" --clobber >/dev/null
    else
      put_file "$(basename "$2")" "$2"
    fi ;;
  *) echo "Usage: private exchange create|put|get|publish" >&2; exit 2 ;;
esac

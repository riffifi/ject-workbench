#!/usr/bin/env bash
# Real Workbench processes, Qt offscreen. Run after ject install --locked.
set -euo pipefail
cd "$(dirname "$0")/.."
export QT_QPA_PLATFORM=offscreen
ject=${JECT_BIN:-ject}
dir=$(mktemp -d)
owner=
cleanup() {
    if [[ -n "$owner" ]]; then kill -KILL "$owner" 2>/dev/null || true; wait "$owner" 2>/dev/null || true; fi
    rm -rf -- "$dir"
}
trap cleanup EXIT
mkdir "$dir/data"
ln -s data "$dir/alias"
note="$dir/data/workspace.json"
printf '%s\n' '{"version":1,"next_id":1,"notes":[]}' > "$note"
ln -s data/workspace.json "$dir/file-link"
cp "$note" "$dir/original"
sidecar() { local hash; hash=$(printf "%s" "${1##*/}" | sha256sum); printf "%s/.%s.jqt-lock\n" "${1%/*}" "${hash%% *}"; }
note_lock=$(sidecar "$note")
open() { timeout 10 "$ject" run -- --workspace-smoke "$1"; }
locked() {
    local rc=0
    open "$1" > "$dir/probe.log" 2>&1 || rc=$?
    [[ "$rc" -ne 0 && "$rc" -ne 124 ]] && grep -q 'workspace is already open' "$dir/probe.log" || {
        cat "$dir/probe.log" >&2
        echo "Expected contention on $1" >&2
        return 1
    }
}
start() {
    "$ject" run -- "$1" > "$dir/owner.log" 2>&1 &
    owner=$!
    for _ in {1..100}; do
        if [[ -f "$2" ]] && cmp -s <(printf '%s\n' "$owner") <(head -n 1 "$2"); then return; fi
        kill -0 "$owner" 2>/dev/null || break
        sleep 0.05
    done
    cat "$dir/owner.log" >&2
    echo "Workbench did not acquire $2" >&2
    return 1
}
crash() {
    kill -KILL "$owner"
    wait "$owner" 2>/dev/null || true
    owner=
}
# A normal GUI ready/close cycle should leave no lock.
open "$note"
[[ ! -e "$note_lock" ]]
start "$note" "$note_lock"
locked "$note"
locked "$dir/alias/workspace.json"
locked "$dir/file-link"
open "$dir/data/other.json"
cmp "$note" "$dir/original"
[[ -L "$dir/file-link" ]]
crash
# A killed owner leaves the file but not a live lock.
[[ -e "$note_lock" ]]
open "$note"
[[ ! -e "$note_lock" ]]
cmp "$note" "$dir/original"

# A not-yet-created workspace must also resolve through a symlinked parent.
fresh="$dir/data/not-yet.json"
fresh_lock=$(sidecar "$fresh")
start "$dir/alias/not-yet.json" "$fresh_lock"
locked "$fresh"
[[ ! -e "$fresh" ]]
crash
open "$fresh"
[[ ! -e "$fresh" && ! -e "$fresh_lock" ]]
echo "Workbench workspace lock regression passed"

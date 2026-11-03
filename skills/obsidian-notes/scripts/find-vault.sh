#!/bin/sh
# Print the absolute path of the user's Obsidian vault (macOS and Linux).
#
# Lookup order:
#   1. $OBSIDIAN_VAULT (must be an existing directory; no fallback if it is not)
#   2. Obsidian's own vault registry (obsidian.json), matched by vault name
#   3. The official Obsidian CLI: obsidian vault=<name> vault info=path
#
# The vault name defaults to "obsidian-vault" and can be overridden with
# $OBSIDIAN_VAULT_NAME. Obsidian names a vault after its folder.
#
# Output: the vault path on stdout, the lookup source on stderr.
# Exit codes: 0 found, 1 not found, 2 ambiguous or misconfigured.

set -u

NAME="${OBSIDIAN_VAULT_NAME:-obsidian-vault}"
CLI_TIMEOUT="${OBSIDIAN_CLI_TIMEOUT:-10}"

say() { printf 'find-vault: %s\n' "$*" >&2; }

case "$CLI_TIMEOUT" in
    '' | *[!0-9]* | ????*)
        say "OBSIDIAN_CLI_TIMEOUT must be 0 to 999 seconds, got '$CLI_TIMEOUT'."
        exit 2
        ;;
esac

found() {
    say "vault found via $1"
    printf '%s\n' "$2"
    exit 0
}

# 1. Explicit override.
if [ -n "${OBSIDIAN_VAULT:-}" ]; then
    if [ -d "$OBSIDIAN_VAULT" ]; then
        found "OBSIDIAN_VAULT" "$(cd "$OBSIDIAN_VAULT" && pwd -P)"
    fi
    say "OBSIDIAN_VAULT is set to '$OBSIDIAN_VAULT', which is not a directory."
    say "Fix or unset OBSIDIAN_VAULT; no other lookup is attempted."
    exit 2
fi

# 2. Obsidian's vault registry. Parsed with a real JSON parser when one is
#    available (JavaScript for Automation on macOS, python3 elsewhere). The
#    last-resort sed parser cannot decode \uXXXX escapes or escaped quotes;
#    such entries simply fail the directory check below.
registry_paths() {
    if [ "$(uname -s)" = "Darwin" ] && command -v osascript >/dev/null 2>&1; then
        osascript -l JavaScript -e '
function run(argv) {
  var text = $.NSString.stringWithContentsOfFileEncodingError(
    argv[0], $.NSUTF8StringEncoding, null);
  if (!text || text.isNil()) { throw new Error("unreadable"); }
  var vaults = JSON.parse(text.js).vaults || {};
  return Object.keys(vaults).map(function (k) { return vaults[k].path || ""; })
    .join("\n");
}' "$1" 2>/dev/null
        return
    fi
    if command -v python3 >/dev/null 2>&1; then
        python3 -I -c '
import json, sys
with open(sys.argv[1], encoding="utf-8") as handle:
    vaults = json.load(handle).get("vaults") or {}
for entry in vaults.values():
    print(entry.get("path") or "")
' "$1" 2>/dev/null
        return
    fi
    grep -o '"path"[[:space:]]*:[[:space:]]*"[^"]*"' "$1" 2>/dev/null |
        sed -e 's/^"path"[[:space:]]*:[[:space:]]*"//' -e 's/"$//' \
            -e 's#\\/#/#g' -e 's#\\\\#\\#g'
}

newline='
'
for registry in \
    "$HOME/Library/Application Support/obsidian/obsidian.json" \
    "${XDG_CONFIG_HOME:-$HOME/.config}/obsidian/obsidian.json" \
    "$HOME/.var/app/md.obsidian.Obsidian/config/obsidian/obsidian.json"; do
    [ -f "$registry" ] || continue
    if ! paths="$(registry_paths "$registry")"; then
        say "could not parse $registry"
        continue
    fi
    matches=""
    count=0
    while IFS= read -r vault_path; do
        [ -n "$vault_path" ] || continue
        [ "$(basename "$vault_path")" = "$NAME" ] || continue
        [ -d "$vault_path" ] || continue
        matches="$matches$vault_path$newline"
        count=$((count + 1))
    done <<EOF
$paths
EOF
    if [ "$count" -eq 1 ]; then
        found "$registry" "${matches%"$newline"}"
    fi
    if [ "$count" -gt 1 ]; then
        say "more than one vault named '$NAME' in $registry:"
        printf '%s' "$matches" | sed 's/^/  /' >&2
        say "set OBSIDIAN_VAULT to the one you want."
        exit 2
    fi
done

# 3. Official Obsidian CLI (needs the app running and the CLI setting enabled).
if command -v obsidian >/dev/null 2>&1; then
    tmp="$(mktemp "${TMPDIR:-/tmp}/find-vault.XXXXXX")" || tmp=""
    if [ -n "$tmp" ]; then
        obsidian "vault=$NAME" vault info=path >"$tmp" 2>/dev/null &
        pid=$!
        waited=0
        timed_out=0
        while kill -0 "$pid" 2>/dev/null; do
            if [ "$waited" -ge "$CLI_TIMEOUT" ]; then
                timed_out=1
                kill "$pid" 2>/dev/null
                sleep 1
                kill -9 "$pid" 2>/dev/null
                say "obsidian CLI did not answer within ${CLI_TIMEOUT}s."
                break
            fi
            sleep 1
            waited=$((waited + 1))
        done
        wait "$pid" 2>/dev/null
        status=$?
        cli_path="$(head -n 1 "$tmp" | tr -d '\r')"
        rm -f "$tmp"
        if [ "$timed_out" -eq 0 ] && [ "$status" -eq 0 ] &&
            [ -n "$cli_path" ] && [ -d "$cli_path" ]; then
            found "obsidian CLI" "$cli_path"
        fi
    fi
fi

say "no Obsidian vault named '$NAME' was found."
say "Set OBSIDIAN_VAULT to the vault's absolute path, or OBSIDIAN_VAULT_NAME"
say "if the vault folder has a different name."
exit 1

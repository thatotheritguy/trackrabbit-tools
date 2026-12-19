#!/usr/bin/env bash
# Log in to Track Rabbit and save a personal API token for pull.py and the
# trackrabbit skill. Same job as ../reports/get_token.py,
# with no Python needed.
#
# Prompts for email and password, logs in (session cookie), calls
# POST /User/tokens, and writes the new token to ~/.config/trackrabbit/token
# (chmod 600), or with --keychain (macOS) to the login Keychain as service
# "trackrabbit". The token is never printed.
#
# Usage:
#   ./get_token.sh [--env prod|dev2] [--name "Track Rabbit tools"] [--keychain]
#
# Needs bash 3.2+ and curl (both stock on macOS and Linux). JSON is read with
# jq if installed, else macOS plutil, else python3.
set -euo pipefail

TOKEN_FILE="$HOME/.config/trackrabbit/token"
KEYCHAIN_SERVICE=trackrabbit
env=prod
keychain=
name="Track Rabbit tools ($(hostname -s 2>/dev/null || hostname))"

while [ $# -gt 0 ]; do
    case "$1" in
        --env) env="${2:?--env needs prod or dev2}"; shift 2 ;;
        --name) name="${2:?--name needs a value}"; shift 2 ;;
        --keychain) keychain=1; shift ;;
        -h|--help) sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "Unknown argument: $1" >&2; exit 2 ;;
    esac
done
case "$env" in
    prod) base="https://www.trackrabbit.com/api" ;;
    dev2) base="https://www.dev2.trackrabbit.com/api" ;;
    *) echo "--env must be prod or dev2" >&2; exit 2 ;;
esac
if [ -n "$keychain" ] && ! command -v security >/dev/null 2>&1; then
    echo "--keychain needs macOS (the 'security' command)" >&2; exit 2
fi

# json_get PATH: print the value at a dotted path (e.g. response.token,
# errors.0) from the JSON on stdin; print nothing if it is missing or null.
json_get() {
    if command -v jq >/dev/null 2>&1; then
        jq -r --arg p "$1" 'getpath($p | split(".") | map(tonumber? // .)) // empty | if type == "string" then . else tojson end'
    elif command -v plutil >/dev/null 2>&1; then
        local in; in=$(cat)
        printf '%s' "$in" | plutil -extract "$1" raw -o - - 2>/dev/null \
            || printf '%s' "$in" | plutil -extract "$1" json -o - - 2>/dev/null || true
    elif command -v python3 >/dev/null 2>&1; then
        python3 -c '
import json, sys
v = json.load(sys.stdin)
for k in sys.argv[1].split("."):
    try:
        v = v[int(k)] if isinstance(v, list) else v[k]
    except (KeyError, IndexError, ValueError, TypeError):
        sys.exit()
if v is not None:
    print(v if isinstance(v, str) else json.dumps(v))' "$1"
    else
        echo "Need jq, plutil (macOS) or python3 to read JSON" >&2; exit 1
    fi
}

# json_str VALUE: VALUE as a JSON string literal.
json_str() {
    local s=$1
    s=${s//\\/\\\\}; s=${s//\"/\\\"}
    s=${s//$'\t'/\\t}; s=${s//$'\n'/\\n}; s=${s//$'\r'/\\r}
    printf '"%s"' "$s"
}

jar=$(mktemp "${TMPDIR:-/tmp}/trackrabbit.XXXXXX")
trap 'rm -f "$jar"' EXIT

# post PATH: POST the JSON body from stdin (keeps the password out of `ps`).
post() {
    local out code
    out=$(curl -sS -w '\n%{http_code}' -b "$jar" -c "$jar" -X POST \
        -H 'Content-Type: application/json' -H 'Accept: application/json' \
        --data-binary @- "$base$1")
    code=${out##*$'\n'}; out=${out%$'\n'*}
    if [ "${code:0:1}" != 2 ]; then
        echo "POST $1 -> HTTP $code: ${out:0:300}" >&2; exit 1
    fi
    printf '%s' "$out"
}

printf 'Track Rabbit email: '; IFS= read -r email
printf 'Password: '; IFS= read -rs password; echo

login=$(printf '{"email":%s,"password":%s,"rememberMe":false}' "$(json_str "$email")" "$(json_str "$password")" | post /User/login)
unset password
err=$(printf '%s' "$login" | json_get errors.0)
if [ -n "$err" ] || [ -z "$(printf '%s' "$login" | json_get response)" ] || [ "$(printf '%s' "$login" | json_get response)" = false ]; then
    echo "Login failed: ${err:-no response}" >&2; exit 1
fi

gen=$(printf '{"name":%s}' "$(json_str "$name")" | post /User/tokens)
token=$(printf '%s' "$gen" | json_get response.token)
if [ -z "$token" ]; then
    echo "Token not returned: $(printf '%s' "$gen" | json_get errors.0)" >&2; exit 1
fi

prefix=$(printf '%s' "$gen" | json_get response.tokenPrefix)
if [ -n "$keychain" ]; then
    case "$token" in *[!A-Za-z0-9._~+/=-]*) echo "Unexpected characters in token; not saved" >&2; exit 1 ;; esac
    # security -i reads the command from stdin, so the token never appears in `ps`.
    printf 'add-generic-password -U -a "%s" -s %s -l "Track Rabbit API token" -w "%s"\n' \
        "$USER" "$KEYCHAIN_SERVICE" "$token" | security -i >/dev/null
    security find-generic-password -s "$KEYCHAIN_SERVICE" >/dev/null 2>&1 \
        || { echo "Keychain save failed" >&2; exit 1; }
    echo "Saved token '$name' (prefix $prefix) to the Keychain (service $KEYCHAIN_SERVICE)"
    if [ -f "$TOKEN_FILE" ]; then
        echo "Note: $TOKEN_FILE also exists and is read first; delete it to use the Keychain token."
    fi
else
    mkdir -p "$(dirname "$TOKEN_FILE")"; chmod 700 "$(dirname "$TOKEN_FILE")"
    (umask 077; printf '%s\n' "$token" > "$TOKEN_FILE")
    chmod 600 "$TOKEN_FILE"
    echo "Saved token '$name' (prefix $prefix) to $TOKEN_FILE"
fi

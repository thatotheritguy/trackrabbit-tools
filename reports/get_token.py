#!/usr/bin/env python3
"""Log in to Track Rabbit and save a personal API token for pull.py.

Prompts for email and password, logs in (session cookie), calls
POST /User/tokens, and writes the new token to ~/.config/trackrabbit/token
(chmod 600), or with --bws to Bitwarden Secrets Manager instead. The token is
never printed.

Usage:
  ./get_token.py [--env prod|dev2] [--name "Track Rabbit tools"]
  ./get_token.py --bws <project-id> [--bws-key TRACKRABBIT_API_KEY]

--bws needs the bws CLI and BWS_ACCESS_TOKEN (a machine account with write
access to the project). It creates the secret, or updates it if the key already
exists in the project. Then run the tools with the token injected:
  bws run --project-id <project-id> -- python reports/pull.py ...

Stdlib only.
"""
import argparse
import getpass
import http.cookiejar
import json
import os
import shutil
import socket
import subprocess
import sys
import urllib.error
import urllib.request

from pull import BASES, TOKEN_FILE


def post(opener, url, data):
    req = urllib.request.Request(url, data=json.dumps(data).encode(), method="POST", headers={
        "Content-Type": "application/json",
        "Accept": "application/json",
    })
    try:
        with opener.open(req, timeout=60) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        sys.exit(f"POST {url} -> HTTP {e.code}: {e.read().decode(errors='replace')[:300]}")


def save_to_bws(token, project, key, note):
    """Create or update secret `key` in bws project `project`. Never prints the value."""
    bws = shutil.which("bws")
    if not bws:
        sys.exit("bws CLI not found: install Bitwarden Secrets Manager CLI (https://bitwarden.com/help/secrets-manager-cli/)")
    if not os.environ.get("BWS_ACCESS_TOKEN"):
        sys.exit("BWS_ACCESS_TOKEN is not set (machine account access token with write access to the project)")

    def run(*args):
        # bws echoes the secret (value included) as JSON: capture it, never print it.
        r = subprocess.run([bws, *args, "--output", "json"], capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"bws {args[0]} {args[1]} failed: {r.stderr.strip()[:300]}")
        return json.loads(r.stdout or "null")

    existing = [x for x in run("secret", "list", project) if x.get("key") == key]
    if len(existing) > 1:
        sys.exit(f"{len(existing)} secrets named {key} in that project; remove the extras first")
    # ponytail: bws only takes the value as an argument, so it is briefly visible in the
    # process list to other local users/admins. Fine on a single-user machine.
    if existing:
        sid = run("secret", "edit", "--value", token, "--note", note, existing[0]["id"])["id"]
        return "updated", sid
    return "created", run("secret", "create", "--note", note, "--", key, token, project)["id"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--env", choices=BASES, default="prod")
    ap.add_argument("--bws", metavar="PROJECT_ID", help="save to this Bitwarden Secrets Manager project instead of the file")
    ap.add_argument("--bws-key", default="TRACKRABBIT_API_KEY", help="secret name in bws (default TRACKRABBIT_API_KEY)")
    ap.add_argument("--name", default=f"Track Rabbit tools ({socket.gethostname()})", help="token label in Track Rabbit")
    args = ap.parse_args()
    base = BASES[args.env]

    email = input("Track Rabbit email: ").strip()
    password = getpass.getpass("Password: ")

    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    login = post(opener, base + "/User/login", {"email": email, "password": password, "rememberMe": False})
    if login.get("errors") or not login.get("response"):
        sys.exit(f"Login failed: {login.get('errors')}")

    gen = post(opener, base + "/User/tokens", {"name": args.name})
    token = (gen.get("response") or {}).get("token")
    if not token:
        sys.exit(f"Token not returned: {gen.get('errors')}")

    prefix = gen["response"].get("tokenPrefix")
    if args.bws:
        action, sid = save_to_bws(token, args.bws, args.bws_key, f"Track Rabbit API token '{args.name}' ({args.env})")
        print(f"Saved token '{args.name}' (prefix {prefix}) to bws: {action} secret {args.bws_key} ({sid})")
        print(f"Use it with: bws run --project-id {args.bws} -- python reports/pull.py ...")
        return

    os.makedirs(os.path.dirname(TOKEN_FILE), mode=0o700, exist_ok=True)
    fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(token + "\n")
    print(f"Saved token '{args.name}' (prefix {gen['response'].get('tokenPrefix')}) to {TOKEN_FILE}")


if __name__ == "__main__":
    main()

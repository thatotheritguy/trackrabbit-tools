#!/usr/bin/env python3
"""Log in to Track Rabbit and save a personal API token for pull.py.

Prompts for email and password, logs in (session cookie), calls
POST /User/tokens, and writes the new token to ~/.config/trackrabbit/token
(chmod 600). The token is never printed.

Usage:
  ./get_token.py [--env prod|dev2] [--name "Track Rabbit tools"]

Stdlib only.
"""
import argparse
import getpass
import http.cookiejar
import json
import os
import socket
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--env", choices=BASES, default="prod")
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

    os.makedirs(os.path.dirname(TOKEN_FILE), mode=0o700, exist_ok=True)
    fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(token + "\n")
    print(f"Saved token '{args.name}' (prefix {gen['response'].get('tokenPrefix')}) to {TOKEN_FILE}")


if __name__ == "__main__":
    main()

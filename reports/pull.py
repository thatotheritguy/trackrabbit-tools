#!/usr/bin/env python3
"""Pull an organization's event data from the Track Rabbit API for reporting.

Flow:
  1) list the org's events   2) org reports over the date range
  3) per event: details, run groups, roster

Writes one CSV per table plus a SQLite database (trackrabbit.db) with the same
tables, and the raw JSON of every call under raw/.

Usage:
  export TRACKRABBIT_API_KEY=...   # personal API token, needs org admin rights
  ./pull.py --start 2026-01-01 --end 2027-01-01 [--org <organization-uuid>]

--org defaults to TRACKRABBIT_ORG, else the one organization your login
administers (if you administer several, it lists them and asks for --org).

Stdlib only. Read-only: every call is a GET.
"""
import argparse
import csv
import datetime as dt
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASES = {
    "prod": "https://www.trackrabbit.com/api",
    "dev2": "https://www.dev2.trackrabbit.com/api",
}
PAGE_SIZE = 500
TOKEN_FILE = os.path.expanduser("~/.config/trackrabbit/token")
KEYCHAIN_SERVICE = "trackrabbit"  # macOS Keychain / Windows Credential Manager / Linux keyring entry (mac/, windows/, linux/get_token)


def resolve_org(api, org=None):
    """--org, else TRACKRABBIT_ORG, else the single org this login administers; exits listing them if several."""
    org = org or os.environ.get("TRACKRABBIT_ORG")
    if org:
        return org
    me = api.get("/User/me")
    admin = me.get("organizationsWhereAdmin") or []
    if len(admin) == 1:
        return admin[0]
    names = {o["id"]: o.get("name") for o in api.get(f"/User/{me['id']}/organizations") or []}
    lines = "\n".join(f"  {i}  {names.get(i, '')}" for i in admin)
    sys.exit(f"Your login administers {len(admin)} organizations; pass --org <id> or set TRACKRABBIT_ORG:\n{lines}"
             if admin else "Your login is not an admin of any Track Rabbit organization.")


def load_token():
    """TRACKRABBIT_API_KEY, else TOKEN_FILE, else the macOS Keychain, Windows Credential Manager or Linux keyring (Secret Service); None if none is set."""
    token = os.environ.get("TRACKRABBIT_API_KEY")
    if not token and os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE) as f:
            token = f.read().strip()
    if not token and sys.platform == "darwin":
        r = subprocess.run(["security", "find-generic-password", "-s", KEYCHAIN_SERVICE, "-w"],
                           capture_output=True, text=True)
        token = r.stdout.strip() if r.returncode == 0 else None
    if not token and sys.platform == "win32":
        token = read_wincred(KEYCHAIN_SERVICE)
    if not token and sys.platform.startswith("linux") and shutil.which("secret-tool"):
        r = subprocess.run(["secret-tool", "lookup", "service", KEYCHAIN_SERVICE],
                           capture_output=True, text=True)
        token = r.stdout.strip() if r.returncode == 0 else None
    return token or None


def read_wincred(target):
    """Secret of a Windows Credential Manager generic credential (UTF-16 blob), or None."""
    import ctypes
    from ctypes import wintypes

    class CREDENTIAL(ctypes.Structure):
        _fields_ = [("Flags", wintypes.DWORD), ("Type", wintypes.DWORD),
                    ("TargetName", wintypes.LPWSTR), ("Comment", wintypes.LPWSTR),
                    ("LastWritten", wintypes.FILETIME), ("CredentialBlobSize", wintypes.DWORD),
                    ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)), ("Persist", wintypes.DWORD),
                    ("AttributeCount", wintypes.DWORD), ("Attributes", ctypes.c_void_p),
                    ("TargetAlias", wintypes.LPWSTR), ("UserName", wintypes.LPWSTR)]

    advapi = ctypes.WinDLL("advapi32")
    advapi.CredReadW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                                 ctypes.POINTER(ctypes.POINTER(CREDENTIAL))]
    advapi.CredReadW.restype = wintypes.BOOL
    advapi.CredFree.argtypes = [ctypes.c_void_p]
    cred = ctypes.POINTER(CREDENTIAL)()
    if not advapi.CredReadW(target, 1, 0, ctypes.byref(cred)):  # 1 = CRED_TYPE_GENERIC
        return None
    try:
        c = cred.contents
        return ctypes.string_at(c.CredentialBlob, c.CredentialBlobSize).decode("utf-16-le").strip() or None
    finally:
        advapi.CredFree(cred)


class Api:
    def __init__(self, base, token, raw_dir):
        self.base = base.rstrip("/")
        self.token = token
        self.raw_dir = raw_dir

    def get(self, path, raw_name=None, **params):
        """GET a path; return the payload with any {"response": ...} wrapper removed."""
        params = {k: v for k, v in params.items() if v is not None}
        url = self.base + path + ("?" + urllib.parse.urlencode(params) if params else "")
        req = urllib.request.Request(url, headers={
            # Authorization: Bearer is silently ignored - the token must go in x-api-key
            "x-api-key": self.token,
            "Accept": "application/json",
        })
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=120) as resp:
                    body = json.load(resp)
                break
            except urllib.error.HTTPError as e:
                if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                    time.sleep(2 ** attempt * 2)
                    continue
                detail = e.read().decode(errors="replace")[:500]
                raise SystemExit(f"GET {url} -> HTTP {e.code}: {detail}")
        if raw_name:
            with open(os.path.join(self.raw_dir, raw_name + ".json"), "w") as f:
                json.dump(body, f, indent=1)
        if isinstance(body, dict) and "response" in body:
            if body.get("errors"):
                print(f"  warning: {path} returned errors: {body['errors']}", file=sys.stderr)
            return body["response"]
        return body  # some endpoints return a bare array

    def get_all_pages(self, path, **params):
        """Page through a list endpoint. Paging is 0-indexed (page=1 skips the first page)."""
        rows, page = [], 0
        while True:
            batch = self.get(path, page=page, pageSize=PAGE_SIZE, **params)
            if isinstance(batch, dict):  # search-results shape: {results, total, hasMore, ...}
                rows += batch.get("results") or []
                if not batch.get("hasMore"):
                    return rows
            else:
                rows += batch or []
                if len(batch or []) < PAGE_SIZE:
                    return rows
            page += 1


def flatten(row):
    """Make a JSON object CSV/SQLite-friendly: scalar lists joined, nested objects as JSON."""
    out = {}
    for k, v in row.items():
        if isinstance(v, list) and all(not isinstance(x, (dict, list)) for x in v):
            out[k] = "; ".join("" if x is None else str(x) for x in v)
        elif isinstance(v, (dict, list)):
            out[k] = json.dumps(v)
        elif isinstance(v, bool):
            out[k] = int(v)
        else:
            out[k] = v
    return out


def write_table(out_dir, db, name, rows):
    rows = [flatten(r) for r in rows]
    cols = list(dict.fromkeys(k for r in rows for k in r))
    with open(os.path.join(out_dir, name + ".csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    db.execute(f'DROP TABLE IF EXISTS "{name}"')
    if cols:
        db.execute(f'CREATE TABLE "{name}" ({", ".join(f"[{c}]" for c in cols)})')
        db.executemany(
            f'INSERT INTO "{name}" VALUES ({", ".join("?" * len(cols))})',
            [[r.get(c) for c in cols] for r in rows],
        )
    print(f"  {name}: {len(rows)} rows")


def parse_date(s):
    for fmt in ("%Y-%m-%d", "%m-%d-%Y"):
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    raise argparse.ArgumentTypeError(f"bad date {s!r}; use YYYY-MM-DD or MM-DD-YYYY")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--org", help="organization ID (uuid); default TRACKRABBIT_ORG or your only admin org")
    ap.add_argument("--start", required=True, type=parse_date, help="first day, inclusive")
    ap.add_argument("--end", required=True, type=parse_date, help="last day, EXCLUSIVE (API convention)")
    ap.add_argument("--env", choices=BASES, default="prod", help="prod or dev2 (dev2 needs its own token)")
    ap.add_argument("--out", help="output folder (default: data/<org>_<start>_<end>)")
    ap.add_argument("--skip-rosters", action="store_true", help="skip per-event details/run groups/rosters")
    args = ap.parse_args()

    token = load_token()
    if not token:
        sys.exit(f"Set TRACKRABBIT_API_KEY, put your personal API token in {TOKEN_FILE}, "
                 "or run mac/get_token.sh --keychain (macOS) or windows/get_token.ps1 (Windows).")

    api = Api(BASES[args.env], token, None)
    # An ignored/invalid token runs anonymous instead of failing, so check explicitly
    if api.get("/User/loggedIn") is not True:
        sys.exit("Token was not accepted (/User/loggedIn is not true). Check TRACKRABBIT_API_KEY / --env.")
    org = resolve_org(api, args.org)

    out = args.out or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data",
                                   f"{org}_{args.start}_{args.end}")
    api.raw_dir = os.path.join(out, "raw")
    os.makedirs(api.raw_dir, exist_ok=True)

    db = sqlite3.connect(os.path.join(out, "trackrabbit.db"))
    rng = {"startDate": args.start.strftime("%m-%d-%Y"), "endDate": args.end.strftime("%m-%d-%Y")}

    print("1) events")
    events = {}
    for kind in ("past", "ongoing", "upcoming", "cancelled"):
        for ev in api.get_all_pages(f"/Organization/manage/{org}/events/{kind}"):
            start = (ev.get("startDate") or "")[:10]
            if str(args.start) <= start < str(args.end):
                events.setdefault(ev["id"], {**ev, "listing": kind})
    write_table(out, db, "events", events.values())

    print("2) org reports")
    reports = {
        "report_registration_count": f"/Organization/{org}/report/event/registrationCount",
        "report_rungroup_count": f"/Organization/{org}/report/rungroupCount",
        "report_transactions": f"/Organization/{org}/report/transactions",
        "report_registrants": f"/Organization/{org}/report/registrants",
        "report_attendance": f"/Organization/{org}/report/attendance",
        "report_membership_transactions": f"/Organization/{org}/report/membershipTransactions",
    }
    for name, path in reports.items():
        write_table(out, db, name, api.get(path, raw_name=name, **rng) or [])

    if not args.skip_rosters:
        print(f"3) per-event details for {len(events)} events")
        details, run_groups, roster = [], [], []
        for i, eid in enumerate(events, 1):
            print(f"  [{i}/{len(events)}] {events[eid].get('name')}")
            d = api.get(f"/Event/{eid}", raw_name=f"event_{eid}")
            if d:
                details.append(d)
            for rg in api.get(f"/Event/{eid}/runGroups", raw_name=f"rungroups_{eid}") or []:
                rg = {k: v for k, v in rg.items() if k != "_fees"}  # internal duplicate of fees, deeply nested
                run_groups.append({"eventId": eid, **rg})
            for r in api.get_all_pages(f"/Event/manage/{eid}/registeredDrivers"):
                r = {k: v for k, v in r.items() if k not in ("_registeredDriver", "_vehicles")}
                roster.append({"eventId": eid, **r})
        write_table(out, db, "event_details", details)
        write_table(out, db, "run_groups", run_groups)
        write_table(out, db, "roster", roster)

    db.commit()
    db.close()
    print(f"\nDone: {out}")


if __name__ == "__main__":
    main()

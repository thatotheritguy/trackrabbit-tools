#!/usr/bin/env python3
"""Read how an organization's Track Rabbit events are set up. READ-ONLY: every call is a GET.

  event_config.py list                 events (past/ongoing/upcoming) with id, date, name
  event_config.py show <event-id>      readable digest of every wizard step
  event_config.py dump <event-id|all>  raw JSON of every wizard step to --out (default ./event-config)
  event_config.py orgs                 organizations your login administers (id, name)

--org defaults to TRACKRABBIT_ORG, else the one organization your login administers.

Uses TRACKRABBIT_API_KEY, ~/.config/trackrabbit/token, the macOS Keychain, or Windows Credential Manager (see reports/get_token.py, mac/get_token.sh, windows/get_token.ps1).
Stdlib only.
"""
import argparse
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../reports"))
from pull import Api, BASES, TOKEN_FILE, load_token, resolve_org  # noqa: E402

STEPS = ["edit/steps", "create", "details", "eventDates", "registrantLogic", "runGroups", "vehicleInfo",
         "guests", "additionalQuestions", "addons", "insurance", "terms"]


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def events(api, org):
    for kind in ("past", "ongoing", "upcoming"):
        for e in api.get_all_pages(f"/Organization/manage/{org}/events/{kind}"):
            yield kind, e


def config(api, event_id):
    out = {}
    for step in STEPS:
        try:
            out[step] = api.get(f"/Event/manage/{event_id}/{step}")
        except SystemExit as err:  # some steps 404 on events that don't use them
            out[step] = {"error": str(err)[:200]}
    return out


def show(d):
    c, de, dt, rl, rg, vi, gu, aq, ad, te = (d.get(k) or {} for k in (
        "create", "details", "eventDates", "registrantLogic", "runGroups", "vehicleInfo",
        "guests", "additionalQuestions", "addons", "terms"))
    print(f"== {c.get('name')}")
    print("wizard steps:", [s["name"] for s in d.get("edit/steps") or []])
    print("create:", {k: v for k, v in c.items() if k.startswith("has") and not k.endswith("Locked")})
    print("event type:", de.get("eventType"), "| hide attendance:", de.get("hideUsersAttendance"),
          "| CTA:", de.get("ctaButtonText"), de.get("ctaButtonUrl") or "")
    print("documents:", [x.get("name") for x in de.get("documents") or []])
    print("short description:", text(de.get("shortDescription")))
    print("long description:", text(de.get("longDescription")))
    print("dates (UTC):", {k: v for k, v in dt.items() if k.endswith("Date")}, "|", dt.get("displayName"))
    print("registrant logic (non-default):",
          {k: v for k, v in rl.items() if v not in (None, False, 0, 0.0, [], "") and not k.startswith("event")
           and not k.startswith("registration")})
    print("run group options:", {k: rg.get(k) for k in ("canSelectMutlipleRunGroups", "discountAutomatedRunGroupsEnabled")},
          "auto discounts:", [(x["amount"], x["percentOff"]) for x in rg.get("discountAutomatedRunGroups") or []])
    for g in rg.get("runGroups") or []:
        fees = {f.get("membershipTypeName") or f.get("name"): f.get("fee") if not f.get("disabled") else "disabled"
                for f in g.get("fees") or []}
        print(f"  [{g.get('name')}] max={g.get('maxRegistrations')} discountable={g.get('discountable')} "
              f"classRequired={g.get('classRequired')} multiClass={g.get('allowMultipleClasses')} "
              f"verify={g.get('verificationRequired')}")
        print("     classes:", [x.get("name") if isinstance(x, dict) else x for x in g.get("classes") or []])
        print("     fees:", fees)
    print("vehicle info:", {k: v for k, v in vi.items() if v not in (None, False, 0, "", "0")})
    for t in gu.get("guestTypes") or []:
        prices = {r.get("runGroupName"): r.get("price") if r.get("canRegister", True) else "no" for r in t.get("runGroups") or []}
        print(f"guest type: {t.get('title')} | {text(t.get('description'))} | {prices}")
    for q in aq if isinstance(aq, list) else []:
        print(f"question: [{q['shortName']}] required={q['required']} | {text(q['name'])}")
    for a in ad if isinstance(ad, list) else []:
        for g in a.get("groups") or []:
            print(f"addon: {a['name']} / {g['name']}:",
                  [(p["name"], p.get("price"), p.get("quantityPerOrder")) for p in g.get("products") or []])
    print("insurance:", (d.get("insurance") or {}).get("enableInsurance"))
    print("terms: smartWaiver", te.get("smartWaiverEnabled"), "| agree", te.get("termsAgree"))
    print("  waiver text:", text(te.get("detailsText")))
    print("  supplementary:", text(te.get("supplementaryText")))
    print("  cancellation:", text(te.get("cancellationText")))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["list", "show", "dump", "orgs"])
    ap.add_argument("event", nargs="?", help="event id, or 'all' for dump")
    ap.add_argument("--out", default="event-config")
    ap.add_argument("--org", help="organization ID; default TRACKRABBIT_ORG or your only admin org")
    args = ap.parse_args()

    token = load_token()
    if not token:
        sys.exit(f"No token: run reports/get_token.py (or mac/get_token.sh, windows/get_token.ps1) to create {TOKEN_FILE}")
    api = Api(BASES["prod"], token, None)
    if api.get("/User/loggedIn") is not True:
        sys.exit("Token was not accepted - rerun reports/get_token.py (or mac/get_token.sh, windows/get_token.ps1)")

    if args.cmd == "orgs":
        me = api.get("/User/me")
        admin = set(me.get("organizationsWhereAdmin") or [])
        for o in api.get(f"/User/{me['id']}/organizations") or []:
            print(o["id"], "admin " if o["id"] in admin else "member", o.get("name"), sep="  ")
    elif args.cmd == "list":
        for kind, e in sorted(events(api, resolve_org(api, args.org)), key=lambda x: x[1].get("startDate") or ""):
            print((e.get("startDate") or "")[:10], kind.ljust(8), e["id"], e.get("name"), sep="  ")
    elif args.cmd == "show":
        show(config(api, args.event))
    else:
        os.makedirs(args.out, exist_ok=True)
        ids = [e["id"] for _, e in events(api, resolve_org(api, args.org))] if args.event == "all" else [args.event]
        for i in ids:
            with open(os.path.join(args.out, f"{i}.json"), "w") as f:
                json.dump(config(api, i), f, indent=1)
        print(f"wrote {len(ids)} event config(s) to {args.out}")


if __name__ == "__main__":
    main()

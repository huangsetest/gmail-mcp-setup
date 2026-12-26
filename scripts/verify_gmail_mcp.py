#!/usr/bin/env python3
"""Read-only verification of WorkBuddy Gmail MCP configuration and Gmail API access.

Never prints secrets, tokens, client IDs, or client secrets.
If access_token expired and refresh_token is present, refreshes and writes back credentials.json.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

HOME = os.path.expanduser("~")
MCP_JSON = os.path.join(HOME, ".workbuddy", "mcp.json")
CRED_DIR = os.path.join(HOME, ".gmail-mcp")
KEYS_FILE = os.path.join(CRED_DIR, "gcp-oauth.keys.json")
CRED_FILE = os.path.join(CRED_DIR, "credentials.json")


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def check_mcp_config():
    if not os.path.exists(MCP_JSON):
        print("FAIL mcp.json missing:", MCP_JSON)
        return False
    cfg = load_json(MCP_JSON)
    entry = cfg.get("mcpServers", {}).get("gmail")
    if not entry:
        print("FAIL mcp.json has no 'gmail' entry")
        return False
    args = entry.get("args", [])
    ok = "@gongrzhe/server-gmail-autoauth-mcp" in " ".join(args) and entry.get("disabled", False) is False
    print(("OK  " if ok else "FAIL") + " mcp.json gmail entry (disabled=%s)" % entry.get("disabled", False))
    return ok


def check_key_files():
    ok = True
    if os.path.exists(KEYS_FILE):
        keys = load_json(KEYS_FILE)
        oauth = keys.get("installed") or keys.get("web") or {}
        missing = [k for k in ("client_id", "client_secret") if k not in oauth]
        if missing:
            print("FAIL gcp-oauth.keys.json missing fields:", ", ".join(missing))
            ok = False
        else:
            print("OK  gcp-oauth.keys.json present (client fields hidden)")
    else:
        print("FAIL missing:", KEYS_FILE)
        ok = False

    if os.path.exists(CRED_FILE):
        cred = load_json(CRED_FILE)
        missing = [k for k in ("access_token", "refresh_token") if k not in cred]
        if missing:
            print("FAIL credentials.json missing fields:", ", ".join(missing))
            ok = False
        else:
            print("OK  credentials.json present (fields hidden)")
    else:
        print("FAIL missing:", CRED_FILE)
        ok = False
    return ok


def api_get(url, token):
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + token})
    return json.load(urllib.request.urlopen(req, timeout=25))


def maybe_refresh(cred):
    keys = load_json(KEYS_FILE)
    oauth = keys.get("installed") or keys.get("web") or {}
    body = urllib.parse.urlencode({
        "client_id": oauth.get("client_id", ""),
        "client_secret": oauth.get("client_secret", ""),
        "refresh_token": cred.get("refresh_token", ""),
        "grant_type": "refresh_token",
    }).encode("utf-8")
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=body)
    with urllib.request.urlopen(req, timeout=25) as resp:
        fresh = json.load(resp)
    cred["access_token"] = fresh["access_token"]
    with open(CRED_FILE, "w", encoding="utf-8") as f:
        json.dump(cred, f, indent=2)
    print("OK  access_token refreshed")
    return cred


def check_api():
    cred = load_json(CRED_FILE)
    url = "https://www.googleapis.com/gmail/v1/users/me/profile"
    try:
        profile = api_get(url, cred["access_token"])
    except urllib.error.HTTPError as exc:
        if exc.code != 401 or not cred.get("refresh_token"):
            print("FAIL Gmail API HTTP", exc.code)
            return False
        cred = maybe_refresh(cred)
        try:
            profile = api_get(url, cred["access_token"])
        except Exception as exc:
            print("FAIL Gmail API after refresh:", exc)
            return False
    print("OK  Gmail API connected")
    print("    account:", profile.get("emailAddress"))
    print("    messagesTotal:", profile.get("messagesTotal"))
    print("    scope:", cred.get("scope"))
    return True


def main():
    results = [check_mcp_config(), check_key_files()]
    if all(results) and os.path.exists(CRED_FILE):
        results.append(check_api())
    ok = all(results)
    print("\nRESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

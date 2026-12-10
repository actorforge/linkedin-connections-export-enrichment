#!/usr/bin/env python3
"""Restore company, job title and email in a LinkedIn connections export.

Reads Connections.csv from LinkedIn's "Get a copy of your data", sends the profile URLs to the
LinkedIn Profile Scraper actor on Apify and writes a copy of the file with Company, Position,
Email Address, Email Status, Headline and Lookup Status filled in.

Usage:
    export APIFY_TOKEN=your_token
    python3 enrich.py Connections.csv Connections-enriched.csv [--batch=25] [--no-email]
"""
import csv
import io
import json
import os
import sys
import time
import urllib.request

API = "https://api.apify.com/v2"
ACTOR = "actorforgehq~linkedin-profile-scraper"


def call(method, path, token, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(API + path, data=data, method=method, headers={
        "Authorization": "Bearer " + token, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def read_export(path):
    """Header and rows of the export. The notes LinkedIn puts above the header are skipped."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        lines = f.read().splitlines()
    start = next((i for i, line in enumerate(lines) if line.startswith("First Name,")), None)
    if start is None:
        sys.exit("No 'First Name,...' header found. Is this Connections.csv from LinkedIn?")
    reader = csv.DictReader(io.StringIO("\n".join(lines[start:])))
    return list(reader.fieldnames), list(reader)


def profile_key(url):
    """Public profile id from a URL, so results match rows however the URL is written."""
    url = (url or "").strip().lower().split("?")[0].rstrip("/")
    return url.split("/in/")[-1] if "/in/" in url else url


def run_batch(urls, token, include_email):
    run = call("POST", f"/acts/{ACTOR}/runs", token, {"profiles": urls, "includeEmail": include_email})["data"]
    print(f"Run {run['id']} started for {len(urls)} profile(s)", flush=True)
    while run["status"] in ("READY", "RUNNING"):
        time.sleep(30)
        run = call("GET", f"/actor-runs/{run['id']}", token)["data"]
    if run["status"] != "SUCCEEDED":
        print(f"Run {run['id']} ended as {run['status']}, keeping the rows it saved", flush=True)
    return call("GET", f"/datasets/{run['defaultDatasetId']}/items?clean=true&format=json", token)


def main():
    files = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(files) != 2:
        sys.exit(__doc__)
    token = os.environ.get("APIFY_TOKEN") or sys.exit("Set APIFY_TOKEN first (Apify Console, Settings, API & Integrations).")
    batch = int(next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--batch=")), "25"))
    include_email = "--no-email" not in sys.argv

    header, rows = read_export(files[0])
    urls = list(dict.fromkeys(r.get("URL", "").strip() for r in rows if r.get("URL", "").strip()))
    print(f"{len(rows)} rows, {len(urls)} profile URLs", flush=True)

    found = {}
    for i in range(0, len(urls), batch):
        for item in run_batch(urls[i:i + batch], token, include_email):
            found[profile_key(item.get("inputUrl") or item.get("linkedinUrl"))] = item

    out_cols = header + [c for c in ("Company", "Position", "Email Address", "Email Status", "Headline", "Lookup Status")
                         if c not in header]
    with open(files[1], "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=out_cols)
        writer.writeheader()
        for row in rows:
            item = found.get(profile_key(row.get("URL")))
            if item:
                row["Company"] = row.get("Company") or item.get("companyName") or ""
                row["Position"] = row.get("Position") or item.get("jobTitle") or ""
                row["Email Address"] = row.get("Email Address") or item.get("email") or ""
                row["Email Status"] = item.get("emailStatus") or ""
                row["Headline"] = item.get("headline") or ""
                row["Lookup Status"] = item.get("error") or "ok"
            else:
                row["Lookup Status"] = "not looked up" if row.get("URL") else "no profile URL"
            writer.writerow({c: row.get(c, "") for c in out_cols})
    print(f"Saved {files[1]}", flush=True)


if __name__ == "__main__":
    main()

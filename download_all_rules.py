import requests
import json
import time
import os

# -------------------------
# CONFIGURATION
# -------------------------
ACCOUNT_ID = "<ACCOUNT_ID>"
API_TOKEN = "<API_TOKEN>"

OUTPUT_DIR = "cloudflare_rulesets"
PER_PAGE = 500
SLEEP_SECONDS = 1
# -------------------------

os.makedirs(OUTPUT_DIR, exist_ok=True)

CF_HEADERS = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_TOKEN}"
}

def cfapi(url):
    print(f"→ Requesting: {url}")
    resp = requests.get(url, headers=CF_HEADERS)
    resp.raise_for_status()
    return resp.json()


# 1) Get all zones for the account
zones_url = f"https://api.cloudflare.com/client/v4/zones?account.id={ACCOUNT_ID}&per_page={PER_PAGE}"
zones = cfapi(zones_url)["result"]

print(f"Found {len(zones)} zones.\n")

for zone in zones:
    zone_id = zone["id"]
    zone_name = zone["name"]
    print(f"=== Processing zone: {zone_name} ({zone_id}) ===")

    # 2) List rulesets (only "zone" kind)
    rulesets_url = f"https://api.cloudflare.com/client/v4/zones/{zone_id}/rulesets"
    rulesets = cfapi(rulesets_url)["result"]
    zone_rulesets = [r for r in rulesets if r.get("kind") == "zone"]

    for rs in zone_rulesets:
        ruleset_id = rs["id"]
        ruleset_phase = rs["phase"]
        print(f"  → Fetching ruleset: {ruleset_id} | phase: {ruleset_phase}")

        # 3) Fetch full ruleset content
        ruleset_detail_url = f"https://api.cloudflare.com/client/v4/zones/{zone_id}/rulesets/{ruleset_id}"
        ruleset_json = cfapi(ruleset_detail_url)

        # 4) Save JSON file locally
        safe_zone = zone_name.replace("/", "_")
        filename = f"{safe_zone}_{ruleset_phase}_{ruleset_id}.json"
        filepath = os.path.join(OUTPUT_DIR, filename)

        with open(filepath, "w") as f:
            json.dump(ruleset_json, f, indent=2)

        print(f"    ✔ Saved: {filepath}")
        time.sleep(SLEEP_SECONDS)

    print()

print("\n✔ Completed — all rulesets downloaded.")
print(f"JSON files saved in: {OUTPUT_DIR}")


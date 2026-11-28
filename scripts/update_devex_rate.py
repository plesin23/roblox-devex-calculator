#!/usr/bin/env python3
"""Fetch the official Roblox Creator Docs and publish a verified DevEx rate."""
import json
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SOURCE_URL = "https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/monetization/developer-exchange.md"
OUTPUT = Path("data/devex-rate.json")

request = urllib.request.Request(
    SOURCE_URL,
    headers={"User-Agent": "Roblox-DevEx-Rate-Checker/1.0"}
)
with urllib.request.urlopen(request, timeout=30) as response:
    document = response.read().decode("utf-8")

# Match the standard rate statement specifically; never infer the standard
# rate from the conditional US 18+ rate or the historical legacy rate.
match = re.search(
    r"standard exchange rate for the DevEx program is\s+`?([0-9]+\.[0-9]+)`?",
    document,
    flags=re.IGNORECASE,
)
if not match:
    raise SystemExit("Could not identify the standard DevEx rate in Roblox's official documentation.")

rate = float(match.group(1))
if not (0.0001 <= rate <= 0.1):
    raise SystemExit(f"Refusing implausible DevEx rate: {rate}")

data = {
    "status": "verified",
    "standard_rate": rate,
    "currency": "USD",
    "unit": "per Earned Robux",
    "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
    "source_url": "https://create.roblox.com/docs/production/monetization/developer-exchange",
    "source_repository": SOURCE_URL,
    "verification_method": "Parsed standard DevEx rate statement from Roblox-owned creator-docs repository",
}
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
print(json.dumps(data, indent=2))

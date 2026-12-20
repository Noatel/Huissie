"""Draait huissie elke dag op RUN_AT (standaard 18:00) in tijdzone TZ (standaard Europe/Amsterdam)."""
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

tz = ZoneInfo(os.getenv("TZ", "Europe/Amsterdam"))
uur, minuut = map(int, os.getenv("RUN_AT", "18:00").split(":"))

if os.getenv("RUN_ON_START", "false").lower() == "true":
    subprocess.run([sys.executable, "-m", "huissie"])

while True:
    nu = datetime.now(tz)
    volgende = nu.replace(hour=uur, minute=minuut, second=0, microsecond=0)
    if volgende <= nu:
        volgende += timedelta(days=1)
    print(f"Volgende run: {volgende:%Y-%m-%d %H:%M %Z}", flush=True)
    time.sleep((volgende - nu).total_seconds())
    subprocess.run([sys.executable, "-m", "huissie"])

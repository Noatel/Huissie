import time

import requests

from .models import Woning

KLEUREN = {
    "Loting": 0xF1C40F,
    "Wens & Wacht": 0x9B59B6,
    "Direct kans": 0x2ECC71,
    "Inschrijfduur": 0x3498DB,
}


def _embed(w: Woning) -> dict:
    velden = [
        {"name": "Huur", "value": w.huur_tekst, "inline": True},
        {"name": "Type", "value": w.type_toewijzing or "Onbekend", "inline": True},
    ]
    if w.kamers:
        velden.append({"name": "Kamers", "value": str(w.kamers), "inline": True})
    if w.doelgroep:
        velden.append({"name": "Doelgroep", "value": w.doelgroep, "inline": True})

    embed = {
        "title": w.adres,
        "url": w.url,
        "description": f"{w.wijk}, {w.plaats}" if w.wijk else w.plaats,
        "color": KLEUREN.get(w.type_toewijzing, 0x95A5A6),
        "fields": velden,
    }
    if w.foto:
        embed["thumbnail"] = {"url": w.foto}
    return embed


def send(webhook_url: str, woningen: list[Woning]) -> None:
    if not woningen:
        return
    # Discord accepteert max 10 embeds per bericht
    for i in range(0, len(woningen), 10):
        deel = woningen[i : i + 10]
        payload = {
            "username": "Huissie",
            "content": f"🏠 {len(woningen)} nieuwe woning(en) voor je op Woonnet Rijnmond" if i == 0 else None,
            "embeds": [_embed(w) for w in deel],
        }
        r = requests.post(webhook_url, json=payload, timeout=30)
        if r.status_code == 429:
            time.sleep(float(r.json().get("retry_after", 2)))
            r = requests.post(webhook_url, json=payload, timeout=30)
        r.raise_for_status()


def send_error(webhook_url: str, message: str) -> None:
    requests.post(
        webhook_url,
        json={"username": "Huissie", "content": f"⚠️ Huissie liep vast: {message[:1800]}"},
        timeout=30,
    )

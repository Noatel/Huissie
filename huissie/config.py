import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent


def _lijst(name: str, default: str = "") -> list[str]:
    return [x.strip() for x in os.getenv(name, default).split(",") if x.strip()]


def _getal(name: str) -> float | None:
    value = os.getenv(name, "").strip()
    return float(value) if value else None


@dataclass
class Config:
    webhook_url: str
    plaatsen: list[str]
    uitgesloten_wijken: set[str]
    uitgesloten_doelgroepen: set[str]
    inkomen: float | None
    huishouden: int
    kinderen: int
    leeftijd: int | None
    alleen_met_voorrang: bool
    max_huur: float | None
    min_kamers: float | None
    types: list[str]
    state_file: Path


def load_config() -> Config:
    load_dotenv(ROOT / ".env")

    webhook = os.getenv("DISCORD_WEBHOOK_URL", "").strip()
    if not webhook:
        raise SystemExit("DISCORD_WEBHOOK_URL ontbreekt in .env")

    state = Path(os.getenv("STATE_FILE", "data/gemeld.json"))
    if not state.is_absolute():
        state = ROOT / state

    return Config(
        webhook_url=webhook,
        plaatsen=[p.lower() for p in _lijst("PLAATSEN", "Rotterdam")],
        uitgesloten_wijken={w.lower() for w in _lijst("UITSLUITEN_WIJKEN", "Feijenoord,Charlois,IJsselmonde")},
        inkomen=_getal("INKOMEN"),
        huishouden=int(_getal("HUISHOUDEN") or 1),
        kinderen=int(_getal("KINDEREN") or 0),
        leeftijd=int(_getal("LEEFTIJD")) if _getal("LEEFTIJD") else None,
        alleen_met_voorrang=os.getenv("ALLEEN_MET_VOORRANG", "true").strip().lower() in ("1", "true", "ja", "yes"),
        uitgesloten_doelgroepen={d.upper() for d in _lijst("UITSLUITEN_DOELGROEPEN", "SENIORS55_PLUS,SENIORS65_PLUS,YOUNG_PEOPLE_UP_TO20")},
        max_huur=_getal("MAX_HUUR"),
        min_kamers=_getal("MIN_SLAAPKAMERS"),
        types=[t.lower() for t in _lijst("TYPES")],
        state_file=state,
    )

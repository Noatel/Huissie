"""Checkt de voorwaarden en voorrangsregels van een woning tegen jouw profiel.

Woonnet geeft die regels als tekst in een boom van and/or, bv.:
  "een huishouden van 1 persoon en inkomen vanaf € 30.251,- t/m € 53.305,- per jaar"
  "een huishouden van minimaal 2 en maximaal 3 personen"
  "Gezinnen met kinderen en eenoudergezinnen (...)"
"""
import html
import re
from dataclasses import dataclass


@dataclass
class Profiel:
    inkomen: float
    huishouden: int = 1
    kinderen: int = 0
    leeftijd: int | None = None  # leeg = onbekend (we gaan dan uit van onder de 55)
    aow: bool = False
    urgent: bool = False
    sociale_huurder: bool = False  # woon je nu in een sociale huurwoning die je achterlaat?


def _bedrag(tekst: str) -> float:
    return float(tekst.replace(".", "").replace(",", "."))


def check_regel(naam: str, p: Profiel) -> bool | None:
    """True = voldoet, False = voldoet niet, None = regel telt niet mee."""
    t = html.unescape(naam).replace("\xa0", " ").lower().strip()

    # Urgenten gaan altijd voor, dat zegt niks over jouw kans tussen de rest
    if "urgent" in t:
        return True if p.urgent else None

    m = re.search(r"huishouden van minimaal (\d+) en maximaal (\d+) person", t)
    if m and not (int(m.group(1)) <= p.huishouden <= int(m.group(2))):
        return False
    m = re.search(r"huishouden van maximaal (\d+) person", t)
    if m and p.huishouden > int(m.group(1)):
        return False
    m = re.search(r"huishouden van minimaal (\d+) person", t)
    if m and p.huishouden < int(m.group(1)):
        return False
    m = re.search(r"huishouden van (\d+) person(?:en)?( of meer)?", t)
    if m:
        n, of_meer = int(m.group(1)), bool(m.group(2))
        if (of_meer and p.huishouden < n) or (not of_meer and p.huishouden != n):
            return False

    if "aow" in t and not p.aow:
        return False

    m = re.search(r"minimum leeftijd van (\d+)", t)
    if m:
        leeftijd = p.leeftijd if p.leeftijd is not None else 54
        if leeftijd < int(m.group(1)):
            return False
    m = re.search(r"maximum leeftijd van (\d+)", t)
    if m and p.leeftijd is not None and p.leeftijd > int(m.group(1)):
        return False

    if "gezinnen met kinderen" in t or "minimaal 1 kind" in t:
        if p.kinderen < 1:
            return False
    m = re.search(r"maximaal (\d+) kind", t)
    if m and p.kinderen > int(m.group(1)):
        return False
    if "zonder meeverhuizende kinderen" in t and p.kinderen > 0:
        return False

    if "sociale huurwoning" in t and "achterlaten" in t and not p.sociale_huurder:
        return False

    m = re.search(r"vanaf € ?([\d.]+)", t)
    if m and p.inkomen < _bedrag(m.group(1)):
        return False
    m = re.search(r"t/m € ?([\d.]+)", t)
    if m and p.inkomen > _bedrag(m.group(1)):
        return False

    # Onbekende regels laten we door: liever een melding te veel dan een woning missen
    return True


def _eval(regels: dict | None, p: Profiel) -> bool | None:
    if not regels:
        return None
    if regels.get("and"):
        uitkomsten = [u for u in (_eval(r, p) for r in regels["and"]) if u is not None]
        return all(uitkomsten) if uitkomsten else None
    if regels.get("or"):
        uitkomsten = [u for u in (_eval(r, p) for r in regels["or"]) if u is not None]
        return any(uitkomsten) if uitkomsten else None
    if regels.get("name"):
        return check_regel(regels["name"], p)
    return None


def voldoet(regels: dict | None, p: Profiel) -> bool:
    """Mag je reageren? (geen regels = ja)"""
    return _eval(regels, p) is not False


def heeft_voorrang(regels: dict | None, p: Profiel) -> bool:
    """Val je in de voorranggroep? (geen voorrangsregels = iedereen gelijk = ja)"""
    return _eval(regels, p) is not False

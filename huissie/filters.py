from .models import Woning
from .woonnet import SITE

# Nette namen voor de manier van toewijzen
TYPES = {
    "DirectKans": "Direct kans",
    "WoningLoting": "Loting",
    "Inschrijfduur": "Inschrijfduur",
    "Wens&Wacht": "Wens & Wacht",
    "ExternAanbod": "Extern aanbod",
    "Overig aanbod": "Overig aanbod",
}


def to_woning(p: dict) -> Woning:
    unit = p.get("unit") or {}
    loc = unit.get("location") or {}
    photos = ((unit.get("photos") or {}).get("edges")) or []
    alloc = (p.get("allocationProcess") or {}).get("name", "")
    slug = (unit.get("slug") or {}).get("value", "")

    return Woning(
        id=p["id"],
        adres=loc.get("addressLine1", "?"),
        plaats=loc.get("addressLine2", ""),
        wijk=(loc.get("addressLine3") or "").split(",")[0].strip(),
        url=f"{SITE}/nl-NL/aanbod/advertentie/{slug}",
        huur=(unit.get("basicRent") or {}).get("exact"),
        kamers=(unit.get("numberOfBedrooms") or {}).get("exact"),
        type_toewijzing=TYPES.get(alloc, alloc),
        doelgroep=(unit.get("availableFor") or {}).get("name", ""),
        suitability=unit.get("suitability", ""),
        foto=photos[0]["node"]["url"] if photos else "",
    )


def keep(w: Woning, cfg) -> bool:
    if cfg.plaatsen and w.plaats.lower() not in cfg.plaatsen:
        return False
    if w.wijk.lower() in cfg.uitgesloten_wijken:
        return False
    if w.suitability in cfg.uitgesloten_doelgroepen:
        return False
    if cfg.max_huur and w.huur and w.huur > cfg.max_huur:
        return False
    if cfg.min_kamers and w.kamers is not None and w.kamers < cfg.min_kamers:
        return False
    if cfg.types and w.type_toewijzing.lower() not in cfg.types:
        return False
    return True

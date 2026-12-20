from dataclasses import dataclass
from typing import Optional


@dataclass
class Woning:
    id: str
    adres: str
    plaats: str
    url: str
    wijk: str = ""
    huur: Optional[float] = None
    kamers: Optional[int] = None
    type_toewijzing: str = ""  # bv. Loting, Direct kans, Inschrijfduur
    doelgroep: str = ""  # bv. "Geen voorkeur", "Jongeren (21 t/m 27 jaar)"
    suitability: str = ""  # code achter de doelgroep, bv. SENIORS55_PLUS
    foto: str = ""

    @property
    def huur_tekst(self) -> str:
        if not self.huur:
            return "?"
        return f"€ {self.huur:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

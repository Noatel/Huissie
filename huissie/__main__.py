import argparse
import logging
import sys

from . import discord
from .config import load_config
from .eligibility import Profiel, heeft_voorrang, voldoet
from .filters import keep, to_woning
from .state import load_seen, save_seen
from .woonnet import WoonnetClient

log = logging.getLogger("huissie")


def main() -> int:
    parser = argparse.ArgumentParser(description="Meldt nieuwe Woonnet Rijnmond-woningen via Discord")
    parser.add_argument("--dry-run", action="store_true", help="Niks naar Discord sturen, alleen tonen")
    parser.add_argument("--alles", action="store_true", help="Ook woningen die al eerder gemeld zijn")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cfg = load_config()

    try:
        client = WoonnetClient()
        woningen = [to_woning(p) for p in client.publications()]
        log.info("%d woningen in het aanbod", len(woningen))

        passend = [w for w in woningen if keep(w, cfg)]
        seen = set() if args.alles else load_seen(cfg.state_file)
        nieuw = [w for w in passend if w.id not in seen]

        # Voorwaarden en voorrang alleen checken voor de nieuwe kandidaten: scheelt verzoeken
        if cfg.inkomen:
            profiel = Profiel(
                inkomen=cfg.inkomen,
                huishouden=cfg.huishouden,
                kinderen=cfg.kinderen,
                leeftijd=cfg.leeftijd,
            )
            goed = []
            for w in nieuw:
                eisen, voorrang = client.match_rules(w.id)
                if not voldoet(eisen, profiel):
                    log.info("Valt af (voorwaarden): %s", w.adres)
                elif cfg.alleen_met_voorrang and not heeft_voorrang(voorrang, profiel):
                    log.info("Valt af (geen voorrang, weinig kans): %s", w.adres)
                else:
                    goed.append(w)
            nieuw = goed
        log.info("%d na plaats/wijk/doelgroep-filter, %d nog niet gemeld", len(passend), len(nieuw))

        if args.dry_run:
            for w in nieuw:
                print(f"- {w.adres}, {w.plaats} | {w.huur_tekst} | {w.type_toewijzing} | {w.doelgroep} | {w.url}")
            return 0

        discord.send(cfg.webhook_url, nieuw)
        save_seen(cfg.state_file, load_seen(cfg.state_file) | {w.id for w in passend})
        return 0
    except Exception as e:  # melding naar Discord zodat je weet dat er iets stuk is
        log.exception("Huissie liep vast")
        if not args.dry_run:
            try:
                discord.send_error(cfg.webhook_url, str(e))
            except Exception:
                pass
        return 1


if __name__ == "__main__":
    sys.exit(main())

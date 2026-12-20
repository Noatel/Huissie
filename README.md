# Huissie 🏠

Klein Python-script dat elke dag het aanbod van [Woonnet Rijnmond](https://www.woonnetrijnmond.nl) checkt
en nieuwe woningen die bij je passen als melding naar Discord stuurt.

## Wat het doet

1. Haalt het hele aanbod op via de openbare API achter de site (geen login nodig)
2. Houdt alleen over wat bij je past (alles instelbaar in `.env`):
   - plaatsen uit `PLAATSEN` (standaard Rotterdam)
   - niet in de wijken uit `UITSLUITEN_WIJKEN` (standaard Rotterdam-Zuid)
   - geen doelgroepen uit `UITSLUITEN_DOELGROEPEN` (standaard 55+, 65+ en jongeren t/m 20)
   - kale huur tot `MAX_HUUR`, minimaal `MIN_SLAAPKAMERS` slaapkamers
   - je voldoet aan de inkomens- en huishoudvoorwaarden van de woning (`INKOMEN`, `HUISHOUDEN`, `KINDEREN`)
   - je valt in de voorranggroep, anders maak je weinig kans (`ALLEEN_MET_VOORRANG`)
3. Stuurt nieuwe woningen naar je Discord-webhook, met type (Loting, Direct kans, Inschrijfduur, ...)
4. Onthoudt wat al gemeld is in `data/gemeld.json`, dus je krijgt niks dubbel

## Installeren op je server

```bash
git clone https://github.com/Noatel/huissie.git
cd huissie
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
nano .env   # vul je Discord-webhook en inkomen in
chmod 600 .env
```

Even testen zonder iets te versturen:

```bash
.venv/bin/python -m huissie --dry-run --alles
```

## Elke dag om 18:00

```bash
crontab -e
```

en voeg toe:

```
CRON_TZ=Europe/Amsterdam
0 18 * * * cd /pad/naar/huissie && .venv/bin/python -m huissie >> data/huissie.log 2>&1
```

(Draait je server al op Nederlandse tijd, dan kan de `CRON_TZ`-regel weg.)

## Opties

| Commando | Wat |
|---|---|
| `--dry-run` | Laat zien wat er gemeld zou worden, stuurt niks |
| `--alles` | Negeert de lijst met al gemelde woningen |

Gaat er iets mis (bv. de API is veranderd), dan krijg je daar ook een melding van in Discord.

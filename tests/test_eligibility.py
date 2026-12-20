from huissie.eligibility import Profiel, check_regel, voldoet

NOAH = Profiel(inkomen=40000, huishouden=1)

def regel(t):
    return {"name": t, "and": None, "or": None}

def test_middenhuur_te_laag_inkomen():
    rules = {"name": None, "and": [{"name": None, "or": [
        regel(" een huishouden van 1 persoon en inkomen vanaf €&nbsp;53.306,- per jaar"),
        regel(" een huishouden van 2 personen of meer en inkomen vanaf €&nbsp;58.864,- per jaar"),
        regel(" een huishouden van 1 persoon met eigen vermogen, ouder dan de AOW-leeftijd en inkomen t/m €&nbsp;53.305,- per jaar"),
    ]}]}
    assert voldoet(rules, NOAH) is False

def test_sociale_huur_past():
    rules = {"name": None, "or": [
        regel(" een huishouden van 1 persoon en inkomen vanaf €&nbsp;30.251,- t/m €&nbsp;53.305,- per jaar"),
        regel(" een huishouden van 2 personen en inkomen vanaf €&nbsp;41.051,- t/m €&nbsp;58.863,- per jaar"),
    ], "and": None}
    assert voldoet(rules, NOAH) is True

def test_huishoudgrootte():
    assert check_regel("een huishouden van 2 personen of meer en inkomen t/m € 58.863,- per jaar", NOAH) is False
    assert check_regel("een huishouden van 1 persoon en inkomen t/m € 30.250,- per jaar", NOAH) is False

def test_geen_regels():
    assert voldoet(None, NOAH) is True


def test_voorrang_gezinnen():
    voorrang = {"name": None, "or": None, "and": [
        {"name": None, "and": None, "or": [regel(" een huishouden van 1 persoon en inkomen vanaf €&nbsp;30.251,- t/m €&nbsp;53.305,- per jaar")]},
        regel("een huishouden van minimaal 2 en maximaal 3 personen"),
        regel("Gezinnen met kinderen en eenoudergezinnen (een gezin heeft minimaal 1 kind jonger dan 18 jaar)"),
    ]}
    from huissie.eligibility import heeft_voorrang
    assert heeft_voorrang(voorrang, NOAH) is False


def test_urgenten_telt_niet_mee():
    from huissie.eligibility import heeft_voorrang
    voorrang = {"name": None, "or": None, "and": [
        regel("een huishouden van maximaal 3 personen"),
        regel("Voorrang voor urgenten"),
        regel("maximaal 1 kind jonger dan 18 jaar"),
    ]}
    assert heeft_voorrang(voorrang, NOAH) is True

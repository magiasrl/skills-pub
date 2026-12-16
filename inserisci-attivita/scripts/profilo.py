"""Profilo locale di inserisci-attivita. Nessuna credenziale, solo l'alias SQLcl."""
import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def percorso():
    base = Path(os.environ["LOCALAPPDATA"]) if os.name == "nt" else Path.home() / ".config"
    cartella = (base / "Magia" / "inserisci-attivita").resolve()
    file = cartella / "config.json"
    if (file.is_symlink() or any((p / ".git").exists() for p in file.parents)
            or Path(__file__).resolve().parents[1] in file.parents):
        raise ValueError("Percorso non sicuro. Tieni il profilo fuori dalla skill e da Git.")
    return file


def testo(x):
    return isinstance(x, str) and x.isprintable() and x.strip() == x and 0 < len(x) <= 256


def codice(x):
    return testo(x) and re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.#$-]*", x) is not None


def orario(x):
    return (isinstance(x, list) and len(x) == 7
            and all(type(m) is int and 0 <= m <= 1440 for m in x) and any(x))


def fuso(x):
    if not testo(x):
        return False
    try:
        ZoneInfo(x)
    except ZoneInfoNotFoundError:
        try:
            ZoneInfo("UTC")
        except ZoneInfoNotFoundError:
            raise ValueError("Mancano i fusi IANA. Usa Python con tzdata.") from None
        return False
    except ValueError:
        return False
    return True


def riunioni(x):
    return (isinstance(x, list) and all(codice(c) for c in x)
            and len({c.upper() for c in x}) == len(x))


def residuo(x):
    if not isinstance(x, list):
        return False
    for voce in x:
        if (not isinstance(voce, dict) or set(voce) != {"foglia", "tipo", "percentuale"}
                or not codice(voce["foglia"]) or not codice(voce["tipo"])
                or type(voce["percentuale"]) is not int or voce["percentuale"] <= 0):
            return False
    return not x or sum(v["percentuale"] for v in x) == 100


CAMPI = {
    "connessione": codice, "utente_db": codice, "servizio": codice,
    "schema": codice, "societa": codice, "divisione": codice, "operatore": codice,
    "minuti_settimana": orario, "festivita": testo, "fuso": fuso,
    "posta": lambda x: x is None or testo(x),
    "calendario": lambda x: x is None or testo(x),
    "obsidian": lambda x: x is None or (testo(x) and Path(x).is_absolute()),
    "colleghi_riunioni": riunioni, "attivita_residue": residuo,
}
SCELTE = {"posta", "calendario", "obsidian", "colleghi_riunioni", "attivita_residue"}


def leggi_json(raw):
    try:
        return json.loads(raw.decode("utf-8-sig"))
    except (UnicodeError, json.JSONDecodeError):
        raise ValueError("JSON illeggibile. Nessun dato sovrascritto.") from None


def leggi(file):
    try:
        raw = file.read_bytes()
    except FileNotFoundError:
        return {"versione": 1, "pronto": False, "dati": {}}
    profilo = leggi_json(raw)
    if (not isinstance(profilo, dict) or profilo.get("versione") != 1
            or set(profilo) - {"versione", "pronto", "dati"}
            or not isinstance(profilo.get("dati"), dict)
            or set(profilo["dati"]) - CAMPI.keys()):
        raise ValueError("Formato del profilo non riconosciuto. File preservato.")
    return profilo


def scrivi(file, profilo):
    file.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    tmp = tempfile.NamedTemporaryFile(dir=file.parent, prefix="config.json.",
                                      mode="w", encoding="utf-8", delete=False)
    try:
        with tmp:
            json.dump(profilo, tmp, ensure_ascii=False, indent=2)
        os.replace(tmp.name, file)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def esegui(file, azione, modifiche=None):
    profilo = leggi(file)
    dati = profilo["dati"]
    if azione == "salva":
        if not isinstance(modifiche, dict) or not modifiche or set(modifiche) - CAMPI.keys():
            raise ValueError("Invia solo i campi previsti. Escludi password e token.")
        errati = [k for k, v in modifiche.items()
                  if not (k in SCELTE and v is True) and not CAMPI[k](v)]
        if errati:
            raise ValueError("Correggi i campi " + ", ".join(errati))
        profilo["pronto"] = False
        dati.update(modifiche)

    validi = {k: v for k, v in dati.items() if CAMPI[k](v)}
    in_attesa = [k for k in CAMPI if k in SCELTE and dati.get(k) is True]
    mancanti = [k for k in CAMPI if k not in validi and k not in in_attesa]
    if azione == "attiva":
        if mancanti or in_attesa:
            raise ValueError("Completa prima i campi " + ", ".join(mancanti + in_attesa))
        if dati["obsidian"] and not Path(dati["obsidian"]).is_dir():
            raise ValueError("Cartella Obsidian non disponibile.")
        profilo["pronto"] = True
    if azione in ("salva", "attiva"):
        scrivi(file, profilo)

    if not file.exists():
        stato = "assente"
    elif mancanti or in_attesa:
        stato = "incompleto"
    elif profilo.get("pronto") is not True:
        stato = "da_verificare"
    else:
        stato = "pronto"
    return {"stato": stato, "mancanti": mancanti, "in_attesa": in_attesa, "dati": validi}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("azione", choices=["stato", "salva", "attiva"])
    azione = parser.parse_args().azione
    try:
        modifiche = leggi_json(sys.stdin.buffer.read()) if azione == "salva" else None
        print(json.dumps(esegui(percorso(), azione, modifiche)))
    except ValueError as exc:
        sys.exit(str(exc))
    except (OSError, KeyError):
        sys.exit("Profilo locale non accessibile. Controlla percorso e permessi.")


if __name__ == "__main__":
    main()

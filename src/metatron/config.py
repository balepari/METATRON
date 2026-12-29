"""Lettura e validazione della configurazione TOML.

Tutti gli errori vengono raccolti e mostrati insieme, con il nome del campo.
"""

import tomllib
from dataclasses import dataclass
from ipaddress import IPv4Network
from pathlib import Path
from urllib.parse import urlsplit

LIVELLI = ("DEBUG", "INFO", "WARNING", "ERROR")

CAMPI = {
    "rete": {"cidr"},
    "netalertx": {"url", "timeout_s", "intervallo_s"},
    "database": {"percorso"},
    "log": {"cartella", "livello", "conservazione_giorni"},
}


class ErroreConfigurazione(Exception):
    """Configurazione assente o non valida."""

    def __init__(self, errori: list[str]):
        super().__init__("; ".join(errori))
        self.errori = errori


@dataclass(frozen=True)
class Configurazione:
    rete: IPv4Network
    netalertx_url: str
    netalertx_timeout_s: int
    netalertx_intervallo_s: int
    database: Path
    log_cartella: Path
    log_livello: str
    log_giorni: int


def carica(percorso: Path) -> Configurazione:
    """Legge il file e restituisce una configurazione valida."""
    try:
        # utf-8-sig accetta anche i file salvati da Windows con il BOM
        dati = tomllib.loads(percorso.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        raise ErroreConfigurazione([f"file non trovato: {percorso}"]) from None
    except OSError as e:
        raise ErroreConfigurazione([f"file non leggibile: {percorso} ({e.strerror})"]) from e
    except UnicodeDecodeError as e:
        raise ErroreConfigurazione([f"il file non è in UTF-8: {percorso}"]) from e
    except tomllib.TOMLDecodeError as e:
        raise ErroreConfigurazione([f"TOML non valido: {e}"]) from e
    return valida(dati, percorso.resolve().parent)


def valida(dati: dict, base: Path) -> Configurazione:
    """Controlla i dati. `base` è la cartella da cui partono i percorsi relativi."""
    errori: list[str] = []
    _controlla_nomi(dati, errori)

    config = Configurazione(
        rete=_rete(dati, errori),
        netalertx_url=_url(dati, errori),
        netalertx_timeout_s=_intero(dati, "netalertx", "timeout_s", 1, 300, errori),
        netalertx_intervallo_s=_intero(dati, "netalertx", "intervallo_s", 10, 86400, errori),
        database=base / _testo(dati, "database", "percorso", errori),
        log_cartella=base / _testo(dati, "log", "cartella", errori),
        log_livello=_livello(dati, errori),
        log_giorni=_intero(dati, "log", "conservazione_giorni", 1, 3650, errori),
    )
    if errori:
        raise ErroreConfigurazione(errori)
    return config


def _controlla_nomi(dati: dict, errori: list[str]) -> None:
    """Segnala i nomi sconosciuti: di solito sono errori di battitura."""
    for sezione, contenuto in dati.items():
        if sezione not in CAMPI:
            errori.append(f"{sezione}: sezione sconosciuta")
        elif not isinstance(contenuto, dict):
            errori.append(f"{sezione}: deve essere una sezione, scritta [{sezione}]")
        else:
            for campo in contenuto:
                if campo not in CAMPI[sezione]:
                    errori.append(f"{sezione}.{campo}: campo sconosciuto")


def _valore(dati: dict, sezione: str, campo: str, errori: list[str]):
    contenuto = dati.get(sezione, {})
    if not isinstance(contenuto, dict):
        return None  # già segnalato da _controlla_nomi
    if campo not in contenuto:
        errori.append(f"{sezione}.{campo}: manca")
        return None
    return contenuto[campo]


def _testo(dati: dict, sezione: str, campo: str, errori: list[str]) -> str:
    valore = _valore(dati, sezione, campo, errori)
    if valore is None:
        return ""
    if not isinstance(valore, str) or not valore.strip():
        errori.append(f"{sezione}.{campo}: deve essere un testo non vuoto")
        return ""
    return valore.strip()


def _intero(
    dati: dict, sezione: str, campo: str, minimo: int, massimo: int, errori: list[str]
) -> int:
    valore = _valore(dati, sezione, campo, errori)
    if valore is None:
        return minimo
    # In Python True è anche un intero: va escluso a parte
    if isinstance(valore, bool) or not isinstance(valore, int):
        errori.append(f"{sezione}.{campo}: deve essere un numero intero")
        return minimo
    if not minimo <= valore <= massimo:
        errori.append(f"{sezione}.{campo}: deve essere tra {minimo} e {massimo}")
    return valore


def _rete(dati: dict, errori: list[str]) -> IPv4Network:
    testo = _testo(dati, "rete", "cidr", errori)
    if testo:
        try:
            if "/" not in testo:
                raise ValueError
            return IPv4Network(testo)
        except ValueError:
            errori.append(
                f"rete.cidr: '{testo}' non è una rete IPv4 valida (esempio: 10.1.2.0/23)"
            )
    return IPv4Network("0.0.0.0/0")


def _url(dati: dict, errori: list[str]) -> str:
    testo = _testo(dati, "netalertx", "url", errori)
    if not testo:
        return ""
    try:
        parti = urlsplit(testo)
        parti.port  # solleva ValueError se la porta non è valida
        valido = parti.scheme in ("http", "https") and bool(parti.hostname)
    except ValueError:
        valido = False
    # Il valore non viene ripetuto nel messaggio: potrebbe contenere una password
    if not valido:
        errori.append("netalertx.url: indirizzo non valido (esempio: http://10.1.2.11:20212)")
    elif parti.username is not None or parti.query:
        errori.append("netalertx.url: non deve contenere credenziali o parametri")
    return testo.rstrip("/")


def _livello(dati: dict, errori: list[str]) -> str:
    livello = _testo(dati, "log", "livello", errori).upper()
    if livello and livello not in LIVELLI:
        errori.append(f"log.livello: deve essere uno tra {', '.join(LIVELLI)}")
    return livello

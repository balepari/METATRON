"""Riga di comando.

Codici di uscita: 0 tutto bene, 1 errore di esecuzione,
2 configurazione o opzioni non valide.
"""

import argparse
import logging
import sys
from importlib.metadata import version
from pathlib import Path

from metatron import registro
from metatron.config import Configurazione, ErroreConfigurazione, carica

log = logging.getLogger("metatron.cli")


def crea_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="metatron", description="Stato dei dispositivi della rete di casa"
    )
    parser.add_argument("--version", action="version", version=version("metatron"))
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("config.toml"),
        metavar="FILE",
        help="file di configurazione (predefinito: %(default)s)",
    )
    comandi = parser.add_subparsers(dest="comando", required=True, metavar="COMANDO")

    verifica = comandi.add_parser("verifica", help="controlla la configurazione")
    verifica.set_defaults(esegui=comando_verifica)
    return parser


def comando_verifica(config: Configurazione) -> int:
    print("Configurazione valida")
    print(f"  Rete:      {config.rete}")
    print(f"  NetAlertX: {config.netalertx_url}")
    print(f"  Database:  {config.database}")
    print(f"  Log:       {config.log_cartella}")
    return 0


def main(argomenti: list[str] | None = None) -> int:
    opzioni = crea_parser().parse_args(argomenti)

    try:
        config = carica(opzioni.config)
    except ErroreConfigurazione as e:
        # Senza configurazione non si sa dove sia il log: si scrive a video
        print("Configurazione non valida:", file=sys.stderr)
        for errore in e.errori:
            print(f"  - {errore}", file=sys.stderr)
        return 2

    try:
        registro.configura(config.log_cartella, config.log_livello, config.log_giorni)
    except OSError as e:
        print(f"Impossibile scrivere il log in {config.log_cartella}: {e}", file=sys.stderr)
        return 1

    registro.evento(log, logging.INFO, "avvio", comando=opzioni.comando, config=opzioni.config)
    return opzioni.esegui(config)

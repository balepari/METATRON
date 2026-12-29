# METATRON

Stato dei dispositivi della rete di casa in una vista sola: dashboard web e bot Telegram.

- `SPEC.md`: cosa deve fare e decisioni prese
- `CLAUDE.md`: come lavoriamo
- Questo file: come si usa e a che punto siamo

## Avvio per lo sviluppo

Serve Python 3.13 o successivo. Da PowerShell, nella cartella del progetto:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[sviluppo]"
Copy-Item config.esempio.toml config.toml
.venv\Scripts\metatron verifica
.venv\Scripts\python -m pytest
```

Su Linux i comandi stanno in `.venv/bin/`. `config.toml` è escluso da git.

## Comandi

| Comando | Cosa fa |
|---|---|
| `metatron [--config FILE] verifica` | Controlla la configurazione |

Codici di uscita: 0 tutto bene, 1 errore di esecuzione, 2 configurazione o opzioni non valide.

## Avanzamento

Fase 1, raccolta:

- [x] 1. Base: progetto, configurazione, log, riga di comando (30/12/2026)
- [ ] 2. Lettura dei dati di NetAlertX da file finto, con validazione
- [ ] 3. Archivio SQLite, nuovi dispositivi in "solo traccia"
- [ ] 4. Collegamento reale a NetAlertX (da verificare: porta e API)
- [ ] 5. Ciclo continuo e deploy con Quadlet

Le altre fasi sono in `SPEC.md`, sezione 12.

# METATRON - Come lavorare

Leggi `SPEC.md` prima di scrivere codice. La sezione 13 riporta le decisioni confermate. Il prossimo passo è la fase 1 (raccolta).

## Collaborazione

- Lingua: italiano semplice
- Modalità **mista**: tu prepari lo scheletro e spieghi; l'utente scrive la logica degli stati e i menu del bot
- Pezzi piccoli, chiudibili in una serata
- Se l'utente chiede di cambiare modalità (scrive lui, o scrivi tu), cambia senza discutere
- In caso di dubbio, chiedi: non dare niente per scontato

## Codice

- Python modulare, un modulo per responsabilità
- Log strutturati, validazione degli ingressi, casi limite gestiti
- Opzioni da riga di comando chiare
- Test sulla macchina a stati con dati finti
- Segreti fuori dal repository

## Vincoli

- Telegram: consultazione e notifiche di allarme, nessun comando remoto
- Soluzioni locali e open source
- Deploy con Podman e Quadlet su Debian 13

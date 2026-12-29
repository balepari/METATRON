# METATRON - Specifica 1.0

Fase 0 chiusa il 30/12/2026. Soglie e tempi sono valori iniziali, da rivedere con l'uso e da tenere in configurazione, non nel codice.

## 1. Scopo

Stato dei dispositivi della rete di casa (10.1.2.0/23) in una vista sola: dashboard web, poi bot Telegram.

- Utente unico
- Telegram: consultazione e notifiche automatiche di allarme, nessun comando remoto
- Log dettagliato del monitoraggio obbligatorio (non i log di sistema delle macchine)

Fuori ambito: Protezione Civile, VPS, nodi Meshtastic, raccolta dei log di sistema.

## 2. Architettura

```
NetAlertX (chi c'è) ----+
Beszel (come sta)   ----+--> METATRON + SQLite --+--> Dashboard web
Avviso di spegnimento --+                        +--> Bot Telegram
```

- Server: Debian 13 (bare metal), Podman con Quadlet, Caddy per il TLS
- Linguaggio: Python; web con FastAPI
- Versioni di NetAlertX e Beszel fissate, aggiornamenti solo dopo prova
- Grafici di CPU, RAM e disco: quelli di Beszel, non rifatti

## 3. Dati per dispositivo

| Campo | Fonte |
|---|---|
| MAC (identificativo), IP, hostname | NetAlertX |
| Nome descrittivo, profilo, note | Utente |
| Stato e da quando | METATRON |
| Uptime, CPU, RAM, disco, temperature, SMART, servizi | Beszel, dove c'è l'agente |
| Numero di problemi aperti | METATRON |

Nota: telefoni con MAC Wi-Fi casuale possono comparire come dispositivi nuovi.

## 4. Profili

| Profilo | Allarme se sparisce | Allarmi sulle risorse | Uso tipico |
|---|---|---|---|
| Sempre acceso | Sì | Sì | NAS, server, apparati di rete |
| Saltuario | No | Sì, quando è acceso | PC, portatili |
| Solo traccia (predefinito per i nuovi) | No | No | Telefoni, IoT |
| Ignorato | No | No | Ospiti, temporanei |

Ogni singolo allarme è attivabile o disattivabile per dispositivo.

La **manutenzione** si somma al profilo: sospende tutti gli allarmi, con motivo e scadenza facoltativa. Si imposta dalla dashboard.

## 5. Stati

| Stato | Significato |
|---|---|
| SU | Raggiungibile |
| IN VERIFICA | Non risponde, non ancora confermato |
| GIÙ | Assenza confermata, inattesa |
| SPENTO | Spegnimento annunciato |
| ASSENTE | Non presente, ma il profilo non richiede allarme |
| SCONOSCIUTO | Fonte dei dati non disponibile |

| Da | Evento | A |
|---|---|---|
| SU | Mancata risposta | IN VERIFICA |
| IN VERIFICA | Risponde | SU |
| IN VERIFICA | 3 controlli falliti, uno ogni 60 s, profilo sempre acceso | GIÙ |
| IN VERIFICA | 2 scansioni fallite, altri profili | ASSENTE |
| SU, IN VERIFICA | Avviso di spegnimento | SPENTO |
| SPENTO, GIÙ, ASSENTE | Ricompare | SU |
| Qualsiasi | NetAlertX o controlli fermi | SCONOSCIUTO |
| SCONOSCIUTO | Prima scansione valida, risponde | SU |
| SCONOSCIUTO | Prima scansione valida, non risponde | IN VERIFICA |

Se NetAlertX si ferma, si genera un solo allarme sulla fonte, non uno per dispositivo.

I controlli ogni 60 s sono ping fatti da METATRON, solo per i dispositivi "sempre acceso". Per gli altri profili valgono le scansioni di NetAlertX.

Nome e profilo si possono assegnare a mano in qualsiasi momento, anche in SCONOSCIUTO. Lo stato lo decidono sempre i controlli.

## 6. Avviso di spegnimento

- Script su Linux, Windows e macOS, con un token diverso per ogni macchina
- Dopo l'avviso, le risposte al ping vengono ignorate per 2 minuti, perché la macchina si sta ancora chiudendo
- Se il server non risponde, lo script non blocca lo spegnimento: tempo massimo 3 s
- Blocco improvviso o mancanza di corrente: nessun avviso, quindi vale il profilo
- Sospensione e ibernazione: da provare su ogni sistema

## 7. Problemi

| Problema | Avviso | Critico | Durata minima |
|---|---|---|---|
| Disco pieno | 85% | 95% | subito |
| CPU | 90% | - | 10 min |
| RAM | 90% | - | 10 min |
| Temperatura | 80 °C | 90 °C | 5 min |
| SMART | - | disco in errore | subito |
| Servizio fermo | - | sì | 2 min |
| Agente muto con macchina su | sì | - | 5 min |
| Dispositivo giù | - | sì | vedi stati |

- Un problema si apre una volta e si chiude al rientro
- Rientro: 5 punti sotto la soglia, per evitare aperture e chiusure continue
- "Numero di problemi" = problemi aperti, esclusi i dispositivi in manutenzione

Più avanti: backup fallito, aggiornamenti in sospeso.

## 8. Log

| Cosa | Dove | Conservazione |
|---|---|---|
| Cambi di stato, problemi, manutenzioni | SQLite | 12 mesi |
| Attività ed errori del servizio | File JSON a rotazione | 90 giorni |
| Accessi al bot, anche rifiutati | File e SQLite | 12 mesi |

Ogni riga: data e ora, livello, modulo, dispositivo, evento, dettaglio. Mai token o password.

## 9. Dashboard

- Riepilogo: su, giù, in manutenzione, problemi aperti
- Elenco filtrabile e scheda del dispositivo con storico eventi
- Modifica di nome, profilo, allarmi, manutenzione
- Accesso con password, solo da rete interna

## 10. Bot Telegram

```
Stato generale
 |- Problemi -> elenco -> dettaglio
 |- Server   -> dispositivo -> Risorse / Servizi / Storico
 |- PC
 |- Rete
```

- Risponde solo al tuo ID; il resto viene ignorato e registrato
- Long polling, nessuna porta aperta sul router
- Nessuna modifica ai dati
- Notifiche automatiche: all'apertura di un problema e al rientro, mai per dispositivi in manutenzione

## 11. Controllo del controllore

Un segnale periodico verso un controllo esterno, che avvisa se smette di arrivare. Servizio da scegliere.

## 12. Fasi

0 Regole, 1 Raccolta, 2 Agenti, 3 Stati e allarmi, 4 Spegnimento, 5 Dashboard, 6 Bot, 7 Rifiniture.

## 13. Decisioni confermate

1. Il bot invia notifiche automatiche di allarme, ma non esegue comandi
2. I nuovi dispositivi partono in "solo traccia"
3. Soglie, tempi e conservazione delle sezioni 5-8 accettati
4. Il ping ai dispositivi "sempre acceso" lo fa METATRON
5. Da SCONOSCIUTO si esce con la prima scansione valida; l'utente può comunque assegnare a mano nome e profilo
6. Un avviso di spegnimento ricevuto in IN VERIFICA porta a SPENTO
7. NetAlertX è già installato in un container Docker su 10.1.2.11, versione 26.9.0

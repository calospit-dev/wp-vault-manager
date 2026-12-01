[Read in English](README.md)

# WP-Vault Manager

![Preview](docs/images/preview.jpg)

Orchestratore leggero in Python e interfaccia web per il backup di siti WordPress, progettato per NAS e server locali.

## Funzionalità

- **Pannello di Controllo Web (`web/index.html`):** gestisci i siti WordPress, avvia i backup e controlla lo stato.
- **Motore di Backup (`engine/backup_engine.py`):** archiviazione automatica dei file e dump del database (`dumper/`).
- **Zero-Database Config:** configurazione tramite semplici file JSON (`data/sites.example.json`, `data/settings.example.json`).

## Requisiti

- Python 3.9+

## Avvio rapido

1. Copia `data/sites.example.json` in `data/sites.json` e `data/settings.example.json` in `data/settings.json`.
2. Avvia il server locale:
   ```bash
   python server.py
   ```
   Su Windows puoi anche avviare `AVVIA_DEMO_LOCALE.bat`.
3. Esegui i test:
   ```bash
   pytest tests/
   ```

## Licenza

MIT

## Evoluzione e Changelog

- **Fase 1 — Motore Backup e Dump:** Archiviazione automatica file WordPress e dump database.
- **Fase 2 — Pannello Web (`v1.0.0`):** Aggiunta configurazione JSON senza database e interfaccia web di gestione (`web/index.html`).

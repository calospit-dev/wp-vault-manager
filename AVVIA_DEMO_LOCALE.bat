@echo off
title CALOS WP-VAULT MANAGER - DEMO LOCALE (:8090)
color 0B
cls
echo ==============================================================================
echo           CALOS WP-VAULT MANAGER - AVVIO DEMO LOCALE INTERATTIVA
echo ==============================================================================
echo.
echo  [+] Inizializzazione ambiente Python in corso...
echo  [+] Cartella: %~dp0
echo  [+] Apertura browser su: http://localhost:8090
echo.
echo  ----------------------------------------------------------------------------
echo  Tutti i componenti (Web UI, Motore Zero-Plugin, FTP, Compressione ZIP)
echo  sono attivi e funzionanti in locale.
echo.
echo  Premi CTRL+C per arrestare il server quando hai finito la prova.
echo  ----------------------------------------------------------------------------
echo.

cd /d "%~dp0"
start "" http://localhost:8090
python server.py 8090

pause

# QKD-CTF

Repository di challenge CTF a tema BB84 (Quantum Key Distribution), con focus su
attacchi man-in-the-middle e impatto della misura quantistica sulla sicurezza.

## Contenuto del repository

- Unauthenticated-channel
  Challenge BB84 con canale classico intenzionalmente non autenticato.
  Focus: exploit logico/protocollo tramite manipolazione del classical channel.

- Unideal-QKD
  Challenge BB84 con soglia QBER e strategia attesa di partial intercept-resend.
  Focus: trade-off tra informazione raccolta e rilevabilita statistica.

## Differenza principale tra le due challenge

- Unauthenticated-channel:
  La vulnerabilita centrale e nel canale classico non autenticato, che permette
  forgiatura e lettura dei messaggi di riconciliazione.

- Unideal-QKD:
  L'attaccante non vince con una semplice manipolazione classica; deve gestire
  l'intercettazione quantistica in modo selettivo per restare sotto soglia QBER.

## Struttura

QKD-CTF/
- Unauthenticated-channel/
- Unideal-QKD/

## Requisiti

- Docker + Docker Compose
- (Opzionale) Python 3.11+ per eseguire solver localmente senza container Eve

## Quick start

### Unauthenticated-channel

1. cd Unauthenticated-channel
2. docker compose up -d --build
3. docker compose exec eve bash
4. Esegui exploit custom oppure script in solution/

### Unideal-QKD

1. cd Unideal-QKD
2. docker compose up -d --build
3. docker compose exec eve bash
4. python /workspace/solution/solve.py

## Obiettivi didattici

- Comprendere basi Z/X e sifting BB84
- Capire perche la misura introduce disturbo osservabile
- Collegare quantitativamente strategia di attacco e QBER
- Distinguere debolezze implementative classiche da limiti fisici del protocollo

## Note

Ogni sotto-cartella ha un README dedicato con API, flusso challenge, setup e tuning.

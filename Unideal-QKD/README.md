# Unideal-QKD — BB84 QBER Threshold Challenge

> Intercetta il canale quantistico tra Alice e Bob, ma senza farti scoprire.

## Panoramica

Questa challenge implementa una simulazione BB84 in cui il giocatore impersona Eve.
L'obiettivo e recuperare la flag cifrata ottenendo abbastanza informazione sulla chiave,
restando sotto la soglia di QBER (Quantum Bit Error Rate) usata da Alice e Bob per decidere
se abortire la sessione.

La strategia attesa è un partial intercept-resend: intercettare solo una frazione dei qubit.

## Architettura

La challenge usa 2 container:

- challenge: servizio Flask che simula Alice, Bob, sifting, QBER sampling e cifratura flag
- eve: shell del giocatore con briefing e script di riferimento

Schema logico:

Alice -> (qubit) -> Eve action (PASS o MEASURE) -> Bob

Poi il server esegue:

1. sifting (matching basis Alice/Bob)
2. test sample per stima QBER
3. accept/abort sulla soglia
4. cifratura flag se accepted

## API della challenge

Base URL locale: http://localhost:5005

### 1) Avvio sessione

POST /session/start

Body:

{ "n": 512 }

Risposta (esempio):

{
  "session_id": "...",
  "n": 512,
  "qber_threshold": 0.10,
  "test_fraction": 0.20,
  "natural_noise": 0.015
}

### 2) Prossimo qubit

GET /session/<sid>/next

Risposta:

- { "done": false, "index": i } finche ci sono qubit
- { "done": true } a fine stream

### 3) Azione di Eve sul qubit corrente

POST /session/<sid>/action

Body possibili:

- { "action": "PASS" }
- { "action": "MEASURE Z" }
- { "action": "MEASURE X" }

Se Eve misura, la risposta include il risultato di misura:

{ "ok": true, "index": i, "eve_result": 0|1 }

### 4) Chiusura sessione

POST /session/<sid>/finalize

Risposta (campi principali):

- accepted
- qber_est
- qber_threshold
- alice_bases
- bob_bases
- sifted_indices
- sample_indices
- key_indices
- material_indices
- revealed_sample
- ciphertext_b64 (solo se accepted)

## Flusso di gioco consigliato

1. Start session
2. Loop su /next e invio azione per ogni indice
3. Finalize
4. Se accepted, prova a ricostruire i bit in material_indices e decifra
5. Ripeti su piu sessioni per accumulare bit affidabili

## Strategia attesa (spoiler leggero)

Un full intercept-resend tende a introdurre circa 25% di errore sui bit sifted in modello ideale,
quindi viene rilevato da soglie realistiche (es. 10%).

Con intercettazione parziale di frazione p, il contributo atteso al QBER e circa:

QBER_attack ~= 0.25 * p

Con rumore naturale, conviene tenere p sotto il budget disponibile e usare sessioni multiple
per accumulare informazione.

## Parametri configurabili

In docker-compose.yml:

- FLAG
- QBER_THRESHOLD (default 0.10)
- TEST_FRACTION (default 0.20)
- NATURAL_NOISE (default 0.015)
- MIN_KEY_BITS (default 64)
- FLAG_KEY_BITS (default 48)
- MASTER_POOL (default 2048)

## File principali

- challenge_service.py: logica challenge
- session.py: dataclass stato sessione
- utilities.py: primitive BB84, rumore e cifratura
- solution/solve.py: solver di riferimento
- eve/welcome.py: briefing in shell
- docker-compose.yml: orchestrazione

## Quick start

Da Unideal-QKD:

1. docker compose up -d --build
2. docker compose exec eve bash
3. python /workspace/solution/solve.py

Oppure da host:

python solution/solve.py

## Pulizia

docker compose down -v

## Note per chi organizza

Per aumentare difficolta:

- riduci QBER_THRESHOLD
- aumenta TEST_FRACTION
- riduci FLAG_KEY_BITS o limita numero sessioni

Per renderla piu introduttiva:

- abbassa NATURAL_NOISE
- alza leggermente QBER_THRESHOLD
- aumenta n per stabilizzare le statistiche

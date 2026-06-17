# Quantum Heist — BB84 QKD CTF Challenge

> **Intercetta lo scambio di chiavi quantistiche tra Alice e Bob e ruba la flag.**

## Panoramica

Questa CTF simula il protocollo **BB84** per la Quantum Key Distribution (QKD) tra due parti — **Alice** e **Bob** — che comunicano attraverso un **Quantum Channel** e un **Classical Channel**. Il partecipante impersona **Eve**, un attaccante Man-in-the-Middle che ha accesso diretto ad entrambi i canali.

```
Alice ──── qubit ────►  Quantum Channel  ────►  Bob
Alice ◄── classical ──► Classical Channel ◄──►  Bob
                              ▲
                           Eve (tu)
```

## Cenni di meccanica quantistica

Per capire il protocollo BB84 servono pochi concetti di meccanica quantistica, qui presentati
nel caso più semplice: il qubit.

### Stato quantistico (Postulato 1)

Lo stato di un qubit è un **vettore unitario** in uno spazio di Hilbert bidimensionale
$\mathcal{H} = \mathbb{C}^2$. Si usa la notazione *ket* di Dirac $\lvert \psi\rangle$ per indicare il vettore colonna:

$$\lvert \psi\rangle = \alpha\lvert 0\rangle + \beta\lvert 1\rangle \in \mathcal{H}, \qquad \alpha,\beta\in\mathbb{C},\quad \lvert\alpha\rvert^2+\lvert\beta\rvert^2=1$$

Quando entrambi i coefficienti $\alpha$ e $\beta$ sono non nulli, lo stato si dice
in **sovrapposizione** rispetto alla base $\lbrace \lvert 0\rangle,\lvert 1\rangle\rbrace$: il
qubit non è "né $\lvert 0\rangle$ né $\lvert 1\rangle$", ma una combinazione lineare di entrambi.

I vettori $\lbrace \lvert 0\rangle,\lvert 1\rangle\rbrace$ formano la **base computazionale** $\mathcal{Z}$:

$$\lvert 0\rangle = \begin{bmatrix}1 & 0\end{bmatrix}^\mathrm{T}, \qquad \lvert 1\rangle =
\begin{bmatrix}0 & 1\end{bmatrix}^\mathrm{T}.$$

> **Cos'è una base?** Un insieme di vettori $\lbrace \lvert e_0\rangle,\lvert e_1\rangle\rbrace$
> è una **base ortonormale** di $\mathbb{C}^2$ se i vettori sono ortogonali
> ($\langle e_0\vert e_1\rangle = 0$) e normalizzati ($\langle e_i\vert e_i\rangle = 1$). Ogni stato
> $\lvert \psi\rangle$ si può scrivere come combinazione lineare degli elementi della base:
> $\lvert \psi\rangle = \alpha\lvert e_0\rangle + \beta\lvert e_1\rangle$.

Ricorda che non esiste una sola base ortonormale di uno spazio vettoriale.
Un'altra base ortonormale utile nel BB84 è la **base di Hadamard** $\mathcal{X}$:

$$\lvert +\rangle = \frac{\lvert 0\rangle+\lvert 1\rangle}{\sqrt{2}}, \qquad \lvert -\rangle = \frac{\lvert 0\rangle-\lvert 1\rangle}{\sqrt{2}}$$

> **Esempio.** Nella base computazionale, $\lvert +\rangle$ ha coefficienti $\alpha = \beta = \frac{1}{\sqrt{2}}$, quindi è una **sovrapposizione bilanciata** di $\lvert 0\rangle$ e $\lvert 1\rangle$. Viceversa, $\lvert 0\rangle$ espresso nella base di Hadamard diventa $\lvert 0\rangle = \frac{\lvert +\rangle+\lvert -\rangle}{\sqrt{2}}$, sovrapposizione bilanciata di $\lvert +\rangle$ e $\lvert -\rangle$. Lo stesso stato fisico appare "definito" o "in sovrapposizione" a seconda della base in cui lo si decompone.

### Misura (Postulato 2 — regola di Born)

Una misura su un qubit è descritta da un **osservabile**, cioè un operatore
hermitiano $\mathbf{O}$ con autovalori $\lbrace0,1\rbrace$ e autovettori ortonormali
$\lbrace \lvert e_0\rangle,\lvert e_1\rangle\rbrace$.

> **Cosa significa hermitiano?** Un operatore $\mathbf{O}$ è hermitiano se coincide
> con il proprio aggiunto: $\mathbf{O} = \mathbf{O}^\dagger$. Questo garantisce due
> proprietà fondamentali: (1) gli autovalori sono **reali** (i risultati della
> misura sono numeri reali) e (2) gli autovettori corrispondenti ad autovalori
> distinti sono **ortogonali** (i possibili risultati si escludono a vicenda).

Quando misuriamo $\lvert \psi\rangle$ con
l'osservabile $\mathbf{O}$:

- **Probabilità** di ottenere il risultato $i$:
$$\mathbb{P}\lbrace i\rbrace = \lvert\langle e_i\vert \psi\rangle\rvert^2$$
- **Collasso**: dopo la misura, lo stato diventa $\lvert e_i\rangle$ (il qubit "collassa"
  nell'autovettore corrispondente al risultato).

Nel BB84 usiamo due osservabili:

| Osservabile | Autovettori | Base corrispondente |
|:-----------:|:-----------:|:-------------------:|
| $\mathbf{Z}$ | $\lvert 0\rangle,\lvert 1\rangle$ | $\mathcal{Z}$ (computazionale) |
| $\mathbf{X}$ | $\lvert +\rangle,\lvert -\rangle$ | $\mathcal{X}$ (Hadamard) |

> **Esempio — misura compatibile.** Alice prepara $\lvert +\rangle$ (base $\mathcal{X}$,
> bit $0$). Bob misura con $\mathbf{X}$:
> $$\mathbb{P}\lbrace0\rbrace = \left\lvert\langle +\vert +\rangle\right\rvert^2 = 1, \qquad \mathbb{P}\lbrace1\rbrace = \left\lvert\langle -\vert +\rangle\right\rvert^2 = 0$$
> Bob ottiene $0$ con certezza — lo **stesso bit** di Alice.

> **Esempio — misura incompatibile.** Alice prepara $\lvert +\rangle$ (base $\mathcal{X}$,
> bit $0$). Bob misura con $\mathbf{Z}$:
> $$\mathbb{P}\lbrace0\rbrace = \left\lvert\langle 0\vert +\rangle\right\rvert^2 = \frac{1}{2}, \qquad \mathbb{P}\lbrace1\rbrace = \left\lvert\langle 1\vert +\rangle\right\rvert^2 = \frac{1}{2}$$
> Bob ottiene $0$ o $1$ con uguale probabilità — il risultato è **casuale** e
> l'informazione originale è persa.

### No-cloning theorem

Non esiste alcuna operazione fisica che copi uno stato quantistico sconosciuto:

$$\not\exists\; \mathbf{U} \mathrm{ unitario}: \quad \mathbf{U}\lvert \psi\rangle\lvert 0\rangle = \lvert \psi\rangle\lvert \psi\rangle \quad \forall\lvert \psi\rangle$$

Questo è cruciale per la sicurezza del BB84: Eve **non può duplicare** i qubit in
transito per misurarne una copia e lasciare l'originale intatto. Qualsiasi tentativo
di misura altera irreversibilmente lo stato.

> **Conseguenza pratica.** Se Eve intercetta un qubit e lo misura con la base
> sbagliata, il qubit collassa in uno stato diverso da quello originale. Quando
> Bob lo misurerà, otterrà errori rilevabili. Il BB84 sfrutta questo principio
> per rilevare le intercettazioni (anche se, in questa CTF, il canale classico
> non autenticato permette a Eve di aggirare il problema forgiando la keep list).

## Come funziona il protocollo BB84

### 1. Preparazione (Alice)
Alice genera `n` **bits** casuale e li codifica in qubits, scegliendo per ogni bit
una **base** casuale tra $\lbrace \lvert 0\rangle,\lvert 1\rangle\rbrace$ e
$\lbrace \lvert +\rangle,\lvert -\rangle\rbrace$, rispettivamente base $\mathcal{Z}$ (composta
di autovettori di $\mathbf{Z}$) e base $\mathcal{X}$ (composta di autovettori di $\mathbf{X}$).

| Base | Bit 0 | Bit 1 |
|------|-------|-------|
| $\mathcal{Z}$    | \|0⟩  | \|1⟩  |
| $\mathcal{X}$    | \|+⟩  | \|−⟩  |

> Se la stringa di bits fosse
> $$\mathbf{x} = \left[0,1,0,0\right]$$
> e le basi scelte
> $$\mathbf{b} = \left[ \mathcal{X}, \mathcal{Z}, \mathcal{Z}, \mathcal{Z}\right];$$
> i qubits preparati sarebbero
> $$\mathbf{q} = \left[ \lvert +\rangle, \lvert 1\rangle, \lvert 0\rangle, \lvert 0\rangle\right].$$

I qubits vengono inviati nel **Quantum Channel**.

### 2. Misura (Bob)
Bob preleva i qubit dal canale e li misura ciascuno con un **operatore di misura** scelto
casualmente tra $\mathbf{Z}$ e $\mathbf{X}$. Per la **Born's rule**:
- Se l'operatore di misura di Bob è **compatibile** con la base di codifica di Alice (es. $\mathbf{X}$ su $\mathcal{X}$, oppure $\mathbf{Z}$ su $\mathcal{Z}$) → ottiene come risultato lo **stesso bit** (deterministico)
- Se l'operatore è **incompatibile** con la base di codifica → il risultato è **casuale** e
  uniformemente distribuito tra $0$ e $1$

> Nell'esempio di prima, se Bob sceglie come misure
> $$\mathbf{m} = \left[ \mathbf{X}, \mathbf{X}, \mathbf{Z}, \mathbf{X}\right],$$
> otterrà come risultati gli stessi bit codificati da Alice quando
> l'operatore di misura è compatibile con la base di codifica, e un risultato
> casuale quando è incompatibile. Analizziamo posizione per posizione:
>
> | Posizione | Qubit di Alice | Base di codifica | Operatore di misura | Compatibili? | Risultato |
> |:---------:|:--------------:|:----------------:|:-------------------:|:-------------:|:---------:|
> | 0 | $\lvert +\rangle$ | $\mathcal{X}$ | $\mathbf{X}$ | ✅ Sì | $0$ (deterministico) |
> | 1 | $\lvert 1\rangle$ | $\mathcal{Z}$ | $\mathbf{X}$ | ❌ No | $0$ o $1$ (casuale, 50/50) |
> | 2 | $\lvert 0\rangle$ | $\mathcal{Z}$ | $\mathbf{Z}$ | ✅ Sì | $0$ (deterministico) |
> | 3 | $\lvert 0\rangle$ | $\mathcal{Z}$ | $\mathbf{X}$ | ❌ No | $0$ o $1$ (casuale, 50/50) |
>
> In breve: $\mathbf{X}$ è compatibile con $\mathcal{X}$ e $\mathbf{Z}$ è compatibile con $\mathcal{Z}$,
> perché l'operatore misura nella base i cui autovettori sono gli stessi usati per la codifica.
>
> Supponiamo che il caso abbia dato a Bob i risultati:
> $$\mathbf{r} = \left[ 0, 1, 0, 1 \right]$$
> I bit alle posizioni 0 e 2 sono **certi** (uguali a quelli di Alice),
> mentre quelli alle posizioni 1 e 3 sono **inaffidabili**.

### 3. Riconciliazione (Canale Classico)
Alice e Bob si scambiano le informazioni sulle basi/operatori usati, sul canale classico (pubblico):
1. Alice pubblica le sue **basi di codifica** (destinatario: Bob)
2. Bob pubblica i suoi **operatori di misura** (destinatario: Alice)
3. Alice calcola la **keep list**: le posizioni dove operatore di misura e base di codifica sono **compatibili**
4. Alice pubblica la `keep` list (destinatario: Bob)

> Continuando l'esempio, Alice e Bob si scambiano:
> $$\mathrm{basi di codifica di Alice} = \left[ \mathcal{X}, \mathcal{Z}, \mathcal{Z}, \mathcal{Z}\right]$$
> $$\mathrm{operatori di misura di Bob} = \left[ \mathbf{X}, \mathbf{X}, \mathbf{Z}, \mathbf{X}\right]$$
>
> Alice confronta e vede che sono compatibili alle posizioni **0** ($\mathcal{X} \leftrightarrow \mathbf{X}$) e **2** ($\mathcal{Z} \leftrightarrow \mathbf{Z}$), quindi:
> $$\mathrm{keep} = \left[0, 2\right]$$

### 4. Chiave condivisa
Entrambi estraggono i bit misurati solo alle posizioni nella keep list → **sifted key**. Questa viene hashata con SHA-256 per derivare la chiave di cifratura.

> Alice prende i suoi bit originali alle posizioni $\left[0,2\right]$:
> $$\mathrm{sifted\_alice} = \left[0, 0\right]$$
> Bob prende i suoi risultati alle stesse posizioni:
> $$\mathrm{sifted\_bob} = \left[0, 0\right].$$
> Le due sifted key sono **identiche** perché abbiamo tenuto solo le posizioni dove operatore di misura e base di codifica erano compatibili. La chiave finale è $k = \mathrm{SHA-256}\left(\mathrm{``00''}\right)$.

### 5. Flag cifrata
Bob cifra la flag con un **XOR + SHA256-stream cipher** usando la chiave derivata e la serve all'endpoint `GET /session/<sid>/flag`.

## Architettura Docker

Il progetto è composto da **4 container**:

| Container | Ruolo | Porta | File |
|-----------|-------|-------|------|
| **channel** | Quantum + Classical Channel | 5003 | `channel_service.py` |
| **alice** | Genera qubit e gestisce riconciliazione | 5001 | `alice_service.py` |
| **bob** | Misura qubit e serve la flag cifrata | 5002 | `bob_service.py` |
| **eve** | Shell del partecipante (attaccante) | — | `Dockerfile.eve` |

### Struttura dei file

```
.
├── channel_service.py    # Servizio Quantum + Classical Channel
├── alice_service.py      # Servizio Alice
├── bob_service.py        # Servizio Bob
├── session.py            # Dataclass per le sessioni
├── utilities.py          # Helpers: QuTiP states, SHA-256, XOR, basi casuali
├── common.py             # Helper Flask condiviso (require_session)
├── Dockerfile            # Immagine per alice, bob, channel
├── Dockerfile.eve        # Immagine per Eve (solo requests, numpy, nano/vim)
├── docker-compose.yml    # Orchestrazione dei 4 container
├── requirements.txt      # Dipendenze Python (flask, qutip, requests, numpy)
├── eve/
│   └── welcome.py        # Banner e briefing mostrato all'avvio della shell Eve
└── solution/
    └── solve.py          # Soluzione dell'attacco (NON inclusa nel container Eve)
```

## Quick Start

```bash
# Avvia tutti i container
docker compose up -d --build

# Entra nel container di Eve
docker compose exec eve bash
```

All'apertura della shell vedrai il **briefing** con l'architettura, le API disponibili e gli hint.

## API Reference

### Channel Service (`http://channel:5003`)

#### Quantum Channel
| Metodo | Endpoint | Descrizione |
|--------|----------|-------------|
| `POST` | `/session` | Registra una nuova sessione (`{"sid": "...", "n": 256}`) |
| `POST` | `/session/<sid>/quantum/send` | Alice invia qubit (`{"qubits": [{"basis":"Z","bit":"0"}, ...]}`) |
| `GET`  | `/session/<sid>/quantum/list` | Lista i token qubit in transito |
| `POST` | `/session/<sid>/quantum/measure` | Misura un qubit (one-shot, Born rule) (`{"qid":"...","basis":"X"}`) |
| `POST` | `/session/<sid>/quantum/inject` | Inietta un nuovo qubit ad un indice (`{"basis":"X","bit":1,"index":3}`) |

#### Classical Channel
| Metodo | Endpoint | Descrizione |
|--------|----------|-------------|
| `POST` | `/session/<sid>/classic` | Invia un messaggio (`{"to":"bob","type":"keep","keep":[...]}`) |
| `GET`  | `/session/<sid>/classic/<party>` | Preleva il prossimo messaggio per `alice` o `bob` (pop) |

### Alice Service (`http://alice:5001`)

| Metodo | Endpoint | Descrizione |
|--------|----------|-------------|
| `POST` | `/session` | Crea sessione, genera qubit, li invia al canale (`{"n": 256}`) |
| `POST` | `/session/<sid>/reconcile` | Legge le basi di Bob, calcola e pubblica la keep list |

### Bob Service (`http://bob:5002`)

| Metodo | Endpoint | Descrizione |
|--------|----------|-------------|
| `POST` | `/session` | Entra nella sessione, preleva e misura i qubit (`{"session_id":"...","n":256}`) |
| `GET`  | `/session/<sid>/flag` | Legge la keep list dal canale, deriva la chiave, restituisce la flag cifrata \lvert 

## La vulnerabilità

Il canale classico **non ha autenticazione**. Chiunque conosca il `session_id` può:

1. **Leggere** i messaggi destinati ad Alice o Bob (`GET /classic/<party>`)
2. **Scrivere** messaggi falsi a nome di chiunque (`POST /classic`)
3. **Misurare** qubit in transito nel canale quantistico
4. **Iniettare** nuovi qubit nel canale quantistico

Questo è realistico: nel mondo reale, BB84 è sicuro **solo se il canale classico è autenticato**. Senza autenticazione, Eve può eseguire un attacco **intercept-resend** perfetto.

## Strategia di attacco (spoiler)

<details>
<summary>⚠️ Clicca per vedere la soluzione</summary>

### Intercept-Resend con Keep list forgiata

1. **Trigger Alice**: `POST /session` su Alice → ottieni il `session_id`. I qubit vanno nel canale.
2. **Intercetta qubit**: `GET /quantum/list` → per ogni qubit, `POST /quantum/measure` con basi casuali di Eve.
3. **Re-inietta qubit**: Per ogni posizione, `POST /quantum/inject` con il risultato misurato da Eve nella stessa base.
4. **Trigger Bob**: `POST /session` su Bob → Bob misura i qubit di Eve (non quelli di Alice).
5. **Ruba le basi**: `GET /classic/bob` (ruba `alice_bases`), `GET /classic/alice` (ruba `bob_bases`).
6. **Forgia la keep list**: Includi solo le posizioni dove `alice_basis == eve_basis == bob_basis`. → **0% errori**.
7. **Invia keep a Bob**: `POST /classic` con `{"to":"bob","type":"keep","keep":[...]}`.
8. **Deriva la chiave**: Stessi bit di Eve alle posizioni della keep → stessa sifted key → stessa chiave SHA-256.
9. **Decifra**: `GET /flag` da Bob, XOR il ciphertext con il key-stream SHA-256.

La keep list forgiata include $\approx25\%$ delle posizioni originali ($1/4$ di probabilità che 3 basi casuali coincidano), ma è sufficiente per derivare una chiave valida.

La soluzione completa è in [`solution/solve.py`](solution/solve.py).

</details>

## Simulazione quantistica

I qubit sono simulati con **QuTiP** (Quantum Toolbox in Python):

- Gli stati sono vettori ket reali: $\lvert 0\rangle$, $\lvert 1\rangle$, $\lvert +\rangle =
  \frac{\lvert 0\rangle + \lvert 1\rangle}{\sqrt{2}}$, $\lvert -\rangle =
  \frac{\lvert 0\rangle - \lvert 1\rangle}{\sqrt{2}}$
- La misura usa la **regola di Born**: la probabilità di ottenere $0$ dato che
  si è ricevuto un certo stato $\lvert \psi\rangle$ è $\lvert\!\langle 0\vert\psi\rangle\!\rvert^2$
- Ogni qubit può essere misurato **una sola volta** (no-cloning theorem simulato
  via flag `measured`).
- Il collasso dello stato è intrinsecamente modellato: dopo la misura, il token è invalidato

## Personalizzazione

Per cambiare la flag, modifica la variabile `FLAG` nel `docker-compose.yml`:

```yaml
bob:
  environment:
    - FLAG=CTF{la_tua_flag_personalizzata}
```

Per cambiare il numero di qubit di default, passa `n` nella richiesta a Alice:

```json
{"n": 512}
```

## Cleanup

```bash
docker compose down -v
```

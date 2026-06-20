# 🎯 Price Reaction Game

[![GenLayer](https://img.shields.io/badge/GenLayer-Intelligent%20Contract-6C5CE7?style=flat-square)](https://genlayer.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-Vite-61DAFB?style=flat-square&logo=react&logoColor=white)](https://vitejs.dev/)
[![Status](https://img.shields.io/badge/Status-Active-success?style=flat-square)](#)

A GenLayer Intelligent Contract game where players submit natural-language predictions and reactions to real-world asset price movements. The contract autonomously fetches live prices, gathers market context, and uses an LLM-as-judge to score every submission — fully on-chain, fully non-deterministic, fully verifiable through validator consensus.

---

## 🧠 How It Works

1. **Start a Round** — Anyone can kick off a round for a supported asset (`BTC`, `ETH`, `SOL`, or any local/regional asset). The contract fetches the current price at round start.
2. **Submit Reactions** — Players write a free-text prediction or reaction about where the price is headed and why.
3. **Resolve the Round** — Once resolved, the contract fetches the closing price, pulls fresh market news/context, and asks an LLM to judge every submission against four weighted criteria.
4. **Results, On-Chain** — Scores, rankings, feedback, and a declared winner are persisted permanently and queryable by round ID.

### Scoring Rubric (100 pts)

| Criteria | Weight |
|---|---|
| Accuracy & Relevance | 40 pts |
| Strategic Quality | 30 pts |
| Creativity & Clarity | 20 pts |
| Educational Value | 10 pts |

---

## 🏗️ Architecture

- **Crypto assets** (`BTC`, `ETH`, `SOL`): price fetched from the Coinbase spot price API and validated across validators using `gl.eq_principle.strict_eq` — a single deterministic numeric field, so validators must agree exactly.
- **Local/regional assets**: price is extracted from a web search result by an LLM, validated using `gl.eq_principle.prompt_non_comparative` with a tolerance band, since LLM phrasing/extraction can vary slightly between validators.
- **Round resolution**: combines price data, fresh news context, and all player submissions into a single LLM judging prompt, validated non-comparatively against a structural/content rubric (valid JSON, required keys, scores in range).

See [`docs/architecture.md`](docs/architecture.md) for the full breakdown of contract state, methods, and consensus design.

---

## 📂 Repository Structure

```
genlayer-price-reaction-game/
├── contract/
│   └── contract.py          # GenLayer Intelligent Contract (PriceReactionGame)
├── frontend/                # React + Vite frontend (scaffold)
│   ├── src/
│   │   ├── components/
│   │   └── lib/
│   └── public/
├── docs/
│   └── architecture.md      # Contract design & consensus notes
├── LICENSE
└── README.md
```

---

## 🚀 Deployed Contract

- **Network:** GenLayer Testnet
- **Contract Address:** [`0xA9Ab2D437F5ABD2C1C343F21712bdfA9f5841F00`](https://studio.genlayer.com/?import-contract=0xA9Ab2D437F5ABD2C1C343F21712bdfA9f5841F00)
- **Frontend:** _coming soon_

---

## 🔧 Contract Interface

### Write Methods

| Method | Description |
|---|---|
| `start_new_round(asset: str)` | Starts a new round and captures the start price for the given asset. |
| `submit_reaction(reaction_text: str)` | Submits a player's natural-language reaction for the active round. |
| `resolve_round()` | Fetches the end price + context, judges all submissions, persists results. |

### View Methods

| Method | Description |
|---|---|
| `get_current_round()` | Returns the active round's state and submissions, or a "no active round" status. |
| `get_round_result(round_id: u32)` | Returns the full JSON result of a completed round. |
| `get_latest_round_id()` | Returns the most recent round ID. |

---

## 🛠️ Local Development

### Contract

The contract is deployed and tested via [GenLayer Studio](https://studio.genlayer.com/). To deploy your own copy:

1. Open [GenLayer Studio](https://studio.genlayer.com/)
2. Paste in the contents of `contract/contract.py`
3. Deploy with no constructor arguments
4. Interact via the Studio UI or `genlayer-js`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

See [`frontend/README.md`](frontend/README.md) for frontend-specific setup.

---

## 📜 License

MIT — see [LICENSE](LICENSE)

# Price Reaction Game — Frontend (Scaffold)

A minimal React + Vite scaffold for interacting with the `PriceReactionGame`
GenLayer Intelligent Contract. This is **not** a finished UI — it's a starting
point with the GenLayer client wiring already in place, ready to be styled
and fleshed out (or imported into Lovable).

## What's here

- `src/lib/genlayerClient.js` — `genlayer-js` read/write client setup and
  one helper function per contract method.
- `src/components/RoundStatus.jsx` — fetches and displays the active round.
- `src/components/ReactionForm.jsx` — form to submit a reaction (needs a
  connected wallet client passed in as a prop).
- `src/App.jsx` — wires the above together. Wallet connection is stubbed
  out (`writeClient = null`) — connect a wallet (e.g. MetaMask via
  `genlayer-js`) and pass the resulting client through.

## Getting started

```bash
npm install
npm run dev
```

## What's still needed

- [ ] Wallet connection flow (MetaMask / GenLayer-compatible wallet)
- [ ] "Start Round" UI (asset picker + start button)
- [ ] "Resolve Round" UI (likely admin/anyone-can-trigger button)
- [ ] Round history view using `get_round_result` / `get_latest_round_id`
- [ ] Styling
- [ ] Error/loading states polish

## Contract address

```
0xA9Ab2D437F5ABD2C1C343F21712bdfA9f5841F00
```

Already set in `src/lib/genlayerClient.js` as `CONTRACT_ADDRESS`.

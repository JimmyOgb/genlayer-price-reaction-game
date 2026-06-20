# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
from genlayer import *
import json


class PriceReactionGame(gl.Contract):
    """
    Price Reaction Game — GenLayer Intelligent Contract
    Players submit natural language reactions to price movements.
    The contract fetches real prices and uses an LLM to judge reactions.
    """

    # ── State variables ───────────────────────────────────────────────────────
    # GenVM requires sized integers (u32/i64), not plain `int`
    # TreeMap keys must be str, not int — store round_id as str key
    current_round_id: u32
    rounds: TreeMap[str, str]        # str(round_id) → JSON result string

    # Active-round state stored as flat primitives (no Optional[dict] in GenVM)
    round_active: bool
    round_asset: str
    round_start_price: float
    round_submissions: TreeMap[str, str]   # sender_address → reaction_text

    def __init__(self):
        self.current_round_id = u32(0)
        self.rounds = TreeMap()
        self.round_active = False
        self.round_asset = ""
        self.round_start_price = 0.0
        self.round_submissions = TreeMap()

    # ── Internal helpers (called only inside nondet blocks) ───────────────────

    def _do_fetch_crypto_price(self, asset: str) -> float:
        """Must be called inside a nondet block."""
        url = f"https://api.coinbase.com/v2/prices/{asset}-USD/spot"
        resp = gl.nondet.web.request(url, method="GET")
        if resp.status_code != 200:
            raise Exception(f"Coinbase API error {resp.status_code}")
        data = json.loads(resp.body.decode("utf-8"))
        return float(data["data"]["amount"])

    def _do_fetch_local_price(self, asset: str) -> float:
        """Must be called inside a nondet block. Uses LLM to parse search result."""
        url = (
            "https://www.google.com/search?q="
            + asset.replace(" ", "+")
            + "+current+price+Nigeria+Naira"
        )
        resp = gl.nondet.web.request(url, method="GET")
        html = resp.body.decode("utf-8")[:2000]
        prompt = (
            f"From the following web content, extract the current market price of "
            f"'{asset}' in Nigerian Naira (NGN). "
            f"Return ONLY a JSON object: {{\"price\": <number>}}. "
            f"If the price cannot be found, return {{\"price\": 0}}. "
            f"No markdown, no explanation.\n\nContent:\n{html}"
        )
        result = gl.nondet.exec_prompt(prompt, response_format="json")
        if not isinstance(result, dict):
            return 0.0
        try:
            return float(result.get("price", 0))
        except (TypeError, ValueError):
            return 0.0

    def _do_fetch_context(self, asset: str) -> str:
        """Must be called inside a nondet block."""
        url = (
            "https://www.google.com/search?q="
            + asset.replace(" ", "+")
            + "+price+news+today"
        )
        resp = gl.nondet.web.request(url, method="GET")
        return resp.body.decode("utf-8")[:1200]

    # ── Write methods ─────────────────────────────────────────────────────────

    @gl.public.write
    def start_new_round(self, asset: str):
        """Start a new price-reaction round for the given asset."""
        if self.round_active:
            raise Exception("A round is already active. Resolve it first.")
        if not asset or not asset.strip():
            raise Exception("Asset name must not be empty.")

        asset_upper = asset.upper().strip()
        is_crypto = asset_upper in ("BTC", "ETH", "SOL")

        if is_crypto:
            # Crypto: fetch price via Coinbase API
            # strict_eq works here because we extract a single numeric field
            # that should be identical (or near-identical) across validators
            asset_copy = asset_upper  # capture for closure

            def fetch_crypto():
                return self._do_fetch_crypto_price(asset_copy)

            start_price = gl.eq_principle.strict_eq(fetch_crypto)
        else:
            # Local asset: LLM extracts price from a web page.
            # Use non_comparative since LLM phrasing differs per validator.
            asset_copy = asset_upper

            def fetch_local():
                return self._do_fetch_local_price(asset_copy)

            start_price = gl.eq_principle.prompt_non_comparative(
                fetch_local,
                "The returned price must be a non-negative number representing "
                "the approximate current market price of the asset. "
                "Values within 10% of each other are acceptable.",
            )

        self.current_round_id = u32(self.current_round_id + u32(1))
        self.round_active = True
        self.round_asset = asset_upper
        self.round_start_price = start_price
        self.round_submissions = TreeMap()

        return {
            "message": f"Round {self.current_round_id} started for {asset_upper}",
            "round_id": int(self.current_round_id),
            "start_price": start_price,
        }

    @gl.public.write
    def submit_reaction(self, reaction_text: str):
        """Submit your natural language reaction for the active round."""
        if not self.round_active:
            raise Exception("No active round. Start one first.")
        if not reaction_text or not reaction_text.strip():
            raise Exception("Reaction text must not be empty.")

        player = str(gl.message.sender)
        self.round_submissions[player] = reaction_text.strip()

        return {
            "message": "Reaction submitted successfully!",
            "round_id": int(self.current_round_id),
            "player": player,
        }

    @gl.public.write
    def resolve_round(self):
        """
        Fetch the end price, judge all submissions with the LLM, save the
        result, and clear the active round.
        """
        if not self.round_active:
            raise Exception("No active round to resolve.")

        asset = self.round_asset
        start_price = self.round_start_price
        round_id = int(self.current_round_id)

        # Snapshot submissions (TreeMap can't be read inside nondet blocks)
        submissions: dict = {}
        for addr, text in self.round_submissions.items():
            submissions[addr] = text

        is_crypto = asset in ("BTC", "ETH", "SOL")

        # ── Fetch end price ───────────────────────────────────────────────────
        if is_crypto:
            asset_copy = asset

            def fetch_end_crypto():
                return self._do_fetch_crypto_price(asset_copy)

            current_price = gl.eq_principle.strict_eq(fetch_end_crypto)
        else:
            asset_copy = asset

            def fetch_end_local():
                return self._do_fetch_local_price(asset_copy)

            current_price = gl.eq_principle.prompt_non_comparative(
                fetch_end_local,
                "The returned price must be a non-negative number. "
                "Values within 10% are acceptable.",
            )

        # ── Fetch news context ────────────────────────────────────────────────
        asset_copy2 = asset

        def fetch_ctx():
            return self._do_fetch_context(asset_copy2)

        web_context = gl.eq_principle.strict_eq(fetch_ctx)

        # ── Compute price change ──────────────────────────────────────────────
        price_change_pct = 0.0
        if start_price > 0:
            price_change_pct = round(
                ((current_price - start_price) / start_price) * 100, 2
            )

        # ── Build evaluation prompt ───────────────────────────────────────────
        subs_json = json.dumps(submissions, indent=2)
        prompt = (
            "You are a fair Price Reaction Judge for the GenLayer Price Reaction Game.\n\n"
            f"Asset: {asset}\n"
            f"Start price: {start_price}\n"
            f"End price: {current_price}\n"
            f"Price change: {price_change_pct}%\n\n"
            f"Recent news context:\n{web_context[:800]}\n\n"
            f"Player submissions:\n{subs_json}\n\n"
            "Scoring criteria (100 pts total):\n"
            "  Accuracy & Relevance: 40 pts\n"
            "  Strategic Quality: 30 pts\n"
            "  Creativity & Clarity: 20 pts\n"
            "  Educational Value: 10 pts\n\n"
            "Return ONLY a valid JSON object with NO markdown fences:\n"
            "{\n"
            '  "round_summary": "Short exciting summary",\n'
            f'  "asset": "{asset}",\n'
            f'  "previous_price": {start_price},\n'
            f'  "current_price": {current_price},\n'
            f'  "price_change_pct": {price_change_pct},\n'
            '  "evaluations": [\n'
            "    {\n"
            '      "player_address": "0x...",\n'
            '      "submission": "player text",\n'
            '      "score": 85,\n'
            '      "breakdown": {"accuracy": 34, "strategy": 25, "creativity": 18, "education": 8},\n'
            '      "feedback": "Why this score...",\n'
            '      "rank": 1\n'
            "    }\n"
            "  ],\n"
            '  "winner": "0x... or null",\n'
            '  "top_insight": "One key lesson from this round"\n'
            "}"
        )

        # ── Run LLM evaluation with non-comparative equivalence ───────────────
        prompt_copy = prompt
        submissions_copy = dict(submissions)

        def run_eval():
            result = gl.nondet.exec_prompt(prompt_copy, response_format="json")
            if not isinstance(result, dict):
                raise Exception("LLM did not return a JSON object")
            evals = result.get("evaluations")
            if not isinstance(evals, list):
                raise Exception("Missing or invalid 'evaluations' list")
            for ev in evals:
                score = ev.get("score", -1)
                if not isinstance(score, (int, float)) or not (0 <= score <= 100):
                    raise Exception(f"Invalid score: {score}")
            return result

        result = gl.eq_principle.prompt_non_comparative(
            run_eval,
            "The result must be a JSON object with keys: round_summary, asset, "
            "previous_price, current_price, price_change_pct, evaluations, winner, "
            "top_insight. Each evaluation must have a score between 0 and 100. "
            "All submitted player addresses must appear in the evaluations list.",
        )

        # ── Persist and clear state ───────────────────────────────────────────
        self.rounds[str(round_id)] = json.dumps(result)
        self.round_active = False
        self.round_asset = ""
        self.round_start_price = 0.0
        self.round_submissions = TreeMap()

        return result

    # ── View methods ──────────────────────────────────────────────────────────

    @gl.public.view
    def get_current_round(self) -> dict:
        """Return active round info, or a status dict if none is active."""
        if not self.round_active:
            return {"status": "No active round"}
        subs = {}
        for addr, text in self.round_submissions.items():
            subs[addr] = text
        return {
            "round_id": int(self.current_round_id),
            "asset": self.round_asset,
            "start_price": self.round_start_price,
            "submission_count": len(subs),
            "submissions": subs,
        }

    @gl.public.view
    def get_round_result(self, round_id: u32) -> str:
        """Return the JSON result string for a completed round."""
        key = str(int(round_id))
        if key in self.rounds:
            return self.rounds[key]
        return json.dumps({"error": f"Round {round_id} not found"})

    @gl.public.view
    def get_latest_round_id(self) -> u32:
        """Return the ID of the most recently started round."""
        return self.current_round_id

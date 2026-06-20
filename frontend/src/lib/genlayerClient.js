import { createClient } from "genlayer-js";
import { studionet } from "genlayer-js/chains";

// Deployed contract address (GenLayer Testnet / Studio)
export const CONTRACT_ADDRESS = "0xA9Ab2D437F5ABD2C1C343F21712bdfA9f5841F00";

/**
 * Read-only client for view calls (get_current_round, get_round_result, etc).
 * No wallet connection required.
 */
export function getReadClient() {
  return createClient({
    chain: studionet,
  });
}

/**
 * Write client for transactions (start_new_round, submit_reaction, resolve_round).
 * Requires a connected wallet (e.g. MetaMask) — pass the account in at call time.
 */
export function getWriteClient(account) {
  return createClient({
    chain: studionet,
    account,
  });
}

// ── View helpers ─────────────────────────────────────────────────────────

export async function getCurrentRound() {
  const client = getReadClient();
  return client.readContract({
    address: CONTRACT_ADDRESS,
    functionName: "get_current_round",
    args: [],
  });
}

export async function getRoundResult(roundId) {
  const client = getReadClient();
  return client.readContract({
    address: CONTRACT_ADDRESS,
    functionName: "get_round_result",
    args: [roundId],
  });
}

export async function getLatestRoundId() {
  const client = getReadClient();
  return client.readContract({
    address: CONTRACT_ADDRESS,
    functionName: "get_latest_round_id",
    args: [],
  });
}

// ── Write helpers ────────────────────────────────────────────────────────

export async function startNewRound(client, asset) {
  return client.writeContract({
    address: CONTRACT_ADDRESS,
    functionName: "start_new_round",
    args: [asset],
  });
}

export async function submitReaction(client, reactionText) {
  return client.writeContract({
    address: CONTRACT_ADDRESS,
    functionName: "submit_reaction",
    args: [reactionText],
  });
}

export async function resolveRound(client) {
  return client.writeContract({
    address: CONTRACT_ADDRESS,
    functionName: "resolve_round",
    args: [],
  });
}

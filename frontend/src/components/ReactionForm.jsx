import { useState } from "react";
import { submitReaction } from "../lib/genlayerClient";

/**
 * Form for submitting a natural-language reaction to the active round.
 * Pass in a connected genlayer-js write client as a prop.
 */
export default function ReactionForm({ client, onSubmitted }) {
  const [text, setText] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);

  async function handleSubmit(e) {
    e.preventDefault();
    if (!text.trim() || !client) return;
    setSubmitting(true);
    setError(null);
    try {
      await submitReaction(client, text.trim());
      setText("");
      onSubmitted?.();
    } catch (err) {
      setError(err.message ?? "Failed to submit reaction.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="What's your prediction and why?"
        rows={4}
      />
      {error && <p style={{ color: "red" }}>{error}</p>}
      <button type="submit" disabled={submitting || !text.trim()}>
        {submitting ? "Submitting…" : "Submit Reaction"}
      </button>
    </form>
  );
}

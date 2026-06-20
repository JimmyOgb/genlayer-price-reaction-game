import { useEffect, useState } from "react";
import { getCurrentRound } from "../lib/genlayerClient";

/**
 * Displays the currently active round (asset, start price, submission count)
 * or a "no active round" state. Fill in styling/UX as needed.
 */
export default function RoundStatus() {
  const [round, setRound] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    getCurrentRound()
      .then((data) => {
        if (!cancelled) setRound(data);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  if (loading) return <div>Loading round status…</div>;
  if (!round || round.status === "No active round") {
    return <div>No active round right now.</div>;
  }

  return (
    <div>
      <h3>Round #{round.round_id}</h3>
      <p>Asset: {round.asset}</p>
      <p>Start price: {round.start_price}</p>
      <p>Submissions: {round.submission_count}</p>
    </div>
  );
}

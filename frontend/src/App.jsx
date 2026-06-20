import RoundStatus from "./components/RoundStatus.jsx";
import ReactionForm from "./components/ReactionForm.jsx";

export default function App() {
  // TODO: wire up wallet connection (e.g. MetaMask) and pass the
  // resulting write client into ReactionForm.
  const writeClient = null;

  return (
    <main style={{ maxWidth: 640, margin: "0 auto", padding: "2rem" }}>
      <h1>🎯 Price Reaction Game</h1>
      <p>
        Submit your prediction about where an asset's price is headed.
        An on-chain LLM judges every round once it resolves.
      </p>

      <section>
        <RoundStatus />
      </section>

      <section>
        <h2>Submit a Reaction</h2>
        <ReactionForm
          client={writeClient}
          onSubmitted={() => window.location.reload()}
        />
      </section>
    </main>
  );
}

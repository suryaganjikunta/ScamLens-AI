"use client";
import { useState } from "react";

type Finding = { id: string; title: string; evidence: string; why: string };
type Result = { score: number; level: "low" | "suspicious" | "high"; findings: Finding[] };

const VERDICT = {
  high: "High risk. Do not click, reply or pay.",
  suspicious: "Suspicious. Check with the sender through a channel you already trust.",
  low: "Few warning signs found. This does not prove the message is safe.",
};

export default function Home() {
  const [message, setMessage] = useState("");
  const [result, setResult] = useState<Result | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function check() {
    setBusy(true); setError(""); setResult(null);
    try {
      const res = await fetch("/api/scan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message }),
      });
      if (!res.ok) throw new Error();
      setResult(await res.json());
    } catch {
      setError("The message could not be checked. Make sure the backend is running, then try again.");
    } finally { setBusy(false); }
  }

  return (
    <main>
      <h1>ScamLens AI</h1>
      <label htmlFor="msg">Paste the message you received</label>
      <textarea id="msg" rows={7} maxLength={5000} value={message}
        onChange={(e) => { setMessage(e.target.value); setResult(null); }} />
      <button onClick={check} disabled={busy || !message.trim()}>
        {busy ? "Checking" : "Check message"}
      </button>
      <div aria-live="polite">
        {error && <p role="alert">{error}</p>}
        {result && (
          <section className={result.level}>
            <h2>{VERDICT[result.level]}</h2>
            <p>Risk score {result.score} of 100</p>
            <ul>{result.findings.map((f) => (
              <li key={f.id}><strong>{f.title}</strong>: <mark>{f.evidence}</mark><br />{f.why}</li>
            ))}</ul>
          </section>
        )}
      </div>
    </main>
  );
}

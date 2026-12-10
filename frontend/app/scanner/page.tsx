"use client";
import { useEffect, useState } from "react";

type Finding = { id: string; title: string; evidence: string; why: string; weight: number };
type Level = "low" | "caution" | "high" | "critical" | "uncertain";
type Result = { score: number; level: Level; context: string; findings: Finding[]; advice: string[]; reassuring: string[] };
type Case = { title: string; message: string };

const VERDICT: Record<Level, string> = {
  critical: "Critical risk. Do not click, reply or pay.",
  high: "High risk. Do not act on this without independent proof.",
  caution: "Caution. Check with the sender through a channel you trust.",
  low: "Few warning signs found. This does not prove the message is safe.",
  uncertain: "Not enough text to judge. Paste the whole message.",
};

export default function Home() {
  const [message, setMessage] = useState("");
  const [result, setResult] = useState<Result | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const [cases, setCases] = useState<Case[]>([]);
  useEffect(() => {
    fetch("/api/v1/demo/cases").then((r) => (r.ok ? r.json() : [])).then(setCases).catch(() => {});
  }, []);

  async function check() {
    setBusy(true); setError(""); setResult(null);
    try {
      const res = await fetch("/api/v1/analyze/message", {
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
    <div className="space-y-4">
      <h1 className="text-3xl font-bold">Check a message</h1>
      <select aria-label="Load a sample message" className="w-full rounded bg-slate-800 p-2" defaultValue=""
        onChange={(e) => { setMessage(cases[Number(e.target.value)].message); setResult(null); }}>
        <option value="" disabled>Load a sample message</option>
        {cases.map((c, i) => <option key={c.title} value={i}>{c.title}</option>)}
      </select>
      <textarea aria-label="Message" placeholder="Paste the message you received" rows={6} maxLength={5000}
        className="w-full rounded-lg border border-slate-600 bg-slate-900 p-3" value={message}
        onChange={(e) => { setMessage(e.target.value); setResult(null); }} />
      <button onClick={check} disabled={busy || !message.trim()}
        className="rounded-lg bg-cyan-300 px-5 py-2 font-semibold text-slate-950 disabled:opacity-40">
        {busy ? "Checking" : "Check message"}
      </button>
      <div aria-live="polite" className="space-y-3">
        {error && <p role="alert" className="text-red-300">{error}</p>}
        {result && (<>
          <h2 className="text-xl font-semibold">{VERDICT[result.level]}</h2>
          <p>Heuristic risk score {result.score} of 100. Topic: {result.context}.</p>
          <meter className="w-full" min={0} max={100} low={25} high={50} optimum={0} value={result.score} />
          {result.findings.map((f) => (
            <details key={f.id} open className="rounded-lg bg-slate-800 p-3">
              <summary>{f.title} (+{f.weight})</summary>
              <mark className="break-all">{f.evidence}</mark><p>{f.why}</p>
            </details>
          ))}
          {result.reassuring.map((r) => <p key={r}>{r}</p>)}
          <h3 className="font-semibold">What to do</h3>
          <ul className="list-disc pl-5">{result.advice.map((a) => <li key={a}>{a}</li>)}</ul>
        </>)}
      </div>
    </div>
  );
}

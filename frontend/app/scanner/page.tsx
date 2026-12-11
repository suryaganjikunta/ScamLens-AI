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
  uncertain: "Cannot judge this. Paste the whole message; only English is supported.",
};

const COLOR: Record<Level, string> = { critical: "#fb7185", high: "#fb923c", caution: "#fbbf24", low: "#67e8f9", uncertain: "#94a3b8" };

function Highlighted({ text, parts }: { text: string; parts: string[] }) {
  if (!parts.length) return <>{text}</>;
  const re = new RegExp(`(${parts.map((p) => p.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})`, "g");
  return <>{text.split(re).map((t, i) => i % 2 ? <mark key={i} className="rounded bg-amber-300 px-1">{t}</mark> : t)}</>;
}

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
      if (res.status === 429 || res.status === 413) {
        setError((await res.json()).detail);
        return;
      }
      if (!res.ok) throw new Error();
      setResult(await res.json());
    } catch {
      setError("The message could not be checked. Make sure the backend is running, then try again.");
    } finally { setBusy(false); }
  }

  return (
    <div className="space-y-4">
      <h1 className="text-3xl font-extrabold">Check a message</h1>
      <div className="grid items-start gap-4 lg:grid-cols-2">
        <div className="card space-y-3">
          <select aria-label="Load a sample message" className="w-full rounded-lg bg-slate-800 p-2" value="" disabled={busy}
            onChange={(e) => { setMessage(cases[Number(e.target.value)].message); setResult(null); setError(""); }}>
            <option value="" disabled>Load a sample message</option>
            {cases.map((c, i) => <option key={c.title} value={i}>{c.title}: {c.message.slice(0, 40)}</option>)}
          </select>
          <textarea aria-label="Message" placeholder="Paste the message you received" rows={8} maxLength={5000} disabled={busy}
            className="w-full rounded-lg border border-white/20 bg-slate-950/60 p-3" value={message}
            onChange={(e) => { setMessage(e.target.value); setResult(null); setError(""); }} />
          <p className="text-sm text-slate-400">{message.length} of 5000. Remove real OTPs, PINs and passwords first.</p>
          <button onClick={check} disabled={busy || !message.trim()} className="btn w-full">{busy ? "Checking" : "Check message"}</button>
        </div>
        <div aria-live="polite" className="space-y-3">
          {error && <p role="alert" className="card text-rose-300">{error}</p>}
          {!result && !error && <p className="card text-slate-400">Your results will appear here.</p>}
          {result && (<div className="rise space-y-3">
            <div className="card flex items-center gap-4">
              <div className="grid size-24 shrink-0 place-items-center rounded-full" style={{ background: `conic-gradient(${COLOR[result.level]} ${result.score}%, #ffffff1a 0)` }}>
                <div className="grid size-20 place-items-center rounded-full bg-slate-950 text-2xl font-extrabold">{result.score}</div>
              </div>
              <div><h2 className="font-bold">{VERDICT[result.level]}</h2><p className="text-sm text-slate-400">Heuristic score out of 100. Topic: {result.context}.</p></div>
            </div>
            <p className="card whitespace-pre-wrap break-words"><Highlighted text={message} parts={result.findings.map((f) => f.evidence)} /></p>
            {result.findings.map((f) => (
              <details key={f.id} open className="card">
                <summary className="cursor-pointer font-bold">{f.title} (+{f.weight})</summary>
                <p className="mt-2 text-slate-300">{f.why}</p>
              </details>
            ))}
            {result.reassuring.map((r) => <p key={r}>{r}</p>)}
            <div className="card"><h3 className="font-bold text-cyan-300">What to do</h3>
              <ul className="list-disc pl-5">{result.advice.map((x) => <li key={x}>{x}</li>)}</ul></div>
          </div>)}
        </div>
      </div>
    </div>
  );
}

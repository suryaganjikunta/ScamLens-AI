import Link from "next/link";
const SECTIONS = [
  ["How it works", "Paste a message. Rules check its wording and links. You see each warning sign and what to do."],
  ["What it checks", "Requests for OTPs, PINs or fees, threats, urgency, prize and job bait, remote-access apps and risky links."],
  ["Privacy", "Your message is sent to the ScamLens server for analysis. The app does not save it or open its links."],
  ["Limits", "English only for now. A low score does not prove a message is safe."],
];
export default function Home() {
  return (<>
    <h1 className="py-8 text-4xl font-bold sm:text-6xl">Don’t Just Detect Scams. Understand Them.</h1>
    <p className="max-w-xl text-slate-300">Your digital safety assistant for checking suspicious messages and making safer decisions.</p>
    <Link href="/scanner" className="my-8 inline-block rounded-lg bg-cyan-300 px-5 py-3 font-semibold text-slate-950">Scan a Message</Link>
    <div className="grid gap-8 sm:grid-cols-2">{SECTIONS.map(([t, d]) => (
      <section key={t}><h2 className="text-xl font-semibold text-violet-300">{t}</h2><p>{d}</p></section>
    ))}</div>
  </>);
}

import Link from "next/link";
const STEPS = [["Paste", "Add an SMS, chat or email you are unsure about."], ["Understand", "See which words and links raised a warning, and why."], ["Verify", "Follow steps to check the claim without using the sender’s links."]];
const MORE = [["Indian scam patterns", "UPI PIN tricks, KYC threats, scholarship and job fees, parcel charges."], ["Privacy", "The app sends your message to its server, does not save it, and never opens its links."], ["Limits", "Keyword rules, English only. A low score does not prove a message is safe."]];
const grid = (items: string[][]) => <div className="grid gap-4 py-6 md:grid-cols-3">{items.map(([t, d]) => <section key={t} className="card"><h2 className="font-bold text-violet-300">{t}</h2><p className="mt-2 text-slate-300">{d}</p></section>)}</div>;
export default function Home() {
  return (<>
    <div className="rise grid items-center gap-8 py-10 md:grid-cols-2">
      <div>
        <h1 className="text-4xl font-extrabold leading-tight sm:text-5xl">Don’t Just Detect Scams. Understand Them.</h1>
        <p className="my-6 text-lg text-slate-300">Check a suspicious message, see the evidence and decide safely.</p>
        <Link href="/scanner" className="btn">Scan a Message</Link>
      </div>
      <figure className="card">
        <blockquote className="text-lg">Your account <mark className="rounded bg-amber-300 px-1">will be blocked today</mark>. Share your <mark className="rounded bg-rose-300 px-1">OTP</mark>.</blockquote>
        <figcaption className="mt-4 text-sm text-slate-400">Illustration: a pressure tactic followed by a request for a secret code.</figcaption>
      </figure>
    </div>
    {grid(STEPS)}{grid(MORE)}
  </>);
}

import "./globals.css";
import Link from "next/link";
export const metadata = { title: "ScamLens AI", description: "Detect. Understand. Verify. Stay Safe." };
export default function Layout({ children }: { children: React.ReactNode }) {
  return (<html lang="en"><body>
    <nav className="mx-auto flex max-w-4xl justify-between p-4">
      <Link href="/" className="font-bold">ScamLens AI</Link>
      <Link href="/scanner" className="text-cyan-300">Scan a message</Link>
    </nav>
    <main className="mx-auto max-w-4xl p-4">{children}</main>
    <footer className="mx-auto max-w-4xl p-4 text-sm text-slate-400">Detect. Understand. Verify. Stay Safe.</footer>
  </body></html>);
}

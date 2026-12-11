import "./globals.css";
import Link from "next/link";
export const metadata = { title: "ScamLens AI", description: "Detect. Understand. Verify. Stay Safe." };
const LINKS = [["/", "Home"], ["/scanner", "Scanner"]];
const links = LINKS.map(([href, name]) => <Link key={href} href={href} className="px-4 py-2 hover:text-cyan-300">{name}</Link>);
export default function Layout({ children }: { children: React.ReactNode }) {
  return (<html lang="en"><body>
    <header className="mx-auto flex max-w-5xl items-center justify-between p-4">
      <Link href="/" className="text-lg font-extrabold">ScamLens <span className="text-cyan-300">AI</span></Link>
      <nav aria-label="Main" className="hidden sm:flex">{links}</nav>
    </header>
    <main className="mx-auto max-w-5xl p-4">{children}</main>
    <footer className="mx-auto max-w-5xl p-4 pb-24 text-sm text-slate-400">Detect. Understand. Verify. Stay Safe.</footer>
    <nav aria-label="Mobile" className="fixed inset-x-0 bottom-0 flex justify-around border-t border-white/10 bg-slate-950 p-2 sm:hidden">{links}</nav>
  </body></html>);
}

import "./globals.css";
export const metadata = { title: "ScamLens AI", description: "Check a suspicious message" };
export default function Layout({ children }: { children: React.ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}

import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "GametimeVault",
  description:
    "Scan a sports card, see every comp on the internet, and manage a serious collection.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <nav className="nav">
          <Link href="/" className="brand">GametimeVault</Link>
          <div className="nav-links">
            <Link href="/scan">Scan</Link>
            <Link href="/cards">Catalog</Link>
            <Link href="/inventory">Inventory</Link>
            <Link href="/calendar">Release Calendar</Link>
          </div>
        </nav>
        <main className="main">{children}</main>
      </body>
    </html>
  );
}

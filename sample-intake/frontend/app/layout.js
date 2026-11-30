import Link from "next/link";
import "./globals.css";

export const metadata = { title: "Sample Intake" };

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        <nav className="nav">
          <strong>Pangea</strong>
          <Link href="/">Submit a sample</Link>
          <Link href="/samples">Browse samples</Link>
        </nav>
        <main className="container">{children}</main>
      </body>
    </html>
  );
}
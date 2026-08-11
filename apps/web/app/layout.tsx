import type { Metadata } from "next";
import { Spectral, IBM_Plex_Sans, IBM_Plex_Mono } from "next/font/google";
import { AuthProvider } from "@/lib/auth-context";
import "./globals.css";

// Type system: Spectral carries the "textbook" personality (headings only,
// used with restraint) — IBM Plex Sans/Mono are a real designed pair
// (IBM's own engineering-lineage typeface family), used for body UI and
// all data/trace/complexity notation respectively. See docs/Design.md.
const spectral = Spectral({
  subsets: ["latin"],
  weight: ["500", "600", "700"],
  style: ["normal", "italic"],
  variable: "--font-spectral",
});

const plexSans = IBM_Plex_Sans({
  subsets: ["latin"],
  weight: ["400", "500", "600"],
  variable: "--font-plex-sans",
});

const plexMono = IBM_Plex_Mono({
  subsets: ["latin"],
  weight: ["400", "500", "600"],
  variable: "--font-plex-mono",
});

export const metadata: Metadata = {
  title: "AlgoMind X — Algorithm Intelligence Platform",
  description:
    "Visualize, benchmark, compare, and get AI-powered recommendations for algorithms.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body
        className={`${spectral.variable} ${plexSans.variable} ${plexMono.variable} bg-ink text-chalk font-body antialiased`}
      >
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}

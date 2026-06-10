import React from "react";
import "./globals.css";

export const metadata = {
  title: "AetherGuard Command Interface",
  description: "Autonomous Zero-Trust Platform Portal Layer Control Center",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-slate-950 text-slate-50 min-h-screen font-sans antialiased selection:bg-emerald-500/30 selection:text-emerald-400">
        <header className="border-b border-slate-800 bg-slate-900/40 backdrop-blur px-8 py-4 flex justify-between items-center sticky top-0 z-50">
          <div className="flex items-center gap-3">
            <div className="h-3 w-3 rounded-full bg-emerald-500 animate-pulse shadow-[0_0_8px_#10b981]" />
            <span className="font-bold tracking-wider text-slate-100 text-lg">AETHERGUARD ENGINE CAMPUS</span>
          </div>
          <div className="text-xs font-mono px-3 py-1 bg-slate-950 border border-slate-800 rounded-full text-slate-400">
            SYSTEM STATUS: <span className="text-emerald-400 font-bold">ACTIVE COMPLIANCE GUARD</span>
          </div>
        </header>
        <main className="p-8 max-w-7xl mx-auto">{children}</main>
      </body>
    </html>
  );
}
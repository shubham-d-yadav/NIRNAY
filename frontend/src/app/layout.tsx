import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "NIRNAY Labs | Autonomous Voice Decision & Transaction OS",
  description: "Enterprise voice-first decision intelligence and transaction platform for Indic speech and Bharat commerce.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-[#090D16] text-slate-100 antialiased selection:bg-emerald-500 selection:text-black">
        {children}
      </body>
    </html>
  );
}

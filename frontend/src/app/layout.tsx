import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "NIRNAY | From Confusion to Clarity",
  description: "Voice-first incident guidance and response assistant for India.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-[#F0EFEB] text-neutral-900 antialiased selection:bg-blue-100">
        {children}
      </body>
    </html>
  );
}

import type { Metadata } from "next";
import { Google_Sans } from "next/font/google";
import "./globals.css";



const googleSans = Google_Sans({
  variable: "--font-google-sans",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Sentinel — Incident Dashboard",
  description: "Smart Incident Triage & Auto-Remediation System",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body
        className={`${googleSans.className} antialiased`}
      >
        {children}
      </body>
    </html>
  );
}

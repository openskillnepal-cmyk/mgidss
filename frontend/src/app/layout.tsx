import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "MGIDSS — Municipal Governance Intelligence & Decision Support System",
  description: "AI-assisted governance research, analysis, and publication platform",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased">{children}</body>
    </html>
  );
}

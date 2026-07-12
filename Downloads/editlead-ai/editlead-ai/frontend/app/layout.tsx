import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "EditLead AI — Find your next video editing client",
  description: "Automated lead generation for freelance video editors and agencies.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="bg-background text-primaryText min-h-screen antialiased">
        {children}
      </body>
    </html>
  );
}

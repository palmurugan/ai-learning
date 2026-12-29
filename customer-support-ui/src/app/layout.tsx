import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import Link from "next/link";

import { Providers } from "@/components/providers";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Customer Support",
  description: "Create support tickets and record their resolutions",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      suppressHydrationWarning
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col">
        <Providers>
          <header className="border-b">
            <div className="mx-auto flex h-14 w-full max-w-4xl items-center px-4">
              <Link href="/tickets" className="font-semibold">
                Customer Support
              </Link>
              <nav className="ml-6 flex gap-4 text-sm text-muted-foreground">
                <Link href="/tickets" className="hover:text-foreground">
                  Tickets
                </Link>
                <Link href="/search" className="hover:text-foreground">
                  Search lab
                </Link>
              </nav>
            </div>
          </header>
          <main className="mx-auto w-full max-w-4xl flex-1 px-4 py-8">{children}</main>
        </Providers>
      </body>
    </html>
  );
}

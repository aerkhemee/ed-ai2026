import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  title: "ED AI Organization | Нэгдсэн удирдлага",
  description: "Эрхэм Дизайны AI байгууллага болон хувийн хөгжил, эрүүл мэнд, ажлын төлөвлөлтийн нэгдсэн систем.",
};

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="mn">
      <body>{children}</body>
    </html>
  );
}

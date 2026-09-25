import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "LocalLift — Local business, lifted",
  description: "Run your local business, reach your customers, and respond when the weather changes.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}

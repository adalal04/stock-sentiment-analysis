import React from "react";

export const metadata = {
  title: "Market Attention Tracker",
  description: "Daily stock price + news + wiki + SEC attention",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body style={{ margin: 0, fontFamily: "Georgia, serif", background: "linear-gradient(180deg, #ecfdf5, #ffffff)" }}>
        {children}
      </body>
    </html>
  );
}

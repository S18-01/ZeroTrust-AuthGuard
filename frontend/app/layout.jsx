import "./globals.css";

export const metadata = {
  title: "ZeroTrust AuthGuard",
  description: "Enterprise Identity Intelligence Platform"
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

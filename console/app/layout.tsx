import './globals.css';

export const metadata = {
  title: 'SEB-CHENEB — Onchain Intent Firewall',
  description: 'The intent firewall and policy governor layer for onchain AI agents.',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-[#0b0f17] text-gray-100 antialiased selection:bg-blue-500 selection:text-white">
        {children}
      </body>
    </html>
  );
}

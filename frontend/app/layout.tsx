import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'URL Analyzer - SaaS Platform',
  description: 'Advanced URL redirection and analysis platform',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-gray-50 dark:bg-slate-900">
        <div className="min-h-screen">
          {children}
        </div>
      </body>
    </html>
  );
}

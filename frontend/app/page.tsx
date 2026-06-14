'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';
import { useAuth } from '@/lib/auth';
import { useUrlAnalysis } from '@/lib/hooks';
import URLAnalyzer from '@/components/URLAnalyzer';
import HistoryList from '@/components/HistoryList';
import toast, { Toaster } from 'react-hot-toast';

export default function Home() {
  const { isAuthenticated, checkAuth, logout } = useAuth();
  const [isLoading, setIsLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'analyze' | 'history'>('analyze');

  useEffect(() => {
    checkAuth();
    setIsLoading(false);
  }, []);

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-primary">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-white"></div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-gradient-primary flex items-center justify-center p-4">
        <Toaster position="top-right" />
        <div className="max-w-md w-full">
          <div className="card p-8">
            <h1 className="text-3xl font-bold mb-2 text-center">URL Analyzer</h1>
            <p className="text-gray-600 dark:text-gray-400 text-center mb-6">
              Advanced URL redirection and analysis
            </p>

            <div className="space-y-4">
              <Link
                href="/auth/login"
                className="block btn-primary text-center"
              >
                Sign In
              </Link>
              <Link
                href="/auth/register"
                className="block btn-secondary text-center"
              >
                Create Account
              </Link>
            </div>

            <div className="mt-8 pt-6 border-t border-gray-200 dark:border-slate-700">
              <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
                Features:
              </p>
              <ul className="space-y-2 text-sm text-gray-600 dark:text-gray-400">
                <li>✓ Detect URL redirections</li>
                <li>✓ Track redirect chains</li>
                <li>✓ Analyze response times</li>
                <li>✓ SSRF protection</li>
                <li>✓ Detailed history</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-slate-900 dark:to-slate-800">
      <Toaster position="top-right" />

      {/* Header */}
      <header className="bg-white dark:bg-slate-800 shadow-sm border-b border-gray-200 dark:border-slate-700">
        <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">URL Analyzer</h1>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Analyze and track URL redirections
            </p>
          </div>

          <div className="flex items-center gap-4">
            <Link
              href="/dashboard"
              className="text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white"
            >
              Dashboard
            </Link>
            <button
              onClick={logout}
              className="btn-secondary"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Tabs */}
        <div className="flex gap-4 mb-8 border-b border-gray-200 dark:border-slate-700">
          <button
            onClick={() => setActiveTab('analyze')}
            className={`pb-4 px-2 font-medium transition-colors ${
              activeTab === 'analyze'
                ? 'text-blue-600 border-b-2 border-blue-600'
                : 'text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white'
            }`}
          >
            Analyze URL
          </button>
          <button
            onClick={() => setActiveTab('history')}
            className={`pb-4 px-2 font-medium transition-colors ${
              activeTab === 'history'
                ? 'text-blue-600 border-b-2 border-blue-600'
                : 'text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white'
            }`}
          >
            History
          </button>
        </div>

        {/* Content */}
        {activeTab === 'analyze' && (
          <div className="space-y-8">
            <URLAnalyzer />
          </div>
        )}

        {activeTab === 'history' && (
          <div>
            <HistoryList />
          </div>
        )}
      </main>
    </div>
  );
}

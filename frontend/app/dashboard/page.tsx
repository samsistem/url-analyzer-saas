'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { useAuth } from '@/lib/auth';
import { useStats } from '@/lib/hooks';
import { api } from '@/lib/api';
import { Toaster } from 'react-hot-toast';

export default function DashboardPage() {
  const { isAuthenticated, user, logout } = useAuth();
  const { stats, isLoading: statsLoading } = useStats();
  const [topDomains, setTopDomains] = useState<any[]>([]);

  useEffect(() => {
    if (user?.is_admin) {
      fetchAdminData();
    }
  }, [user]);

  const fetchAdminData = async () => {
    try {
      const domains = await api.getTopDomains(10);
      setTopDomains(domains);
    } catch (error) {
      console.error('Failed to fetch admin data');
    }
  };

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-primary">
        <div className="text-white text-center">
          <p className="mb-4">Please sign in first</p>
          <Link href="/auth/login" className="btn-primary">
            Go to Login
          </Link>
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
            <h1 className="text-2xl font-bold">Dashboard</h1>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Welcome, {user?.username}
            </p>
          </div>

          <div className="flex items-center gap-4">
            <Link href="/" className="text-gray-600 dark:text-gray-400 hover:text-gray-900">
              Home
            </Link>
            {user?.is_admin && (
              <Link
                href="/admin"
                className="text-gray-600 dark:text-gray-400 hover:text-gray-900"
              >
                Admin
              </Link>
            )}
            <button onClick={logout} className="btn-secondary">
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Stats Grid */}
        {statsLoading ? (
          <div className="flex justify-center py-8">
            <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-blue-600"></div>
          </div>
        ) : stats ? (
          <div className="grid md:grid-cols-4 gap-4 mb-8">
            <div className="card p-6">
              <p className="text-sm text-gray-600 dark:text-gray-400 mb-1">
                Total Analyses
              </p>
              <p className="text-3xl font-bold">{stats.total_analyses}</p>
            </div>

            <div className="card p-6">
              <p className="text-sm text-gray-600 dark:text-gray-400 mb-1">
                Unique Domains
              </p>
              <p className="text-3xl font-bold">{stats.total_domains}</p>
            </div>

            <div className="card p-6">
              <p className="text-sm text-gray-600 dark:text-gray-400 mb-1">
                Avg Redirects
              </p>
              <p className="text-3xl font-bold">{stats.avg_redirect_count.toFixed(1)}</p>
            </div>

            <div className="card p-6">
              <p className="text-sm text-gray-600 dark:text-gray-400 mb-1">
                Avg Response Time
              </p>
              <p className="text-3xl font-bold">
                {stats.avg_response_time_ms.toFixed(0)}ms
              </p>
            </div>
          </div>
        ) : null}

        {/* Top Domains */}
        {stats && (
          <div className="card p-6">
            <h2 className="text-lg font-semibold mb-4">Most Analyzed Domains</h2>
            {stats.most_analyzed_domains.length > 0 ? (
              <div className="space-y-2">
                {stats.most_analyzed_domains.map((domain, index) => (
                  <div
                    key={index}
                    className="flex items-center justify-between py-2 border-b border-gray-100 dark:border-slate-700 last:border-0"
                  >
                    <span className="font-medium">{index + 1}. {domain.domain}</span>
                    <span className="text-sm bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300 px-2 py-1 rounded">
                      {domain.count} analyses
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-600 dark:text-gray-400">No data yet</p>
            )}
          </div>
        )}
      </main>
    </div>
  );
}

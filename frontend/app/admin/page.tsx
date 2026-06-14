'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { useAuth } from '@/lib/auth';
import { api } from '@/lib/api';
import toast, { Toaster } from 'react-hot-toast';
import { formatDistanceToNow } from 'date-fns';

export default function AdminPage() {
  const { isAuthenticated, user, logout } = useAuth();
  const [adminStats, setAdminStats] = useState<any>(null);
  const [users, setUsers] = useState<any[]>([]);
  const [logs, setLogs] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'stats' | 'users' | 'logs'>('stats');

  useEffect(() => {
    if (isAuthenticated && user?.is_admin) {
      loadAdminData();
    }
  }, [isAuthenticated, user]);

  const loadAdminData = async () => {
    setIsLoading(true);
    try {
      const [stats, usersList, logsList] = await Promise.all([
        api.getAdminStats(),
        api.getUsers(),
        api.getAuditLogs(),
      ]);
      setAdminStats(stats);
      setUsers(usersList);
      setLogs(logsList);
    } catch (error: any) {
      toast.error('Failed to load admin data');
      console.error(error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleDeleteUser = async (userId: string) => {
    if (!confirm('Are you sure? This action cannot be undone.')) return;

    try {
      await api.deleteUser(userId);
      setUsers(users.filter((u) => u.id !== userId));
      toast.success('User deleted');
    } catch (error) {
      toast.error('Failed to delete user');
    }
  };

  if (!isAuthenticated || !user?.is_admin) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-primary">
        <div className="text-white text-center">
          <p className="mb-4">Admin access required</p>
          <Link href="/" className="btn-primary">
            Go Home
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
            <h1 className="text-2xl font-bold">Admin Panel</h1>
          </div>

          <div className="flex items-center gap-4">
            <Link href="/" className="text-gray-600 dark:text-gray-400 hover:text-gray-900">
              Home
            </Link>
            <button onClick={logout} className="btn-secondary">
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Tabs */}
        <div className="flex gap-4 mb-8 border-b border-gray-200 dark:border-slate-700">
          {(['stats', 'users', 'logs'] as const).map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`pb-4 px-2 font-medium transition-colors capitalize ${
                activeTab === tab
                  ? 'text-blue-600 border-b-2 border-blue-600'
                  : 'text-gray-600 dark:text-gray-400 hover:text-gray-900'
              }`}
            >
              {tab}
            </button>
          ))}
        </div>

        {isLoading ? (
          <div className="flex justify-center py-8">
            <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-blue-600"></div>
          </div>
        ) : (
          <>
            {/* Stats Tab */}
            {activeTab === 'stats' && adminStats && (
              <div className="space-y-4">
                <div className="grid md:grid-cols-4 gap-4">
                  <div className="card p-6">
                    <p className="text-sm text-gray-600 dark:text-gray-400 mb-1">
                      Total Users
                    </p>
                    <p className="text-3xl font-bold">{adminStats.total_users}</p>
                  </div>

                  <div className="card p-6">
                    <p className="text-sm text-gray-600 dark:text-gray-400 mb-1">
                      Total Analyses
                    </p>
                    <p className="text-3xl font-bold">{adminStats.total_analyses}</p>
                  </div>

                  <div className="card p-6">
                    <p className="text-sm text-gray-600 dark:text-gray-400 mb-1">
                      Last 24h
                    </p>
                    <p className="text-3xl font-bold">{adminStats.analyses_last_24h}</p>
                  </div>

                  <div className="card p-6">
                    <p className="text-sm text-gray-600 dark:text-gray-400 mb-1">
                      Active Users (24h)
                    </p>
                    <p className="text-3xl font-bold">{adminStats.active_users}</p>
                  </div>
                </div>

                {/* Top Domains */}
                <div className="card p-6">
                  <h2 className="text-lg font-semibold mb-4">Top Domains</h2>
                  <div className="space-y-2">
                    {adminStats.top_domains.map((domain: any, index: number) => (
                      <div
                        key={index}
                        className="flex items-center justify-between py-2 border-b border-gray-100 dark:border-slate-700 last:border-0"
                      >
                        <span className="font-medium">{domain.domain}</span>
                        <span className="text-sm bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300 px-2 py-1 rounded">
                          {domain.count}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* Users Tab */}
            {activeTab === 'users' && (
              <div className="card overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-gray-200 dark:border-slate-700">
                      <th className="text-left py-3 px-4 font-semibold text-sm">Email</th>
                      <th className="text-left py-3 px-4 font-semibold text-sm">
                        Username
                      </th>
                      <th className="text-center py-3 px-4 font-semibold text-sm">Admin</th>
                      <th className="text-center py-3 px-4 font-semibold text-sm">Active</th>
                      <th className="text-left py-3 px-4 font-semibold text-sm">Created</th>
                      <th className="text-center py-3 px-4 font-semibold text-sm">Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {users.map((user) => (
                      <tr
                        key={user.id}
                        className="border-b border-gray-100 dark:border-slate-700 hover:bg-gray-50 dark:hover:bg-slate-800"
                      >
                        <td className="py-3 px-4 font-mono text-sm">{user.email}</td>
                        <td className="py-3 px-4">{user.username}</td>
                        <td className="py-3 px-4 text-center">
                          {user.is_admin ? '✓' : ''}
                        </td>
                        <td className="py-3 px-4 text-center">
                          {user.is_active ? (
                            <span className="text-green-600 dark:text-green-400">✓</span>
                          ) : (
                            <span className="text-red-600 dark:text-red-400">✗</span>
                          )}
                        </td>
                        <td className="py-3 px-4 text-sm text-gray-600 dark:text-gray-400">
                          {formatDistanceToNow(new Date(user.created_at), {
                            addSuffix: true,
                          })}
                        </td>
                        <td className="py-3 px-4 text-center">
                          <button
                            onClick={() => handleDeleteUser(user.id)}
                            disabled={user.id === user.id}
                            className="text-red-600 dark:text-red-400 hover:text-red-700 text-sm font-medium disabled:opacity-50"
                          >
                            Delete
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {/* Logs Tab */}
            {activeTab === 'logs' && (
              <div className="card overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b border-gray-200 dark:border-slate-700">
                      <th className="text-left py-3 px-4 font-semibold text-sm">Action</th>
                      <th className="text-left py-3 px-4 font-semibold text-sm">Resource</th>
                      <th className="text-left py-3 px-4 font-semibold text-sm">User</th>
                      <th className="text-left py-3 px-4 font-semibold text-sm">IP</th>
                      <th className="text-left py-3 px-4 font-semibold text-sm">Date</th>
                    </tr>
                  </thead>
                  <tbody>
                    {logs.map((log) => (
                      <tr
                        key={log.id}
                        className="border-b border-gray-100 dark:border-slate-700 hover:bg-gray-50 dark:hover:bg-slate-800"
                      >
                        <td className="py-3 px-4 font-mono text-sm">{log.action}</td>
                        <td className="py-3 px-4 text-sm">{log.resource}</td>
                        <td className="py-3 px-4 text-sm">{log.user_id || 'N/A'}</td>
                        <td className="py-3 px-4 font-mono text-sm">
                          {log.ip_address || 'N/A'}
                        </td>
                        <td className="py-3 px-4 text-sm text-gray-600 dark:text-gray-400">
                          {formatDistanceToNow(new Date(log.created_at), {
                            addSuffix: true,
                          })}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </>
        )}
      </main>
    </div>
  );
}

'use client';

import { useEffect, useState } from 'react';
import { useHistory } from '@/lib/hooks';
import toast from 'react-hot-toast';
import { formatDistanceToNow } from 'date-fns';

export default function HistoryList() {
  const { history, isLoading, fetchHistory, deleteAnalysis } = useHistory();
  const [page, setPage] = useState(0);

  useEffect(() => {
    fetchHistory(page * 50, 50);
  }, [page]);

  const handleDelete = async (id: string) => {
    if (!confirm('Are you sure you want to delete this analysis?')) return;

    try {
      await deleteAnalysis(id);
      toast.success('Analysis deleted');
    } catch (error) {
      toast.error('Failed to delete');
    }
  };

  if (isLoading && history.length === 0) {
    return (
      <div className="flex justify-center py-8">
        <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (history.length === 0) {
    return (
      <div className="card p-8 text-center">
        <p className="text-gray-600 dark:text-gray-400 mb-2">
          No analysis history yet
        </p>
        <p className="text-sm text-gray-500 dark:text-gray-500">
          Start by analyzing your first URL
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b border-gray-200 dark:border-slate-700">
              <th className="text-left py-3 px-4 font-semibold text-sm">URL</th>
              <th className="text-left py-3 px-4 font-semibold text-sm">Domain</th>
              <th className="text-center py-3 px-4 font-semibold text-sm">Redirects</th>
              <th className="text-center py-3 px-4 font-semibold text-sm">Response Time</th>
              <th className="text-left py-3 px-4 font-semibold text-sm">Date</th>
              <th className="text-center py-3 px-4 font-semibold text-sm">Action</th>
            </tr>
          </thead>
          <tbody>
            {history.map((item: any) => (
              <tr
                key={item.id}
                className="border-b border-gray-100 dark:border-slate-700 hover:bg-gray-50 dark:hover:bg-slate-800 transition"
              >
                <td className="py-3 px-4">
                  <p className="font-mono text-sm max-w-xs truncate">
                    {item.original_url}
                  </p>
                </td>
                <td className="py-3 px-4">
                  <p className="text-sm">{item.domain}</p>
                </td>
                <td className="py-3 px-4 text-center">
                  <span className="inline-block bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300 px-2 py-1 rounded text-sm">
                    {item.redirect_count}
                  </span>
                </td>
                <td className="py-3 px-4 text-center">
                  <p className="text-sm">{item.response_time_ms.toFixed(0)}ms</p>
                </td>
                <td className="py-3 px-4 text-sm text-gray-600 dark:text-gray-400">
                  {formatDistanceToNow(new Date(item.created_at), {
                    addSuffix: true,
                  })}
                </td>
                <td className="py-3 px-4 text-center">
                  <button
                    onClick={() => handleDelete(item.id)}
                    className="text-red-600 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300 text-sm font-medium"
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {history.length > 0 && (
        <div className="flex justify-between items-center pt-4">
          <button
            onClick={() => setPage(Math.max(0, page - 1))}
            disabled={page === 0}
            className="btn-secondary disabled:opacity-50"
          >
            Previous
          </button>
          <p className="text-sm text-gray-600 dark:text-gray-400">
            Page {page + 1}
          </p>
          <button
            onClick={() => setPage(page + 1)}
            disabled={history.length < 50}
            className="btn-secondary disabled:opacity-50"
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
}

'use client';

import { useState } from 'react';
import { useUrlAnalysis } from '@/lib/hooks';
import toast from 'react-hot-toast';

interface Analysis {
  id: string;
  original_url: string;
  final_url: string;
  status_code: number;
  redirect_chain: any[];
  redirect_count: number;
  domain: string;
  response_time_ms: number;
  is_suspicious: boolean;
  error_message?: string;
  created_at: string;
}

export default function URLAnalyzer() {
  const [url, setUrl] = useState('');
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const { analyze, isLoading } = useUrlAnalysis();

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!url.trim()) {
      toast.error('Please enter a URL');
      return;
    }

    try {
      const result = await analyze(url);
      setAnalysis(result);
      toast.success('Analysis complete');
    } catch (error: any) {
      toast.error(error.response?.data?.detail || 'Analysis failed');
    }
  };

  return (
    <div className="space-y-6">
      {/* Input Section */}
      <div className="card p-6">
        <form onSubmit={handleAnalyze} className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-2">
              Enter URL to analyze
            </label>
            <input
              type="url"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://example.com/page"
              className="input-field"
              disabled={isLoading}
            />
            <p className="text-xs text-gray-500 dark:text-gray-400 mt-2">
              Example: https://bit.ly/something or https://example.com
            </p>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className={`w-full btn-primary disabled:opacity-50 disabled:cursor-not-allowed`}
          >
            {isLoading ? (
              <span className="flex items-center justify-center gap-2">
                <span className="animate-spin rounded-full h-4 w-4 border-t-2 border-b-2 border-white"></span>
                Analyzing...
              </span>
            ) : (
              'Analyze URL'
            )}
          </button>
        </form>
      </div>

      {/* Results Section */}
      {analysis && (
        <div className="space-y-4">
          {/* Summary Card */}
          <div className="card p-6 bg-gradient-to-r from-blue-50 to-cyan-50 dark:from-slate-800 dark:to-slate-700">
            <h2 className="text-lg font-semibold mb-4">Analysis Result</h2>

            <div className="grid md:grid-cols-2 gap-4 mb-4">
              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-1">
                  Original URL
                </p>
                <p className="font-mono text-sm break-all">
                  {analysis.original_url}
                </p>
              </div>

              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-1">
                  Final URL
                </p>
                <p className="font-mono text-sm break-all text-green-600 dark:text-green-400">
                  {analysis.final_url || 'N/A'}
                </p>
              </div>
            </div>

            {analysis.error_message ? (
              <div className="bg-red-100 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-3 text-red-700 dark:text-red-300">
                {analysis.error_message}
              </div>
            ) : (
              <div className="grid md:grid-cols-4 gap-4">
                <div className="bg-white dark:bg-slate-800 p-3 rounded-lg">
                  <p className="text-xs text-gray-600 dark:text-gray-400 mb-1">
                    Status Code
                  </p>
                  <p className="text-lg font-semibold">
                    {analysis.status_code || 'N/A'}
                  </p>
                </div>

                <div className="bg-white dark:bg-slate-800 p-3 rounded-lg">
                  <p className="text-xs text-gray-600 dark:text-gray-400 mb-1">
                    Redirects
                  </p>
                  <p className="text-lg font-semibold">
                    {analysis.redirect_count}
                  </p>
                </div>

                <div className="bg-white dark:bg-slate-800 p-3 rounded-lg">
                  <p className="text-xs text-gray-600 dark:text-gray-400 mb-1">
                    Response Time
                  </p>
                  <p className="text-lg font-semibold">
                    {analysis.response_time_ms.toFixed(2)}ms
                  </p>
                </div>

                <div className="bg-white dark:bg-slate-800 p-3 rounded-lg">
                  <p className="text-xs text-gray-600 dark:text-gray-400 mb-1">
                    Status
                  </p>
                  <p className={`text-lg font-semibold ${
                    analysis.is_suspicious
                      ? 'text-red-600 dark:text-red-400'
                      : 'text-green-600 dark:text-green-400'
                  }`}>
                    {analysis.is_suspicious ? '⚠️ Suspicious' : '✓ Safe'}
                  </p>
                </div>
              </div>
            )}
          </div>

          {/* Redirect Chain */}
          {analysis.redirect_chain.length > 0 && (
            <div className="card p-6">
              <h3 className="text-lg font-semibold mb-4">Redirect Chain</h3>
              <div className="space-y-3">
                {analysis.redirect_chain.map((step, index) => (
                  <div key={index} className="border border-gray-200 dark:border-slate-700 rounded-lg p-3">
                    <div className="flex items-start justify-between mb-2">
                      <span className="text-xs font-semibold bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300 px-2 py-1 rounded">
                        Step {step.order + 1}
                      </span>
                      <span className="text-sm font-medium text-gray-600 dark:text-gray-400">
                        {step.status_code}
                      </span>
                    </div>
                    <p className="font-mono text-sm break-all text-gray-700 dark:text-gray-300">
                      {step.url}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

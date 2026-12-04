
import React, { useState } from 'react';
import {
  profileDataset,
  getStatistics,
  getInsights,
  getCorrelation,
} from '../services/analyticsService';

export default function AnalyticsPage() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const analyze = async (action) => {
    if (!file) {
      setError('Please select a CSV file first.');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const data = await action(file);
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const actions = [
    ['Dataset Profile', profileDataset],
    ['Statistics', getStatistics],
    ['Business Insights', getInsights],
    ['Correlation Analysis', getCorrelation],
  ];

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Data Analytics</h1>
        <p className="text-gray-500">
          Explore dataset profiles, statistics and insights.
        </p>
      </div>

      <div className="bg-white border rounded-xl p-6 space-y-4">
        <label className="block font-medium">Select CSV Dataset</label>
        <input
          type="file"
          accept=".csv"
          onChange={(e) => setFile(e.target.files[0])}
        />

        {file && (
          <p className="text-sm text-gray-600">
            Selected: {file.name}
          </p>
        )}

        <div className="flex flex-wrap gap-3">
          {actions.map(([label, action]) => (
            <button
              key={label}
              disabled={loading}
              onClick={() => analyze(action)}
              className="bg-blue-600 text-white px-4 py-2 rounded-lg disabled:opacity-50"
            >
              {label}
            </button>
          ))}
        </div>

        {loading && <p>Analyzing dataset...</p>}
        {error && <p className="text-red-600">{error}</p>}

        {result && (
          <pre className="bg-gray-100 p-4 rounded-lg overflow-auto text-sm">
            {JSON.stringify(result, null, 2)}
          </pre>
        )}
      </div>
    </div>
  );
}

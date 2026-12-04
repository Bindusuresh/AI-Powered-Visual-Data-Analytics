
import React, { useState } from 'react';
import {
  recommendCharts,
  getFilterOptions,
} from '../services/analyticsService';

export default function VisualizationPage() {
  const [file, setFile] = useState(null);
  const [recommendations, setRecommendations] = useState(null);
  const [filters, setFilters] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const analyze = async () => {
    if (!file) {
      setError('Please select a CSV file first.');
      return;
    }

    setLoading(true);
    setError('');
    setRecommendations(null);
    setFilters(null);

    try {
      const [charts, filterData] = await Promise.all([
        recommendCharts(file),
        getFilterOptions(file),
      ]);

      setRecommendations(charts);
      setFilters(filterData);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Data Visualization</h1>
        <p className="text-gray-500">
          Explore chart recommendations and dataset filters.
        </p>
      </div>

      <div className="bg-white border rounded-xl p-6 space-y-4">
        <label className="block font-medium">Select CSV Dataset</label>

        <input
          type="file"
          accept=".csv"
          onChange={(e) => setFile(e.target.files[0])}
        />

        {file && <p className="text-sm text-gray-600">{file.name}</p>}

        <button
          onClick={analyze}
          disabled={loading}
          className="bg-blue-600 text-white px-5 py-3 rounded-lg disabled:opacity-50"
        >
          {loading ? 'Generating...' : 'Generate Recommendations'}
        </button>

        {error && <p className="text-red-600">{error}</p>}

        {recommendations && (
          <section>
            <h2 className="font-semibold mb-2">Chart Recommendations</h2>
            <pre className="bg-gray-100 p-4 rounded-lg overflow-auto text-sm">
              {JSON.stringify(recommendations, null, 2)}
            </pre>
          </section>
        )}

        {filters && (
          <section>
            <h2 className="font-semibold mb-2">Available Filters</h2>
            <pre className="bg-gray-100 p-4 rounded-lg overflow-auto text-sm">
              {JSON.stringify(filters, null, 2)}
            </pre>
          </section>
        )}
      </div>
    </div>
  );
}

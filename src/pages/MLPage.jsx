
import React, { useState } from 'react';
import {
  trainModel,
  getModels,
} from '../services/mlService';

export default function MLPage() {
  const [datasetId, setDatasetId] = useState('');
  const [modelType, setModelType] = useState('classification');
  const [models, setModels] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');

  const handleTrain = async () => {
    if (!datasetId.trim()) {
      setError('Enter a dataset ID.');
      return;
    }

    setLoading(true);
    setError('');
    setMessage('');

    try {
      const result = await trainModel(datasetId, {
        model_type: modelType,
      });
      setMessage(JSON.stringify(result, null, 2));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleModels = async () => {
    setLoading(true);
    setError('');
    setModels(null);

    try {
      setModels(await getModels());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Machine Learning</h1>
        <p className="text-gray-500">
          Configure models and view training results.
        </p>
      </div>

      <div className="bg-white border rounded-xl p-6 space-y-4">
        <label className="block font-medium">Dataset ID</label>
        <input
          value={datasetId}
          onChange={(e) => setDatasetId(e.target.value)}
          placeholder="Enter dataset ID"
          className="w-full border rounded-lg p-3"
        />

        <label className="block font-medium">Model Type</label>
        <select
          value={modelType}
          onChange={(e) => setModelType(e.target.value)}
          className="w-full border rounded-lg p-3"
        >
          <option value="classification">Classification</option>
          <option value="regression">Regression</option>
          <option value="clustering">Clustering</option>
        </select>

        <button
          onClick={handleTrain}
          disabled={loading}
          className="bg-blue-600 text-white px-5 py-3 rounded-lg disabled:opacity-50"
        >
          {loading ? 'Processing...' : 'Train Model'}
        </button>

        <button
          onClick={handleModels}
          disabled={loading}
          className="border px-5 py-3 rounded-lg disabled:opacity-50"
        >
          View Available Models
        </button>

        {error && <p className="text-red-600">{error}</p>}

        {message && (
          <pre className="bg-gray-100 p-4 rounded-lg overflow-auto text-sm">
            {message}
          </pre>
        )}

        {models && (
          <pre className="bg-gray-100 p-4 rounded-lg overflow-auto text-sm">
            {JSON.stringify(models, null, 2)}
          </pre>
        )}
      </div>
    </div>
  );
}

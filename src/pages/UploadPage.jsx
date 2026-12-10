
import React, { useState } from 'react';
import { Upload, FileText, X, CheckCircle } from 'lucide-react';

export default function UploadPage() {
  const [file, setFile] = useState(null);
  const [domain, setDomain] = useState('Retail');
  const [error, setError] = useState('');

  const handleFile = (selectedFile) => {
    setError('');

    if (!selectedFile) return;

    if (!selectedFile.name.toLowerCase().endsWith('.csv')) {
      setError('Only CSV files are supported.');
      setFile(null);
      return;
    }

    if (selectedFile.size > 10 * 1024 * 1024) {
      setError('File size must be below 10 MB.');
      setFile(null);
      return;
    }

    setFile(selectedFile);
  };

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Upload Dataset</h1>
        <p className="text-gray-500">
          Upload your business dataset to begin analysis.
        </p>
      </div>

      <div className="bg-white border rounded-xl p-8 space-y-5">
        <div className="border-2 border-dashed rounded-xl p-10 text-center">
          <Upload className="mx-auto mb-3 text-blue-600" size={40} />

          <h2 className="font-semibold">Choose a CSV file</h2>
          <p className="text-sm text-gray-500 mb-4">
            Maximum file size: 10 MB
          </p>

          <input
            type="file"
            accept=".csv,text/csv"
            onChange={(e) => handleFile(e.target.files[0])}
            className="block mx-auto text-sm"
          />
        </div>

        <div>
          <label className="block font-medium mb-2">
            Business Domain
          </label>

          <select
            value={domain}
            onChange={(e) => setDomain(e.target.value)}
            className="w-full border rounded-lg p-3"
          >
            <option>Retail</option>
            <option>Finance</option>
            <option>Supply Chain</option>
            <option>Inventory</option>
          </select>
        </div>

        {error && (
          <p className="text-red-600 text-sm">{error}</p>
        )}

        {file && (
          <div className="flex items-center justify-between bg-blue-50 p-4 rounded-lg">
            <div className="flex items-center gap-3">
              <FileText className="text-blue-600" />
              <div>
                <p className="font-medium">{file.name}</p>
                <p className="text-xs text-gray-500">
                  {(file.size / 1024).toFixed(1)} KB
                </p>
              </div>
            </div>

            <button
              onClick={() => setFile(null)}
              className="text-red-500"
              aria-label="Remove selected file"
            >
              <X size={20} />
            </button>
          </div>
        )}

        <button
          disabled={!file}
          className="w-full bg-blue-600 text-white rounded-lg p-3 disabled:opacity-40"
          onClick={() => alert(
            `File selected: ${file.name}\nDomain: ${domain}\nBackend upload integration is pending.`
          )}
        >
          <CheckCircle className="inline mr-2" size={18} />
          Continue
        </button>
      </div>
    </div>
  );
}

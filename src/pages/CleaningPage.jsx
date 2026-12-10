
import React, { useState } from 'react';
import { Eraser, CheckCircle } from 'lucide-react';

export default function CleaningPage() {
  const [options, setOptions] = useState({
    missing: true,
    duplicates: true,
    columns: false,
    formats: true,
  });

  const toggle = (key) =>
    setOptions((prev) => ({ ...prev, [key]: !prev[key] }));

  return (
    <div className="p-6 space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Data Cleaning</h1>
        <p className="text-gray-500">
          Configure preprocessing options for your dataset.
        </p>
      </div>

      <div className="bg-white border rounded-xl p-6 space-y-5">
        <h2 className="font-semibold text-lg">Cleaning Operations</h2>

        {[
          ['missing', 'Handle missing values'],
          ['duplicates', 'Remove duplicate records'],
          ['columns', 'Remove empty columns'],
          ['formats', 'Standardize data formats'],
        ].map(([key, label]) => (
          <label key={key} className="flex items-center gap-3">
            <input
              type="checkbox"
              checked={options[key]}
              onChange={() => toggle(key)}
              className="w-4 h-4"
            />
            <span>{label}</span>
          </label>
        ))}

        <button
          onClick={() => alert('Cleaning options selected. Backend integration is pending.')}
          className="bg-blue-600 text-white px-5 py-3 rounded-lg"
        >
          <Eraser className="inline mr-2" size={18} />
          Apply Cleaning
        </button>

        <p className="text-sm text-gray-500">
          Selected options are ready for backend integration.
        </p>
      </div>
    </div>
  );
}

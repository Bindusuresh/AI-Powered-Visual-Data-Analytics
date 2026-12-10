import React, { useEffect, useState } from 'react';
import { Download, FileText, Loader2, Upload } from 'lucide-react';

import { buildReport, downloadReportCsv, getReportCatalog } from '../services/reportService';

export default function ReportsPage() {
  const [catalog, setCatalog] = useState([]);
  const [file, setFile] = useState(null);
  const [report, setReport] = useState(null);
  const [building, setBuilding] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  useEffect(() => {
    getReportCatalog()
      .then((payload) => setCatalog(payload.reports || []))
      .catch((err) => setError(err.message));
  }, []);

  const handleBuild = async (event) => {
    event.preventDefault();
    if (!file) return;
    setBuilding(true);
    setError('');
    setNotice('');
    setReport(null);
    try {
      setReport(await buildReport(file));
    } catch (err) {
      setError(err.message);
    } finally {
      setBuilding(false);
    }
  };

  const handleDownload = async () => {
    if (!file) return;
    setDownloading(true);
    setError('');
    setNotice('');
    try {
      await downloadReportCsv(file);
      setNotice('dataset_report.csv downloaded.');
    } catch (err) {
      setError(err.message);
    } finally {
      setDownloading(false);
    }
  };

  return (
    <div className="space-y-5">
      <div className="rounded-2xl border bg-white p-6">
        <h2 className="flex items-center gap-2 text-xl font-bold">
          <FileText size={20} className="text-indigo-600" /> Reports
        </h2>
        <p className="mt-1 text-sm text-slate-500">
          Build an operational report from a dataset and download it as a CSV file.
        </p>

        <div className="mt-4 grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
          {catalog.map((item) => (
            <div key={item.id} className="rounded-xl border bg-slate-50 p-3">
              <p className="text-xs font-bold text-slate-700">{item.title}</p>
              <p className="mt-1 text-[11px] text-slate-500">{item.description}</p>
            </div>
          ))}
        </div>

        <form onSubmit={handleBuild} className="mt-5 flex flex-wrap items-center gap-3">
          <label className="flex cursor-pointer items-center gap-2 rounded-xl border border-dashed px-4 py-3 text-sm text-slate-600">
            <Upload size={17} className="text-indigo-500" />
            <span className="font-semibold">{file ? file.name : 'Choose a dataset'}</span>
            <input
              type="file"
              accept=".csv,.xlsx,.xls"
              className="hidden"
              onChange={(event) => {
                setFile(event.target.files?.[0] || null);
                setReport(null);
              }}
            />
          </label>

          <button
            type="submit"
            disabled={!file || building}
            className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-bold text-white disabled:opacity-50"
          >
            {building && <Loader2 size={15} className="animate-spin" />}
            {building ? 'Building' : 'Generate report'}
          </button>

          <button
            type="button"
            onClick={handleDownload}
            disabled={!file || downloading}
            className="inline-flex items-center gap-2 rounded-xl border px-4 py-2 text-sm font-bold text-slate-700 disabled:opacity-50"
          >
            {downloading ? <Loader2 size={15} className="animate-spin" /> : <Download size={15} />}
            Download CSV
          </button>
        </form>

        {error && (
          <p className="mt-3 rounded-lg bg-rose-50 px-3 py-2 text-xs font-semibold text-rose-700">
            {error}
          </p>
        )}
        {notice && (
          <p className="mt-3 rounded-lg bg-emerald-50 px-3 py-2 text-xs font-semibold text-emerald-700">
            {notice}
          </p>
        )}
      </div>

      {report && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
            {[
              ['Rows', report.overview.rows],
              ['Columns', report.overview.columns],
              ['Numeric columns', report.overview.numeric_columns],
              ['Missing cells', report.overview.missing_cells],
              ['Duplicate rows', report.overview.duplicate_rows],
            ].map(([label, value]) => (
              <div key={label} className="rounded-2xl border bg-white p-4">
                <p className="text-xs text-slate-500">{label}</p>
                <p className="mt-1 text-xl font-bold text-indigo-700">{value}</p>
              </div>
            ))}
          </div>

          <div className="overflow-auto rounded-2xl border bg-white">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 text-slate-600">
                <tr>
                  {['Column', 'Type', 'Missing', 'Missing %', 'Distinct', 'Min', 'Max', 'Mean', 'Top value'].map(
                    (heading) => (
                      <th key={heading} className="px-3 py-2 font-semibold">
                        {heading}
                      </th>
                    )
                  )}
                </tr>
              </thead>
              <tbody>
                {report.columns.map((column) => (
                  <tr key={column.column} className="border-t">
                    <td className="px-3 py-2 font-semibold">{column.column}</td>
                    <td className="px-3 py-2">{column.dtype}</td>
                    <td className="px-3 py-2">{column.missing}</td>
                    <td className="px-3 py-2">{column.missing_pct}</td>
                    <td className="px-3 py-2">{column.distinct}</td>
                    <td className="px-3 py-2">{column.min ?? '-'}</td>
                    <td className="px-3 py-2">{column.max ?? '-'}</td>
                    <td className="px-3 py-2">{column.mean ?? '-'}</td>
                    <td className="px-3 py-2">{column.top_value ?? '-'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {report.issues.length > 0 && (
            <div className="rounded-2xl border bg-amber-50 p-4">
              <p className="text-xs font-bold uppercase text-amber-700">Data quality flags</p>
              <ul className="mt-2 list-disc space-y-1 pl-5 text-xs text-amber-800">
                {report.issues.map((issue) => (
                  <li key={issue}>{issue}</li>
                ))}
              </ul>
            </div>
          )}
        </>
      )}
    </div>
  );
}

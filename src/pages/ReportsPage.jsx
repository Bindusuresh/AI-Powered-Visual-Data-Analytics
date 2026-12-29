
import React, { useEffect, useState } from 'react';
import {
  Download,
  FileText,
  Loader2,
  Upload,
  CheckCircle2,
  AlertTriangle,
} from 'lucide-react';

import {
  buildReport,
  downloadReportCsv,
  getReportCatalog,
} from '../services/reportService';

export default function ReportsPage() {
  const [catalog, setCatalog] = useState([]);
  const [catalogLoading, setCatalogLoading] = useState(true);
  const [catalogError, setCatalogError] = useState('');

  const [file, setFile] = useState(null);
  const [report, setReport] = useState(null);
  const [building, setBuilding] = useState(false);
  const [downloading, setDownloading] = useState(false);

  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');

  useEffect(() => {
    let active = true;

    getReportCatalog()
      .then((payload) => {
        if (active) setCatalog(payload.reports || []);
      })
      .catch((err) => {
        if (active) setCatalogError(err.message);
      })
      .finally(() => {
        if (active) setCatalogLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const handleBuild = async (event) => {
    event.preventDefault();

    if (!file) return;

    setBuilding(true);
    setError('');
    setNotice('');
    setReport(null);

    try {
      const result = await buildReport(file);
      setReport(result);
      setNotice('Report generated successfully.');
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
      setNotice('dataset_report.csv downloaded successfully.');
    } catch (err) {
      setError(err.message);
    } finally {
      setDownloading(false);
    }
  };

  const formatDate = (value) => {
    if (!value) return 'Not available';

    const date = new Date(value);

    return Number.isNaN(date.getTime())
      ? value
      : date.toLocaleString();
  };

  return (
    <div className="space-y-5">

      {/* Header and report catalogue */}

      <div className="rounded-2xl border bg-white p-6">
        <h2 className="flex items-center gap-2 text-xl font-bold">
          <FileText size={20} className="text-indigo-600" />
          Reports
        </h2>

        <p className="mt-1 text-sm text-slate-500">
          Generate detailed dataset reports, inspect data quality
          and download analytical summaries.
        </p>

        {catalogLoading && (
          <p className="mt-4 flex items-center gap-2 text-xs text-slate-500">
            <Loader2 size={14} className="animate-spin" />
            Loading report catalogue...
          </p>
        )}

        {catalogError && (
          <p className="mt-3 rounded-lg bg-rose-50 p-3 text-xs text-rose-700">
            {catalogError}
          </p>
        )}

        {!catalogLoading && catalog.length === 0 && !catalogError && (
          <p className="mt-4 text-xs text-slate-500">
            No report categories are currently available.
          </p>
        )}

        <div className="mt-4 grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
          {catalog.map((item) => (
            <div key={item.id} className="rounded-xl border bg-slate-50 p-3">
              <p className="text-xs font-bold text-slate-700">
                {item.title}
              </p>
              <p className="mt-1 text-[11px] text-slate-500">
                {item.description}
              </p>
            </div>
          ))}
        </div>

        {/* Upload and actions */}

        <form onSubmit={handleBuild} className="mt-5 flex flex-wrap items-center gap-3">
          <label className="flex cursor-pointer items-center gap-2 rounded-xl border border-dashed px-4 py-3 text-sm text-slate-600">
            <Upload size={17} className="text-indigo-500" />

            <span className="font-semibold">
              {file ? file.name : 'Choose a dataset'}
            </span>

            <input
              type="file"
              accept=".csv,.xlsx,.xls"
              className="hidden"
              onChange={(event) => {
                setFile(event.target.files?.[0] || null);
                setReport(null);
                setError('');
                setNotice('');
              }}
            />
          </label>

          <button
            type="submit"
            disabled={!file || building}
            className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-bold text-white disabled:opacity-50"
          >
            {building && <Loader2 size={15} className="animate-spin" />}
            {building ? 'Building report' : 'Generate report'}
          </button>

          <button
            type="button"
            onClick={handleDownload}
            disabled={!file || downloading}
            className="inline-flex items-center gap-2 rounded-xl border px-4 py-2 text-sm font-bold text-slate-700 disabled:opacity-50"
          >
            {downloading
              ? <Loader2 size={15} className="animate-spin" />
              : <Download size={15} />
            }
            Download CSV
          </button>
        </form>

        {error && (
          <p className="mt-3 rounded-lg bg-rose-50 px-3 py-2 text-xs font-semibold text-rose-700">
            {error}
          </p>
        )}

        {notice && (
          <p className="mt-3 flex items-center gap-2 rounded-lg bg-emerald-50 px-3 py-2 text-xs font-semibold text-emerald-700">
            <CheckCircle2 size={15} />
            {notice}
          </p>
        )}
      </div>

      {/* Generated report */}

      {report && (
        <>
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="text-lg font-bold">Dataset overview</h3>
              <p className="text-xs text-slate-500">
                Generated: {formatDate(report.generated_at)}
              </p>
            </div>

            <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700">
              Report ready
            </span>
          </div>

          {/* Summary cards */}

          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
            {[
              ['Rows', report.overview?.rows],
              ['Columns', report.overview?.columns],
              ['Numeric columns', report.overview?.numeric_columns],
              ['Missing cells', report.overview?.missing_cells],
              ['Duplicate rows', report.overview?.duplicate_rows],
            ].map(([label, value]) => (
              <div key={label} className="rounded-2xl border bg-white p-4">
                <p className="text-xs text-slate-500">{label}</p>
                <p className="mt-1 text-xl font-bold text-indigo-700">
                  {value ?? '-'}
                </p>
              </div>
            ))}
          </div>

          {/* Numeric totals */}

          {Object.keys(report.totals || {}).length > 0 && (
            <div className="rounded-2xl border bg-white p-6">
              <h3 className="text-sm font-bold">Numeric column totals</h3>

              <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                {Object.entries(report.totals).map(([name, total]) => (
                  <div key={name} className="rounded-xl bg-indigo-50 p-3">
                    <p className="text-xs text-slate-500">{name}</p>
                    <p className="mt-1 break-all text-lg font-bold text-indigo-700">
                      {total}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Column profile */}

          <div className="rounded-2xl border bg-white p-5">
            <h3 className="mb-3 text-sm font-bold">Column profile</h3>

            <div className="overflow-auto">
              <table className="w-full min-w-[850px] text-left text-xs">
                <thead className="bg-slate-50 text-slate-600">
                  <tr>
                    {[
                      'Column',
                      'Type',
                      'Missing',
                      'Missing %',
                      'Distinct',
                      'Min',
                      'Max',
                      'Mean',
                      'Total',
                      'Top value',
                      'Top count',
                    ].map((heading) => (
                      <th key={heading} className="px-3 py-3 font-semibold">
                        {heading}
                      </th>
                    ))}
                  </tr>
                </thead>

                <tbody>
                  {(report.columns || []).map((column) => (
                    <tr key={column.column} className="border-t">
                      <td className="px-3 py-3 font-semibold">
                        {column.column}
                      </td>
                      <td className="px-3 py-3">{column.dtype}</td>
                      <td className="px-3 py-3">{column.missing}</td>
                      <td className="px-3 py-3">{column.missing_pct}%</td>
                      <td className="px-3 py-3">{column.distinct}</td>
                      <td className="px-3 py-3">{column.min ?? '-'}</td>
                      <td className="px-3 py-3">{column.max ?? '-'}</td>
                      <td className="px-3 py-3">{column.mean ?? '-'}</td>
                      <td className="px-3 py-3">{column.total ?? '-'}</td>
                      <td className="px-3 py-3">{column.top_value ?? '-'}</td>
                      <td className="px-3 py-3">{column.top_count ?? '-'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {(!report.columns || report.columns.length === 0) && (
              <p className="py-5 text-center text-xs text-slate-500">
                No column information available.
              </p>
            )}
          </div>

          {/* Data quality */}

          <div className={`rounded-2xl border p-5 ${
            report.issues?.length
              ? 'border-amber-200 bg-amber-50'
              : 'border-emerald-200 bg-emerald-50'
          }`}>
            <h3 className={`flex items-center gap-2 text-sm font-bold ${
              report.issues?.length ? 'text-amber-800' : 'text-emerald-800'
            }`}>
              {report.issues?.length
                ? <AlertTriangle size={17} />
                : <CheckCircle2 size={17} />
              }
              Data quality assessment
            </h3>

            {report.issues?.length > 0 ? (
              <ul className="mt-3 list-disc space-y-1 pl-5 text-xs text-amber-800">
                {report.issues.map((issue, index) => (
                  <li key={index}>{issue}</li>
                ))}
              </ul>
            ) : (
              <p className="mt-2 text-xs text-emerald-800">
                No data quality issues were detected by the configured checks.
              </p>
            )}
          </div>
        </>
      )}

      {!report && !building && (
        <div className="rounded-2xl border border-dashed bg-white p-8 text-center">
          <FileText size={30} className="mx-auto text-slate-300" />
          <p className="mt-3 text-sm font-semibold text-slate-600">
            No report generated yet
          </p>
          <p className="mt-1 text-xs text-slate-400">
            Upload a CSV or Excel dataset and select Generate report.
          </p>
        </div>
      )}
    </div>
  );
}

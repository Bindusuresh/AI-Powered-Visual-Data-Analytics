import React, { useCallback, useEffect, useMemo, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  getAnomaliesForSample,
  getDashboardForSample,
  getSampleDatasets,
} from '../services/dashboardService';

const COLORS = ['#4f46e5', '#0ea5e9', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];

const DOMAIN_LABELS = {
  retail: 'Retail',
  finance: 'Finance',
  inventory: 'Inventory',
  supply_chain: 'Supply Chain',
};

const ANOMALY_METHODS = [
  { id: 'isolation_forest', label: 'Isolation Forest' },
  { id: 'lof', label: 'Local Outlier Factor' },
];

const COLLAPSED_CONTROLS = 6;

function formatValue(value) {
  if (typeof value !== 'number') return String(value);
  if (Math.abs(value) >= 10000000) return `${(value / 10000000).toFixed(2)} Cr`;
  if (Math.abs(value) >= 100000) return `${(value / 100000).toFixed(2)} L`;
  return value.toLocaleString('en-IN', { maximumFractionDigits: 2 });
}

function labelFor(key) {
  return key
    .replace(/_/g, ' ')
    .replace(/\bpct\b/g, '%')
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

// Only flat numbers and short text become cards; nested objects stay in the
// detail endpoints so the KPI row stays readable.
function kpiCards(kpis) {
  return Object.entries(kpis || {})
    .filter(([, value]) => typeof value === 'number' || typeof value === 'string')
    .slice(0, 8)
    .map(([key, value]) => ({ key, label: labelFor(key), value }));
}

// A blank control is not a filter: only controls with a value travel to the API.
function compactFilters(values) {
  const out = {};
  Object.entries(values || {}).forEach(([column, value]) => {
    if (value === null || value === undefined || value === '') return;
    if (typeof value === 'object') {
      const min = value.min === '' || value.min === undefined || value.min === null ? undefined : value.min;
      const max = value.max === '' || value.max === undefined || value.max === null ? undefined : value.max;
      if (min === undefined && max === undefined) return;
      out[column] = { ...(min !== undefined ? { min } : {}), ...(max !== undefined ? { max } : {}) };
    } else {
      out[column] = value;
    }
  });
  return out;
}

// Date controls first, then the categorical dropdowns, then the numeric ranges:
// the collapsed panel should show the controls people reach for most.
function buildControls(definitions) {
  const entries = Object.entries(definitions || {});
  const dates = entries.filter(([, spec]) => spec.type === 'date_range');
  const selects = entries.filter(([, spec]) => spec.type === 'select' && (spec.options || []).length > 1);
  const ranges = entries.filter(([, spec]) => spec.type === 'range');
  return [
    ...dates.map(([column, spec]) => ({ column, spec, kind: 'date_range' })),
    ...selects.map(([column, spec]) => ({ column, spec, kind: 'select' })),
    ...ranges.map(([column, spec]) => ({ column, spec, kind: 'range' })),
  ];
}

function ChartCard({ chart }) {
  const data = chart.data || [];
  return (
    <div className="rounded-2xl border bg-white p-5 shadow-sm">
      <h4 className="text-sm font-bold text-slate-700">{chart.title}</h4>
      <p className="mt-1 text-xs text-slate-400">{chart.reason}</p>
      <div className="mt-4 h-56">
        <ResponsiveContainer width="100%" height="100%">
          {chart.chart === 'line' ? (
            <LineChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="name" tick={{ fontSize: 11 }} interval="preserveStartEnd" />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Line type="monotone" dataKey="value" stroke="#4f46e5" dot={false} strokeWidth={2} isAnimationActive={false} />
            </LineChart>
          ) : chart.chart === 'pie' ? (
            <PieChart>
              <Pie data={data} dataKey="value" nameKey="name" outerRadius={80} label isAnimationActive={false}>
                {data.map((entry, index) => (
                  <Cell key={entry.name} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          ) : (
            <BarChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="name" tick={{ fontSize: 11 }} interval={0} angle={-20} textAnchor="end" height={60} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="value" fill="#4f46e5" radius={[6, 6, 0, 0]} isAnimationActive={false} />
            </BarChart>
          )}
        </ResponsiveContainer>
      </div>
    </div>
  );
}

function FilterControl({ control, values, onChange }) {
  const { column, spec, kind } = control;
  const value = values[column];

  const label = (
    <span className="text-xs font-semibold uppercase tracking-wide text-slate-500">
      {labelFor(column)}
    </span>
  );

  if (kind === 'select') {
    return (
      <label className="block">
        {label}
        <select
          className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700"
          value={value === null || value === undefined ? '' : String(value)}
          onChange={(event) => {
            const picked = event.target.value;
            if (picked === '') return onChange(column, null);
            const raw = (spec.options || []).find((option) => String(option) === picked);
            return onChange(column, raw === undefined ? picked : raw);
          }}
        >
          <option value="">All</option>
          {(spec.options || []).map((option) => (
            <option key={String(option)} value={String(option)}>
              {String(option)}
            </option>
          ))}
        </select>
      </label>
    );
  }

  if (kind === 'range') {
    const range = typeof value === 'object' && value !== null ? value : {};
    return (
      <div>
        {label}
        <div className="mt-1 flex items-center gap-2">
          <input
            type="number"
            step="any"
            aria-label={`${column} minimum`}
            placeholder={spec.min !== undefined ? `Min ${spec.min}` : 'Min'}
            className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700"
            value={range.min === undefined ? '' : range.min}
            onChange={(event) => {
              const next = event.target.value === '' ? undefined : Number(event.target.value);
              onChange(column, { ...range, min: next });
            }}
          />
          <span className="text-slate-400">–</span>
          <input
            type="number"
            step="any"
            aria-label={`${column} maximum`}
            placeholder={spec.max !== undefined ? `Max ${spec.max}` : 'Max'}
            className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700"
            value={range.max === undefined ? '' : range.max}
            onChange={(event) => {
              const next = event.target.value === '' ? undefined : Number(event.target.value);
              onChange(column, { ...range, max: next });
            }}
          />
        </div>
      </div>
    );
  }

  const range = typeof value === 'object' && value !== null ? value : {};
  return (
    <div>
      {label}
      <div className="mt-1 flex items-center gap-2">
        <input
          type="date"
          aria-label={`${column} from`}
          min={spec.min}
          max={spec.max}
          className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700"
          value={range.min === undefined ? '' : range.min}
          onChange={(event) =>
            onChange(column, { ...range, min: event.target.value === '' ? undefined : event.target.value })
          }
        />
        <span className="text-slate-400">to</span>
        <input
          type="date"
          aria-label={`${column} to`}
          min={spec.min}
          max={spec.max}
          className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-700"
          value={range.max === undefined ? '' : range.max}
          onChange={(event) =>
            onChange(column, { ...range, max: event.target.value === '' ? undefined : event.target.value })
          }
        />
      </div>
    </div>
  );
}

function FilterPanel({ definitions, values, onChange, onReset, active, rows }) {
  const [expanded, setExpanded] = useState(false);
  const controls = useMemo(() => buildControls(definitions), [definitions]);
  const visible = expanded ? controls : controls.slice(0, COLLAPSED_CONTROLS);

  if (!controls.length) return null;

  return (
    <div className="rounded-2xl border bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h4 className="text-sm font-bold text-slate-700">Filters</h4>
          <p className="text-xs text-slate-400">
            {active > 0
              ? `${active} filter${active === 1 ? '' : 's'} applied · showing ${formatValue(rows?.shown)} of ${formatValue(rows?.total)} rows`
              : 'Narrow the rows: the summary, KPIs, insights, charts and anomalies all follow.'}
          </p>
        </div>
        <div className="flex items-center gap-2">
          {controls.length > COLLAPSED_CONTROLS && (
            <button
              onClick={() => setExpanded((open) => !open)}
              className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-50"
            >
              {expanded ? 'Fewer filters' : `More filters (${controls.length - COLLAPSED_CONTROLS})`}
            </button>
          )}
          <button
            onClick={onReset}
            disabled={active === 0}
            className={`rounded-xl px-3 py-2 text-xs font-semibold ${
              active === 0
                ? 'cursor-not-allowed border border-slate-100 bg-slate-50 text-slate-300'
                : 'border border-slate-200 bg-white text-slate-600 hover:bg-slate-50'
            }`}
          >
            Reset
          </button>
        </div>
      </div>

      <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {visible.map((control) => (
          <FilterControl
            key={control.column}
            control={control}
            values={values}
            onChange={onChange}
          />
        ))}
      </div>
    </div>
  );
}

function AnomalySection({ data, method, onMethodChange, loading }) {
  const records = data?.records || [];
  const columns = data?.display_columns || [];

  return (
    <div className="rounded-2xl border bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h4 className="text-sm font-bold text-slate-700">Anomaly detection</h4>
          <p className="text-xs text-slate-400">
            {data?.available
              ? data.summary
              : data?.reason || (loading ? 'Scanning the rows…' : 'No anomaly scan for these rows.')}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          {ANOMALY_METHODS.map((option) => (
            <button
              key={option.id}
              onClick={() => onMethodChange(option.id)}
              className={`rounded-xl px-3 py-2 text-xs font-semibold ${
                method === option.id
                  ? 'bg-rose-600 text-white'
                  : 'border border-slate-200 bg-white text-slate-600 hover:bg-slate-50'
              }`}
            >
              {option.label}
            </button>
          ))}
        </div>
      </div>

      {data?.available && (
        <>
          <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-2xl border border-rose-100 bg-rose-50/60 p-5">
              <p className="text-xs uppercase tracking-wide text-rose-500">Flagged records</p>
              <p className="mt-2 text-2xl font-bold text-rose-700">{formatValue(data.flagged_count)}</p>
              <p className="mt-1 text-xs text-rose-500">
                {data.flagged_pct}% of {formatValue(data.rows)} rows · {data.method_label}
              </p>
            </div>
            <div className="rounded-2xl border bg-white p-5 sm:col-span-1 lg:col-span-3">
              <p className="text-xs uppercase tracking-wide text-slate-400">
                Most unusual records
              </p>
              <p className="mt-2 text-sm text-slate-600">
                {records.length
                  ? `Top ${records.length} flagged rows, highest score first. The table below says which columns pushed each row out.`
                  : 'No record scored as unusual at this contamination level.'}
              </p>
            </div>
          </div>

          {data.chart && data.chart.data?.length > 0 && (
            <div className="mt-4 h-56">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.chart.data}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="name" tick={{ fontSize: 11 }} interval={0} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="value" fill="#e11d48" radius={[6, 6, 0, 0]} isAnimationActive={false} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}

          {records.length > 0 && (
            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="text-slate-400">
                    <th className="px-2 py-2 font-semibold">Row</th>
                    {columns.map((column) => (
                      <th key={column} className="px-2 py-2 font-semibold">
                        {labelFor(column)}
                      </th>
                    ))}
                    <th className="px-2 py-2 font-semibold">Score</th>
                    <th className="px-2 py-2 font-semibold">Why it stands out</th>
                  </tr>
                </thead>
                <tbody>
                  {records.map((record) => (
                    <tr key={record.row} className="border-t border-slate-100 align-top">
                      <td className="px-2 py-2 font-semibold text-slate-700">#{record.row}</td>
                      {columns.map((column) => (
                        <td key={column} className="px-2 py-2 text-slate-600">
                          {formatValue(record.values?.[column] ?? '—')}
                        </td>
                      ))}
                      <td className="px-2 py-2 font-semibold text-rose-600">
                        {Number(record.score).toFixed(2)}
                      </td>
                      <td className="px-2 py-2 text-slate-500">
                        {(record.reasons || []).join('; ') || '—'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}
    </div>
  );
}

function domainFromUrl(fallback) {
  // ?domain=finance opens the dashboard on that domain, which is handy for a
  // demonstration link or a screenshot.
  const requested = new URLSearchParams(window.location.search).get('domain');
  return requested || fallback;
}

export default function DashboardOverview({ initialDomain = 'retail' }) {
  const [datasets, setDatasets] = useState([]);
  const [domain, setDomain] = useState(() => domainFromUrl(initialDomain));
  const [filterValues, setFilterValues] = useState({});
  const [appliedFilters, setAppliedFilters] = useState({});
  const [method, setMethod] = useState('isolation_forest');
  const [payload, setPayload] = useState(null);
  const [anomalies, setAnomalies] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    getSampleDatasets()
      .then((data) => setDatasets(data.datasets || []))
      .catch(() => setDatasets([]));
  }, []);

  const filterKey = useMemo(() => JSON.stringify(compactFilters(filterValues)), [filterValues]);

  // Typing in a range box should not fire a request per keystroke.
  useEffect(() => {
    const timer = setTimeout(() => {
      setAppliedFilters((previous) =>
        JSON.stringify(previous) === filterKey ? previous : JSON.parse(filterKey)
      );
    }, 300);
    return () => clearTimeout(timer);
  }, [filterKey]);

  const load = useCallback(async (nextDomain, filters, nextMethod) => {
    setLoading(true);
    setError('');
    try {
      const [overview, scan] = await Promise.all([
        getDashboardForSample(nextDomain, filters),
        getAnomaliesForSample(nextDomain, filters, nextMethod).catch(() => null),
      ]);
      setPayload(overview);
      setAnomalies(scan);
    } catch (err) {
      setError(err.message);
      setPayload(null);
      setAnomalies(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load(domain, appliedFilters, method);
  }, [domain, appliedFilters, method, load]);

  const changeDomain = (nextDomain) => {
    setFilterValues({});
    setAppliedFilters({});
    setDomain(nextDomain);
  };

  const changeFilter = (column, value) => {
    setFilterValues((previous) => {
      const next = { ...previous };
      if (value === null || value === undefined || value === '') {
        delete next[column];
      } else {
        next[column] = value;
      }
      return next;
    });
  };

  const resetFilters = () => {
    setFilterValues({});
    setAppliedFilters({});
  };

  const cards = kpiCards(payload?.kpis);
  const summary = payload?.summary;
  const activeFilters = Object.keys(compactFilters(filterValues)).length;

  return (
    <section className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 className="text-lg font-bold text-slate-800">Business domain KPIs</h3>
          <p className="text-sm text-slate-500">
            Live KPIs, insights, charts and anomalies for each supported domain dataset.
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          {(datasets.length ? datasets.map((d) => d.domain) : Object.keys(DOMAIN_LABELS)).map((id) => (
            <button
              key={id}
              onClick={() => changeDomain(id)}
              className={`rounded-xl px-4 py-2 text-sm font-semibold ${
                domain === id
                  ? 'bg-indigo-600 text-white'
                  : 'border border-slate-200 bg-white text-slate-600 hover:bg-slate-50'
              }`}
            >
              {DOMAIN_LABELS[id] || id}
            </button>
          ))}
        </div>
      </div>

      {error && <p className="text-sm text-red-600">{error}</p>}

      <FilterPanel
        definitions={payload?.filters}
        values={filterValues}
        onChange={changeFilter}
        onReset={resetFilters}
        active={activeFilters}
        rows={payload?.rows}
      />

      {loading && !payload && <p className="text-sm text-slate-500">Loading dashboard…</p>}

      {summary && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[
            ['Rows', formatValue(summary.rows)],
            ['Columns', formatValue(summary.columns)],
            ['Missing cells', `${summary.missing_pct}%`],
            ['Duplicate rows', formatValue(summary.duplicate_rows)],
          ].map(([label, value]) => (
            <div key={label} className="rounded-2xl border bg-white p-5 shadow-sm">
              <p className="text-xs uppercase tracking-wide text-slate-400">{label}</p>
              <p className="mt-2 text-2xl font-bold text-indigo-700">{value}</p>
            </div>
          ))}
        </div>
      )}

      <AnomalySection
        data={anomalies}
        method={method}
        onMethodChange={setMethod}
        loading={loading}
      />

      {cards.length > 0 && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {cards.map((card) => (
            <div key={card.key} className="rounded-2xl border bg-white p-5 shadow-sm">
              <p className="text-xs uppercase tracking-wide text-slate-400">{card.label}</p>
              <p className="mt-2 break-words text-xl font-bold text-slate-800">
                {formatValue(card.value)}
              </p>
            </div>
          ))}
        </div>
      )}

      {payload?.insights?.length > 0 && (
        <div className="rounded-2xl border bg-white p-5 shadow-sm">
          <h4 className="text-sm font-bold text-slate-700">
            {DOMAIN_LABELS[payload.domain] || payload.domain} insights
          </h4>
          <ul className="mt-3 space-y-2 text-sm text-slate-600">
            {payload.insights.map((line) => (
              <li key={line} className="flex gap-2">
                <span className="text-indigo-500">•</span>
                <span>{line}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {payload?.charts?.length > 0 && (
        <div className="grid gap-4 lg:grid-cols-2">
          {payload.charts.map((chart) => (
            <ChartCard key={`${chart.chart}-${chart.x}-${chart.y}`} chart={chart} />
          ))}
        </div>
      )}

      {payload?.domain_error && (
        <p className="text-sm text-amber-600">{payload.domain_error}</p>
      )}
    </section>
  );
}

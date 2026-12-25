import React, { useCallback, useEffect, useState } from 'react';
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

function domainFromUrl(fallback) {
  // ?domain=finance opens the dashboard on that domain, which is handy for a
  // demonstration link or a screenshot.
  const requested = new URLSearchParams(window.location.search).get('domain');
  return requested || fallback;
}

export default function DashboardOverview({ initialDomain = 'retail' }) {
  const [datasets, setDatasets] = useState([]);
  const [domain, setDomain] = useState(() => domainFromUrl(initialDomain));
  const [payload, setPayload] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    getSampleDatasets()
      .then((data) => setDatasets(data.datasets || []))
      .catch(() => setDatasets([]));
  }, []);

  const load = useCallback(async (nextDomain) => {
    setLoading(true);
    setError('');
    try {
      setPayload(await getDashboardForSample(nextDomain));
    } catch (err) {
      setError(err.message);
      setPayload(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load(domain);
  }, [domain, load]);

  const cards = kpiCards(payload?.kpis);
  const summary = payload?.summary;

  return (
    <section className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 className="text-lg font-bold text-slate-800">Business domain KPIs</h3>
          <p className="text-sm text-slate-500">
            Live KPIs, insights and charts for each supported domain dataset.
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          {(datasets.length ? datasets.map((d) => d.domain) : Object.keys(DOMAIN_LABELS)).map((id) => (
            <button
              key={id}
              onClick={() => setDomain(id)}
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

      {loading && <p className="text-sm text-slate-500">Loading dashboard…</p>}
      {error && <p className="text-sm text-red-600">{error}</p>}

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

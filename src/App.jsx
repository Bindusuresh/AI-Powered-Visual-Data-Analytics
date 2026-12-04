
import React, { useState } from 'react';
import {
  LayoutDashboard, Upload, Database, Sparkles, BarChart3,
  BrainCircuit, FileText, Settings, Menu, X, ShieldCheck,
  CheckCircle, AlertCircle, Loader2, FileSpreadsheet
} from 'lucide-react';

import {
  profileDataset,
  getStatistics,
  getInsights,
  getCorrelation,
  recommendCharts
} from './services/analyticsService';

const roles = {
  Admin: ['dashboard', 'upload', 'cleaning', 'analytics', 'visualization', 'ml', 'reports', 'settings'],
  'Business Analyst': ['dashboard', 'upload', 'cleaning', 'analytics', 'visualization', 'ml', 'reports'],
  Manager: ['dashboard', 'analytics', 'visualization', 'reports'],
  Viewer: ['dashboard', 'reports']
};

const navigation = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'upload', label: 'Upload Dataset', icon: Upload },
  { id: 'cleaning', label: 'Data Cleaning', icon: Database },
  { id: 'analytics', label: 'Data Profiling & Analytics', icon: BarChart3 },
  { id: 'visualization', label: 'Visualization', icon: Sparkles },
  { id: 'ml', label: 'Machine Learning', icon: BrainCircuit },
  { id: 'reports', label: 'Reports', icon: FileText },
  { id: 'settings', label: 'Settings', icon: Settings }
];

const titles = {
  dashboard: 'INSIGHT 360 Dashboard',
  upload: 'Dataset Upload',
  cleaning: 'Data Cleaning',
  analytics: 'Data Profiling & Analytics',
  visualization: 'Data Visualization',
  ml: 'Machine Learning',
  reports: 'Reports',
  settings: 'Settings'
};

function App() {
  const [page, setPage] = useState('dashboard');
  const [role, setRole] = useState('Business Analyst');
  const [file, setFile] = useState(null);
  const [mobileMenu, setMobileMenu] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [results, setResults] = useState({});
  const [domain, setDomain] = useState('Retail');

  const allowedPages = roles[role];

  const navigate = (id) => {
    if (!allowedPages.includes(id)) return;
    setPage(id);
    setError('');
    setMobileMenu(false);
  };

  const runAnalysis = async (type) => {
    if (!file) {
      setError('Please upload a CSV dataset first.');
      return;
    }

    setLoading(true);
    setError('');

    try {
      let result;

      if (type === 'profile') result = await profileDataset(file);
      if (type === 'statistics') result = await getStatistics(file);
      if (type === 'insights') result = await getInsights(file);
      if (type === 'correlation') result = await getCorrelation(file);
      if (type === 'charts') result = await recommendCharts(file);

      setResults(previous => ({ ...previous, [type]: result }));
    } catch (err) {
      setError(err.message || 'Unable to communicate with the backend. Check whether the API is running.');
    } finally {
      setLoading(false);
    }
  };

  const selectFile = (selectedFile) => {
    if (!selectedFile) return;

    if (!selectedFile.name.toLowerCase().endsWith('.csv')) {
      setError('Please select a CSV file. The current analytics backend accepts CSV files.');
      return;
    }

    setFile(selectedFile);
    setResults({});
    setError('');
  };

  const renderResult = (data) => (
    <pre className="mt-3 max-h-80 overflow-auto rounded-xl bg-slate-950 p-4 text-xs text-green-300 whitespace-pre-wrap">
      {JSON.stringify(data, null, 2)}
    </pre>
  );

  const actionButton = (label, type) => (
    <button
      onClick={() => runAnalysis(type)}
      disabled={loading || !file}
      className="rounded-xl bg-indigo-600 px-4 py-3 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-40"
    >
      {loading ? 'Processing...' : label}
    </button>
  );

  const resultCard = (title, type) => (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <h3 className="font-bold text-slate-800">{title}</h3>
      {results[type] ? renderResult(results[type]) : (
        <p className="mt-3 text-sm text-slate-500">No results yet. Select the action to begin.</p>
      )}
    </div>
  );

  const pageContent = () => {
    switch (page) {
      case 'dashboard':
        return (
          <div className="space-y-6">
            <div>
              <p className="text-sm text-indigo-600 font-semibold">BUSINESS INTELLIGENCE PLATFORM</p>
              <h2 className="mt-2 text-3xl font-bold text-slate-900">Welcome to INSIGHT 360</h2>
              <p className="mt-2 text-slate-500">Your unified platform for data analysis and business intelligence.</p>
            </div>

            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
              {[
                ['Business Domains', '04', 'Retail, Finance, Supply Chain, Inventory'],
                ['Available Modules', '05', 'Upload, Cleaning, Analytics, Visualization, ML'],
                ['Current Dataset', file ? file.name : 'None', file ? 'Selected successfully' : 'Upload a dataset to begin'],
                ['User Role', role, 'Current access level']
              ].map(([title, value, description]) => (
                <div key={title} className="rounded-2xl border bg-white p-5 shadow-sm">
                  <p className="text-sm text-slate-500">{title}</p>
                  <h3 className="mt-2 break-words text-xl font-bold text-indigo-700">{value}</h3>
                  <p className="mt-2 text-xs text-slate-400">{description}</p>
                </div>
              ))}
            </div>

            <div className="rounded-2xl bg-gradient-to-r from-indigo-700 to-blue-600 p-7 text-white">
              <h3 className="text-xl font-bold">Start analysing your data</h3>
              <p className="mt-2 text-sm text-indigo-100">Upload a CSV dataset and explore its statistics, insights and visualizations.</p>
              <button onClick={() => navigate('upload')} className="mt-5 rounded-xl bg-white px-5 py-3 text-sm font-bold text-indigo-700">
                Upload Dataset →
              </button>
            </div>
          </div>
        );

      case 'upload':
        return (
          <div className="max-w-3xl space-y-6">
            <div>
              <h2 className="text-xl font-bold">Upload your dataset</h2>
              <p className="mt-1 text-sm text-slate-500">Select a CSV file to start your analytics workflow.</p>
            </div>

            <div className="rounded-2xl border-2 border-dashed border-indigo-300 bg-white p-10 text-center">
              <FileSpreadsheet className="mx-auto h-12 w-12 text-indigo-500" />
              <h3 className="mt-4 font-bold">Choose your dataset</h3>
              <p className="mt-2 text-sm text-slate-500">CSV files supported by the current analytics API</p>
              <input
                type="file"
                accept=".csv,text/csv"
                onChange={(e) => selectFile(e.target.files?.[0])}
                className="mx-auto mt-5 block max-w-full text-sm"
              />
            </div>

            {file && (
              <div className="flex items-center gap-3 rounded-xl border border-green-200 bg-green-50 p-4">
                <CheckCircle className="text-green-600" />
                <div className="min-w-0">
                  <p className="break-all font-semibold text-green-800">{file.name}</p>
                  <p className="text-xs text-green-700">{(file.size / 1024).toFixed(2)} KB · Ready for analysis</p>
                </div>
              </div>
            )}

            <div className="rounded-xl border bg-white p-5">
              <label className="block text-sm font-semibold">Business domain</label>
              <select value={domain} onChange={e => setDomain(e.target.value)} className="mt-2 w-full rounded-lg border p-3">
                {['Retail', 'Finance', 'Supply Chain', 'Inventory'].map(d => <option key={d}>{d}</option>)}
              </select>
              <p className="mt-2 text-xs text-slate-500">Domain selection is currently a frontend classification; backend domain-specific processing is not yet connected.</p>
            </div>

            <button onClick={() => navigate('analytics')} disabled={!file} className="rounded-xl bg-indigo-600 px-6 py-3 font-semibold text-white disabled:opacity-40">
              Continue to Analytics →
            </button>
          </div>
        );

      case 'analytics':
        return (
          <div className="space-y-5">
            <div>
              <h2 className="text-xl font-bold">Data Profiling & Analytics</h2>
              <p className="mt-1 text-sm text-slate-500">Generate statistical summaries, correlations and business insights.</p>
            </div>

            {!file && <p className="rounded-xl bg-amber-50 p-4 text-sm text-amber-800">Upload a CSV dataset before running analytics.</p>}

            <div className="flex flex-wrap gap-3">
              {actionButton('Generate Profile', 'profile')}
              {actionButton('Calculate Statistics', 'statistics')}
              {actionButton('Generate Insights', 'insights')}
              {actionButton('Correlation Analysis', 'correlation')}
            </div>

            {resultCard('Dataset Profile', 'profile')}
            {resultCard('Statistical Analysis', 'statistics')}
            {resultCard('Business Insights', 'insights')}
            {resultCard('Correlation Analysis', 'correlation')}
          </div>
        );

      case 'visualization':
        return (
          <div className="space-y-5">
            <div>
              <h2 className="text-xl font-bold">Data Visualization</h2>
              <p className="mt-1 text-sm text-slate-500">Discover recommended charts for your uploaded dataset.</p>
            </div>
            {actionButton('Recommend Charts', 'charts')}
            {resultCard('Chart Recommendations', 'charts')}
            <div className="rounded-xl border bg-white p-5">
              <p className="font-semibold">Chart rendering</p>
              <p className="mt-2 text-sm text-slate-500">The backend returns Plotly chart specifications. Interactive chart rendering will be connected when the chart renderer dependency is added.</p>
            </div>
          </div>
        );

      case 'cleaning':
      case 'ml':
        return (
          <div className="rounded-2xl border bg-white p-8">
            <Database className="h-10 w-10 text-indigo-500" />
            <h2 className="mt-4 text-xl font-bold">{titles[page]}</h2>
            <p className="mt-2 text-sm text-slate-500">
              The frontend workspace is ready for this module. The corresponding backend API is not yet implemented in the current repository.
            </p>
            <p className="mt-3 text-xs text-amber-700">Integration pending backend endpoint availability.</p>
          </div>
        );

      case 'reports':
        return (
          <div className="rounded-2xl border bg-white p-8">
            <FileText className="h-10 w-10 text-indigo-500" />
            <h2 className="mt-4 text-xl font-bold">Reports</h2>
            <p className="mt-2 text-sm text-slate-500">Reports workspace. Report generation and download APIs are pending.</p>
          </div>
        );

      case 'settings':
        return (
          <div className="max-w-xl rounded-2xl border bg-white p-6">
            <h2 className="text-xl font-bold">User Settings</h2>
            <label className="mt-5 block text-sm font-semibold">Preview user role</label>
            <select value={role} onChange={e => { setRole(e.target.value); setPage('dashboard'); }} className="mt-2 w-full rounded-lg border p-3">
              {Object.keys(roles).map(r => <option key={r}>{r}</option>)}
            </select>
            <p className="mt-3 text-xs text-amber-700">Demo role selector only. Real authentication and backend authorization are not implemented yet.</p>
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="flex min-h-screen bg-slate-50 text-slate-800">
      {mobileMenu && <div onClick={() => setMobileMenu(false)} className="fixed inset-0 z-30 bg-black/40 lg:hidden" />}

      <aside className={`fixed inset-y-0 left-0 z-40 flex w-72 flex-col border-r bg-white transition-transform lg:static lg:translate-x-0 ${mobileMenu ? 'translate-x-0' : '-translate-x-full'}`}>
        <div className="border-b p-6">
          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-indigo-600 p-3 text-white"><BarChart3 /></div>
            <div>
              <h1 className="text-xl font-extrabold">INSIGHT 360</h1>
              <p className="text-xs text-slate-500">Business Intelligence Platform</p>
            </div>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-4">
          <p className="mb-3 px-3 text-xs font-bold uppercase text-slate-400">Workspace</p>
          <nav className="space-y-1">
            {navigation.filter(item => allowedPages.includes(item.id)).map(item => {
              const Icon = item.icon;
              return (
                <button key={item.id} onClick={() => navigate(item.id)} className={`flex w-full items-center gap-3 rounded-xl px-4 py-3 text-left text-sm font-semibold ${page === item.id ? 'bg-indigo-600 text-white' : 'text-slate-600 hover:bg-slate-100'}`}>
                  <Icon size={18} />
                  {item.label}
                </button>
              );
            })}
          </nav>
        </div>

        <div className="border-t p-4">
          <div className="flex items-center gap-2 text-xs text-slate-500">
            <ShieldCheck size={17} className="text-green-600" />
            Current role: {role}
          </div>
          <p className="mt-2 text-xs text-slate-400">Frontend role preview</p>
        </div>
      </aside>

      <main className="min-w-0 flex-1">
        <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b bg-white px-5 sm:px-8">
          <div className="flex items-center gap-3">
            <button onClick={() => setMobileMenu(!mobileMenu)} className="rounded-lg p-2 hover:bg-slate-100 lg:hidden">
              {mobileMenu ? <X /> : <Menu />}
            </button>
            <h2 className="font-bold">{titles[page]}</h2>
          </div>
          <span className="hidden rounded-full bg-indigo-50 px-3 py-2 text-xs font-semibold text-indigo-700 sm:block">{role}</span>
        </header>

        <div className="mx-auto max-w-7xl space-y-5 p-5 sm:p-8">
          {error && (
            <div className="flex items-start gap-2 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
              <AlertCircle size={18} />
              <span>{error}</span>
              <button onClick={() => setError('')} className="ml-auto font-bold">×</button>
            </div>
          )}

          {loading && (
            <div className="flex items-center gap-2 text-sm text-indigo-600">
              <Loader2 className="animate-spin" size={18} /> Processing your request...
            </div>
          )}

          {pageContent()}
        </div>

        <footer className="border-t bg-white px-6 py-4 text-center text-xs text-slate-400">
          INSIGHT 360 · Unified Business Intelligence Platform
        </footer>
      </main>
    </div>
  );
}

export default App;

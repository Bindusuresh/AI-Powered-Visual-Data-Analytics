
import React, { useState } from 'react';
import {
  LayoutDashboard,
  Upload,
  Database,
  Sparkles,
  BarChart3,
  BrainCircuit,
  FileText,
  Settings,
  Menu,
  X,
  ShieldCheck,
} from 'lucide-react';

import { useAuth } from './context/AuthContext';

import UploadPage from './pages/UploadPage';
import CleaningPage from './pages/CleaningPage';
import AnalyticsPage from './pages/AnalyticsPage';
import VisualizationPage from './pages/VisualizationPage';
import MLPage from './pages/MLPage';

const navigation = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'upload', label: 'Upload Dataset', icon: Upload },
  { id: 'cleaning', label: 'Data Cleaning', icon: Database },
  { id: 'analytics', label: 'Data Profiling & Analytics', icon: BarChart3 },
  { id: 'visualization', label: 'Visualization', icon: Sparkles },
  { id: 'ml', label: 'Machine Learning', icon: BrainCircuit },
  { id: 'reports', label: 'Reports', icon: FileText },
  { id: 'settings', label: 'Settings', icon: Settings },
];

const titles = {
  dashboard: 'INSIGHT 360 Dashboard',
  upload: 'Dataset Upload',
  cleaning: 'Data Cleaning',
  analytics: 'Data Profiling & Analytics',
  visualization: 'Data Visualization',
  ml: 'Machine Learning',
  reports: 'Reports',
  settings: 'Settings',
};

const permissions = {
  Admin: navigation.map(item => item.id),
  'Business Analyst': [
    'dashboard',
    'upload',
    'cleaning',
    'analytics',
    'visualization',
    'ml',
    'reports',
  ],
  Manager: ['dashboard', 'analytics', 'visualization', 'reports'],
  Viewer: ['dashboard', 'reports'],
};

export default function App() {
  const { user, role, changeRole, availableRoles } = useAuth();

  const [page, setPage] = useState('dashboard');
  const [mobileMenu, setMobileMenu] = useState(false);

  const allowedPages = permissions[role] || [];

  const navigate = (id) => {
    if (!allowedPages.includes(id)) return;
    setPage(id);
    setMobileMenu(false);
  };

  const content = () => {
    switch (page) {
      case 'dashboard':
        return (
          <div className="space-y-6">
            <div>
              <p className="text-sm font-semibold text-indigo-600">
                BUSINESS INTELLIGENCE PLATFORM
              </p>
              <h2 className="mt-2 text-3xl font-bold">
                Welcome to INSIGHT 360
              </h2>
              <p className="mt-2 text-slate-500">
                Your unified platform for data analysis and business intelligence.
              </p>
            </div>

            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
              {[
                ['Business Domains', '04', 'Retail, Finance, Supply Chain, Inventory'],
                ['Analytics Modules', '05', 'Upload, Cleaning, Profiling, Visualization, ML'],
                ['Platform', 'INSIGHT 360', 'AI-powered visual analytics'],
                ['User Role', role, 'Current access level'],
              ].map(([title, value, description]) => (
                <div key={title} className="rounded-2xl border bg-white p-5 shadow-sm">
                  <p className="text-sm text-slate-500">{title}</p>
                  <h3 className="mt-2 break-words text-xl font-bold text-indigo-700">
                    {value}
                  </h3>
                  <p className="mt-2 text-xs text-slate-400">{description}</p>
                </div>
              ))}
            </div>

            <div className="rounded-2xl bg-gradient-to-r from-indigo-700 to-blue-600 p-7 text-white">
              <h3 className="text-xl font-bold">Start analysing your data</h3>
              <p className="mt-2 text-sm text-indigo-100">
                Upload a dataset and explore its statistics and insights.
              </p>
              <button
                onClick={() => navigate('upload')}
                className="mt-5 rounded-xl bg-white px-5 py-3 text-sm font-bold text-indigo-700"
              >
                Upload Dataset →
              </button>
            </div>
          </div>
        );

      case 'upload':
        return <UploadPage />;

      case 'cleaning':
        return <CleaningPage />;

      case 'analytics':
        return <AnalyticsPage />;

      case 'visualization':
        return <VisualizationPage />;

      case 'ml':
        return <MLPage />;

      case 'reports':
        return (
          <div className="rounded-2xl border bg-white p-8">
            <FileText className="h-10 w-10 text-indigo-500" />
            <h2 className="mt-4 text-xl font-bold">Reports</h2>
            <p className="mt-2 text-sm text-slate-500">
              Report generation integration is pending.
            </p>
          </div>
        );

      case 'settings':
        return (
          <div className="max-w-xl rounded-2xl border bg-white p-6">
            <h2 className="text-xl font-bold">Settings</h2>
            <p className="mt-2 text-sm text-slate-500">
              Signed in as {user?.name || 'Demo User'}
            </p>

            <label className="mt-5 block text-sm font-semibold">
              Preview user role
            </label>

            <select
              value={role}
              onChange={(e) => {
                changeRole(e.target.value);
                setPage('dashboard');
              }}
              className="mt-2 w-full rounded-lg border p-3"
            >
              {availableRoles.map(r => (
                <option key={r}>{r}</option>
              ))}
            </select>

            <p className="mt-3 text-xs text-amber-700">
              Demo role switching only. Backend authentication and authorization
              are not implemented yet.
            </p>
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="flex min-h-screen bg-slate-50 text-slate-800">
      {mobileMenu && (
        <div
          onClick={() => setMobileMenu(false)}
          className="fixed inset-0 z-30 bg-black/40 lg:hidden"
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-72 flex-col border-r bg-white transition-transform lg:static lg:translate-x-0 ${
          mobileMenu ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="border-b p-6">
          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-indigo-600 p-3 text-white">
              <BarChart3 />
            </div>
            <div>
              <h1 className="text-xl font-extrabold">INSIGHT 360</h1>
              <p className="text-xs text-slate-500">
                Business Intelligence Platform
              </p>
            </div>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-4">
          <p className="mb-3 px-3 text-xs font-bold uppercase text-slate-400">
            Workspace
          </p>

          <nav className="space-y-1">
            {navigation
              .filter(item => allowedPages.includes(item.id))
              .map(item => {
                const Icon = item.icon;

                return (
                  <button
                    key={item.id}
                    onClick={() => navigate(item.id)}
                    className={`flex w-full items-center gap-3 rounded-xl px-4 py-3 text-left text-sm font-semibold ${
                      page === item.id
                        ? 'bg-indigo-600 text-white'
                        : 'text-slate-600 hover:bg-slate-100'
                    }`}
                  >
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
        </div>
      </aside>

      <main className="min-w-0 flex-1">
        <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b bg-white px-5 sm:px-8">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileMenu(!mobileMenu)}
              className="rounded-lg p-2 hover:bg-slate-100 lg:hidden"
            >
              {mobileMenu ? <X /> : <Menu />}
            </button>
            <h2 className="font-bold">{titles[page]}</h2>
          </div>

          <span className="hidden rounded-full bg-indigo-50 px-3 py-2 text-xs font-semibold text-indigo-700 sm:block">
            {role}
          </span>
        </header>

        <div className="mx-auto max-w-7xl space-y-5 p-5 sm:p-8">
          {content()}
        </div>

        <footer className="border-t bg-white px-6 py-4 text-center text-xs text-slate-400">
          INSIGHT 360 · Unified Business Intelligence Platform
        </footer>
      </main>
    </div>
  );
}

import React, { useState } from 'react';
import {
  AlertCircle,
  BarChart3,
  LockKeyhole,
  LogIn,
  Loader2,
  ShieldCheck,
  User,
} from 'lucide-react';

import { useAuth } from '../context/AuthContext';

// The seeded demo accounts (see README and backend/app/database/models.py).
const DEMO_ACCOUNTS = [
  { role: 'Admin', username: 'admin', password: 'Admin@123' },
  { role: 'Business Analyst', username: 'analyst', password: 'Analyst@123' },
  { role: 'Manager', username: 'manager', password: 'Manager@123' },
  { role: 'Viewer', username: 'viewer', password: 'Viewer@123' },
];

export default function LoginPage() {
  const { login } = useAuth();

  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const submit = async (event) => {
    event.preventDefault();
    setError('');
    setSubmitting(true);

    try {
      await login(username.trim(), password);
    } catch (err) {
      setError(err.message || 'Unable to sign in.');
    } finally {
      setSubmitting(false);
    }
  };

  const fill = (account) => {
    setUsername(account.username);
    setPassword(account.password);
    setError('');
  };

  return (
    <div className="flex min-h-screen bg-slate-50 text-slate-800">
      {/* Brand panel */}
      <div className="hidden w-1/2 flex-col justify-between bg-gradient-to-br from-indigo-700 via-indigo-600 to-blue-600 p-12 text-white lg:flex">
        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-white/15 p-3">
            <BarChart3 size={26} />
          </div>
          <div>
            <p className="text-2xl font-extrabold tracking-tight">INSIGHT 360</p>
            <p className="text-xs text-indigo-100">
              Business Intelligence Platform
            </p>
          </div>
        </div>

        <div className="max-w-md">
          <h1 className="text-3xl font-bold leading-tight">
            Sign in to analyse, predict and explain your business data.
          </h1>
          <p className="mt-4 text-sm text-indigo-100">
            One connected workflow: prepare, explore, predict, understand, act.
            Every page you see is limited to what your role is allowed to use.
          </p>

          <div className="mt-8 space-y-3 text-sm">
            {[
              'Upload and clean CSV or Excel datasets',
              'Profile, visualise and forecast in one place',
              'Ask the AI agent questions about your data',
            ].map((line) => (
              <div key={line} className="flex items-center gap-3">
                <ShieldCheck size={16} className="text-indigo-200" />
                <span className="text-indigo-50">{line}</span>
              </div>
            ))}
          </div>
        </div>

        <p className="text-xs text-indigo-200">
          Admin · Business Analyst · Manager · Viewer
        </p>
      </div>

      {/* Sign-in form */}
      <div className="flex w-full items-center justify-center p-6 lg:w-1/2">
        <div className="w-full max-w-md">
          <div className="mb-6 flex items-center gap-3 lg:hidden">
            <div className="rounded-xl bg-indigo-600 p-3 text-white">
              <BarChart3 size={22} />
            </div>
            <div>
              <p className="text-xl font-extrabold">INSIGHT 360</p>
              <p className="text-xs text-slate-500">
                Business Intelligence Platform
              </p>
            </div>
          </div>

          <div className="rounded-2xl border bg-white p-7 shadow-sm">
            <h2 className="text-xl font-bold">Sign in</h2>
            <p className="mt-1 text-sm text-slate-500">
              Use your INSIGHT 360 account.
            </p>

            <form onSubmit={submit} className="mt-6 space-y-4">
              <label className="block text-sm font-semibold text-slate-700">
                Username
                <div className="mt-2 flex items-center gap-2 rounded-xl border px-3 focus-within:border-indigo-500">
                  <User size={16} className="text-slate-400" />
                  <input
                    value={username}
                    onChange={(event) => setUsername(event.target.value)}
                    autoComplete="username"
                    autoFocus
                    required
                    placeholder="admin"
                    className="w-full border-0 bg-transparent py-3 text-sm font-normal outline-none"
                  />
                </div>
              </label>

              <label className="block text-sm font-semibold text-slate-700">
                Password
                <div className="mt-2 flex items-center gap-2 rounded-xl border px-3 focus-within:border-indigo-500">
                  <LockKeyhole size={16} className="text-slate-400" />
                  <input
                    type="password"
                    value={password}
                    onChange={(event) => setPassword(event.target.value)}
                    autoComplete="current-password"
                    required
                    placeholder="••••••••"
                    className="w-full border-0 bg-transparent py-3 text-sm font-normal outline-none"
                  />
                </div>
              </label>

              {error && (
                <div className="flex items-start gap-2 rounded-xl border border-rose-200 bg-rose-50 p-3 text-xs font-semibold text-rose-700">
                  <AlertCircle size={15} className="mt-0.5 shrink-0" />
                  <span>{error}</span>
                </div>
              )}

              <button
                type="submit"
                disabled={submitting}
                className="flex w-full items-center justify-center gap-2 rounded-xl bg-indigo-600 px-4 py-3 text-sm font-bold text-white transition hover:bg-indigo-700 disabled:opacity-60"
              >
                {submitting ? (
                  <Loader2 size={16} className="animate-spin" />
                ) : (
                  <LogIn size={16} />
                )}
                {submitting ? 'Signing in...' : 'Sign in'}
              </button>
            </form>
          </div>

          {/* Demo accounts, so the platform can be shown live */}
          <div className="mt-5 rounded-2xl border border-dashed border-slate-300 bg-white p-4">
            <p className="text-xs font-bold uppercase tracking-wide text-slate-400">
              Demo accounts
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Click one to fill the form. Each role sees a different set of pages.
            </p>

            <div className="mt-3 grid gap-2 sm:grid-cols-2">
              {DEMO_ACCOUNTS.map((account) => (
                <button
                  key={account.username}
                  type="button"
                  onClick={() => fill(account)}
                  className="rounded-xl border bg-slate-50 p-2 text-left text-xs transition hover:border-indigo-400 hover:bg-indigo-50"
                >
                  <span className="block font-bold text-slate-700">
                    {account.role}
                  </span>
                  <span className="block text-slate-500">
                    {account.username} / {account.password}
                  </span>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

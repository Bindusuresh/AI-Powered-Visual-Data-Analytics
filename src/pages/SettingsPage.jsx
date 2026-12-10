import React, { useEffect, useState } from 'react';
import { Loader2, RefreshCw, ShieldCheck, Sliders } from 'lucide-react';

import { useAuth } from '../context/AuthContext';
import { getPlatformStatus } from '../services/configService';

export default function SettingsPage() {
  const { user, role, changeRole, availableRoles } = useAuth();
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = () => {
    setLoading(true);
    setError('');
    getPlatformStatus()
      .then(setStatus)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(load, []);

  return (
    <div className="space-y-5">
      <div className="rounded-2xl border bg-white p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="flex items-center gap-2 text-xl font-bold">
              <Sliders size={19} className="text-indigo-600" /> Settings
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              Signed in as {user?.name || 'Demo User'} · {role}
            </p>
          </div>
          <button
            onClick={load}
            className="inline-flex items-center gap-2 rounded-xl border px-3 py-2 text-xs font-bold text-slate-700"
          >
            <RefreshCw size={14} /> Refresh
          </button>
        </div>

        <label className="mt-5 block max-w-sm text-sm font-semibold">
          Role
          <select
            value={role}
            onChange={(event) => changeRole(event.target.value)}
            className="mt-2 w-full rounded-lg border p-3 font-normal"
          >
            {availableRoles.map((item) => (
              <option key={item}>{item}</option>
            ))}
          </select>
        </label>
        <p className="mt-2 text-xs text-slate-500">
          The role is sent to the API with every request, which enforces the
          permissions below.
        </p>
      </div>

      {loading && (
        <p className="flex items-center gap-2 rounded-2xl border bg-white p-5 text-sm text-slate-500">
          <Loader2 size={16} className="animate-spin" /> Loading configuration
        </p>
      )}

      {error && (
        <p className="rounded-2xl border bg-rose-50 p-4 text-xs font-semibold text-rose-700">
          {error}
        </p>
      )}

      {status && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[
              ['Platform', status.platform.name],
              ['Domains', status.domains.length],
              ['Registered datasets', status.datasets.count],
              ['LLM provider', status.llm.provider],
            ].map(([label, value]) => (
              <div key={label} className="rounded-2xl border bg-white p-4">
                <p className="text-xs text-slate-500">{label}</p>
                <p className="mt-1 text-lg font-bold text-indigo-700">{value}</p>
              </div>
            ))}
          </div>

          <div className="grid gap-5 lg:grid-cols-2">
            <div className="rounded-2xl border bg-white p-6">
              <h3 className="text-sm font-bold">Business domains</h3>
              <ul className="mt-3 space-y-2 text-xs text-slate-600">
                {status.domains.map((domain) => (
                  <li key={domain.domain} className="rounded-lg bg-slate-50 p-3">
                    <p className="font-semibold text-slate-800">
                      {domain.name} ({domain.domain})
                    </p>
                    <p className="mt-1">Required: {domain.required_columns.join(', ')}</p>
                  </li>
                ))}
              </ul>
            </div>

            <div className="rounded-2xl border bg-white p-6">
              <h3 className="text-sm font-bold">AI configuration</h3>
              <dl className="mt-3 space-y-2 text-xs text-slate-600">
                <div className="flex justify-between gap-3">
                  <dt>Model</dt>
                  <dd className="font-semibold text-slate-800">{status.llm.model}</dd>
                </div>
                <div className="flex justify-between gap-3">
                  <dt>Base URL</dt>
                  <dd className="truncate font-semibold text-slate-800">{status.llm.base_url}</dd>
                </div>
                <div className="flex justify-between gap-3">
                  <dt>Key variable</dt>
                  <dd className="font-semibold text-slate-800">{status.llm.api_key_env}</dd>
                </div>
                <div className="flex justify-between gap-3">
                  <dt>Key configured</dt>
                  <dd className={status.llm.configured ? 'font-semibold text-emerald-700' : 'font-semibold text-amber-700'}>
                    {status.llm.configured ? 'yes' : 'no'}
                  </dd>
                </div>
                <div className="flex justify-between gap-3">
                  <dt>Agent tools</dt>
                  <dd className="font-semibold text-slate-800">{status.llm.tools}</dd>
                </div>
                <div className="flex justify-between gap-3">
                  <dt>Anomaly methods</dt>
                  <dd className="font-semibold text-slate-800">
                    {status.anomaly.methods.join(', ')}
                  </dd>
                </div>
                <div className="flex justify-between gap-3">
                  <dt>SHAP</dt>
                  <dd className="font-semibold text-slate-800">
                    {status.anomaly.shap_available ? 'available' : 'not installed'}
                  </dd>
                </div>
              </dl>
            </div>
          </div>

          <div className="rounded-2xl border bg-white p-6">
            <h3 className="flex items-center gap-2 text-sm font-bold">
              <ShieldCheck size={16} className="text-emerald-600" /> Roles and permissions
            </h3>
            <div className="mt-3 overflow-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 text-slate-600">
                  <tr>
                    <th className="px-3 py-2 font-semibold">Role</th>
                    <th className="px-3 py-2 font-semibold">Permissions</th>
                  </tr>
                </thead>
                <tbody>
                  {status.roles.map((entry) => (
                    <tr
                      key={entry.role}
                      className={`border-t ${entry.role === role ? 'bg-indigo-50/60' : ''}`}
                    >
                      <td className="px-3 py-2 font-semibold">{entry.role}</td>
                      <td className="px-3 py-2 text-slate-600">{entry.permissions.join(', ')}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}

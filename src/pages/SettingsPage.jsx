
import React, { useEffect, useState } from 'react';

import {
  Loader2,
  RefreshCw,
  ShieldCheck,
  Sliders,
  Database,
  Bot,
  CheckCircle2,
  AlertCircle,
  KeyRound,
} from 'lucide-react';

import { useAuth } from '../context/AuthContext';
import { getPlatformStatus } from '../services/configService';

function ServiceStatus({ available, label }) {
  return (
    <span className={`inline-flex items-center gap-1 rounded-full px-3 py-1 text-xs font-semibold ${
      available
        ? 'bg-emerald-50 text-emerald-700'
        : 'bg-amber-50 text-amber-700'
    }`}>
      {available
        ? <CheckCircle2 size={13} />
        : <AlertCircle size={13} />
      }
      {label}
    </span>
  );
}

export default function SettingsPage() {
  const { user, role, changePassword } = useAuth();

  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [passwordForm, setPasswordForm] = useState({
    current: '',
    next: '',
    confirm: '',
  });
  const [passwordState, setPasswordState] = useState({
    saving: false,
    message: '',
    error: '',
  });

  const updatePasswordField = (field) => (event) =>
    setPasswordForm((previous) => ({ ...previous, [field]: event.target.value }));

  const submitPassword = async (event) => {
    event.preventDefault();

    if (passwordForm.next !== passwordForm.confirm) {
      setPasswordState({
        saving: false,
        message: '',
        error: 'The new passwords do not match.',
      });
      return;
    }

    setPasswordState({ saving: true, message: '', error: '' });

    try {
      const result = await changePassword(passwordForm.current, passwordForm.next);
      setPasswordForm({ current: '', next: '', confirm: '' });
      setPasswordState({
        saving: false,
        message: result?.detail || 'Password changed.',
        error: '',
      });
    } catch (err) {
      setPasswordState({ saving: false, message: '', error: err.message });
    }
  };

  const load = async () => {
    setLoading(true);
    setError('');

    try {
      const result = await getPlatformStatus();
      setStatus(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const datasets = status?.datasets?.items || [];
  const domains = status?.domains || [];
  const roles = status?.roles || [];
  const llm = status?.llm || {};
  const anomaly = status?.anomaly || {};

  return (
    <div className="space-y-5">

      {/* Page heading and role settings */}

      <div className="rounded-2xl border bg-white p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="flex items-center gap-2 text-xl font-bold">
              <Sliders size={19} className="text-indigo-600" />
              Settings
            </h2>

            <p className="mt-1 text-sm text-slate-500">
              Signed in as {user?.fullName || user?.username || 'Unknown'} · {role}
            </p>
          </div>

          <button
            onClick={load}
            disabled={loading}
            className="inline-flex items-center gap-2 rounded-xl border px-3 py-2 text-xs font-bold text-slate-700 disabled:opacity-50"
          >
            {loading
              ? <Loader2 size={14} className="animate-spin" />
              : <RefreshCw size={14} />
            }
            Refresh
          </button>
        </div>

        <div className="mt-5 max-w-md rounded-xl border bg-slate-50 p-4">
          <p className="flex items-center gap-2 text-sm font-bold">
            <KeyRound size={15} className="text-indigo-600" />
            Change password
          </p>

          <p className="mt-1 text-xs text-slate-500">
            The role comes from your account and cannot be switched here.
            Changing the password signs out your other sessions.
          </p>

          <form onSubmit={submitPassword} className="mt-4 space-y-3">
            {[
              ['current', 'Current password', 'current-password'],
              ['next', 'New password (at least 8 characters)', 'new-password'],
              ['confirm', 'Confirm new password', 'new-password'],
            ].map(([field, label, autoComplete]) => (
              <label
                key={field}
                className="block text-xs font-semibold text-slate-600"
              >
                {label}
                <input
                  type="password"
                  value={passwordForm[field]}
                  onChange={updatePasswordField(field)}
                  autoComplete={autoComplete}
                  required
                  minLength={field === 'current' ? undefined : 8}
                  className="mt-1 w-full rounded-lg border bg-white p-2.5 font-normal"
                />
              </label>
            ))}

            {passwordState.error && (
              <p className="flex items-start gap-1 text-xs font-semibold text-rose-700">
                <AlertCircle size={13} className="mt-0.5 shrink-0" />
                {passwordState.error}
              </p>
            )}

            {passwordState.message && (
              <p className="flex items-start gap-1 text-xs font-semibold text-emerald-700">
                <CheckCircle2 size={13} className="mt-0.5 shrink-0" />
                {passwordState.message}
              </p>
            )}

            <button
              type="submit"
              disabled={passwordState.saving}
              className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-3 py-2 text-xs font-bold text-white disabled:opacity-60"
            >
              {passwordState.saving && <Loader2 size={13} className="animate-spin" />}
              Update password
            </button>
          </form>
        </div>
      </div>

      {loading && (
        <p className="flex items-center gap-2 rounded-2xl border bg-white p-5 text-sm text-slate-500">
          <Loader2 size={16} className="animate-spin" />
          Loading platform configuration...
        </p>
      )}

      {error && (
        <div className="rounded-2xl border border-rose-200 bg-rose-50 p-4">
          <p className="text-xs font-semibold text-rose-700">
            Unable to load platform configuration: {error}
          </p>

          <button
            onClick={load}
            className="mt-3 rounded-lg border border-rose-300 px-3 py-2 text-xs font-bold text-rose-700"
          >
            Retry
          </button>
        </div>
      )}

      {status && !loading && (
        <>

          {/* Platform summary */}

          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[
              ['Platform', status.platform?.name || 'INSIGHT 360'],
              ['Business domains', domains.length],
              ['Registered datasets', status.datasets?.count ?? datasets.length],
              ['LLM provider', llm.provider || 'Not configured'],
            ].map(([label, value]) => (
              <div key={label} className="rounded-2xl border bg-white p-4">
                <p className="text-xs text-slate-500">{label}</p>
                <p className="mt-1 break-words text-lg font-bold text-indigo-700">
                  {value}
                </p>
              </div>
            ))}
          </div>

          {/* Business domains and AI configuration */}

          <div className="grid gap-5 lg:grid-cols-2">

            <div className="rounded-2xl border bg-white p-6">
              <h3 className="text-sm font-bold">Business domains</h3>

              <p className="mt-1 text-xs text-slate-500">
                Supported business categories and their required data fields.
              </p>

              <div className="mt-4 space-y-3">
                {domains.map((domain) => (
                  <div
                    key={domain.domain}
                    className="rounded-xl border bg-slate-50 p-3"
                  >
                    <p className="text-sm font-bold text-slate-800">
                      {domain.name}
                    </p>

                    <p className="mt-1 text-xs text-slate-500">
                      Domain: {domain.domain}
                    </p>

                    <p className="mt-2 text-xs text-slate-600">
                      Required columns:
                    </p>

                    <div className="mt-2 flex flex-wrap gap-1">
                      {(domain.required_columns || []).map((column) => (
                        <span
                          key={column}
                          className="rounded-md bg-white px-2 py-1 text-[10px] text-slate-600"
                        >
                          {column}
                        </span>
                      ))}
                    </div>
                  </div>
                ))}

                {domains.length === 0 && (
                  <p className="text-xs text-slate-500">
                    No business domains registered.
                  </p>
                )}
              </div>
            </div>

            <div className="rounded-2xl border bg-white p-6">
              <h3 className="flex items-center gap-2 text-sm font-bold">
                <Bot size={17} className="text-indigo-600" />
                AI configuration
              </h3>

              <p className="mt-1 text-xs text-slate-500">
                Current AI provider and analytical service availability.
              </p>

              <dl className="mt-4 space-y-3 text-xs">
                {[
                  ['Provider', llm.provider],
                  ['Model', llm.model],
                  ['Base URL', llm.base_url],
                  ['Agent tools', llm.tools],
                  ['Anomaly methods', (anomaly.methods || []).join(', ')],
                ].map(([label, value]) => (
                  <div
                    key={label}
                    className="flex flex-wrap justify-between gap-2 border-b pb-2"
                  >
                    <dt className="text-slate-500">{label}</dt>
                    <dd className="break-all text-right font-semibold text-slate-800">
                      {value ?? 'Not available'}
                    </dd>
                  </div>
                ))}
              </dl>

              <div className="mt-4 flex flex-wrap gap-2">
                <ServiceStatus
                  available={Boolean(llm.configured)}
                  label={llm.configured ? 'AI Agent configured' : 'AI Agent unavailable'}
                />

                <ServiceStatus
                  available={(anomaly.methods || []).length > 0}
                  label="Anomaly detection"
                />

                <ServiceStatus
                  available={Boolean(anomaly.shap_available)}
                  label={anomaly.shap_available ? 'SHAP installed' : 'SHAP unavailable'}
                />
              </div>
            </div>
          </div>

          {/* Dataset registry */}

          <div className="rounded-2xl border bg-white p-6">
            <h3 className="flex items-center gap-2 text-sm font-bold">
              <Database size={17} className="text-indigo-600" />
              Registered datasets
            </h3>

            <p className="mt-1 text-xs text-slate-500">
              Datasets currently registered in the platform.
            </p>

            {datasets.length > 0 ? (
              <div className="mt-4 overflow-auto">
                <table className="w-full min-w-[500px] text-left text-xs">
                  <thead className="bg-slate-50 text-slate-600">
                    <tr>
                      <th className="px-3 py-3 font-semibold">Dataset name</th>
                      <th className="px-3 py-3 font-semibold">Dataset ID</th>
                      <th className="px-3 py-3 font-semibold">Domain</th>
                      <th className="px-3 py-3 font-semibold">Type</th>
                    </tr>
                  </thead>

                  <tbody>
                    {datasets.map((dataset) => (
                      <tr
                        key={dataset.dataset_id}
                        className="border-t"
                      >
                        <td className="px-3 py-3 font-semibold">
                          {dataset.name}
                        </td>

                        <td className="px-3 py-3 text-slate-500">
                          {dataset.dataset_id}
                        </td>

                        <td className="px-3 py-3">
                          {dataset.domain || 'General'}
                        </td>

                        <td className="px-3 py-3">
                          <span className={`rounded-full px-2 py-1 text-[10px] font-semibold ${
                            dataset.is_builtin
                              ? 'bg-indigo-50 text-indigo-700'
                              : 'bg-slate-100 text-slate-600'
                          }`}>
                            {dataset.is_builtin ? 'Built-in' : 'Uploaded'}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p className="mt-4 rounded-xl bg-slate-50 p-4 text-xs text-slate-500">
                No registered datasets are currently available.
              </p>
            )}
          </div>

          {/* Roles and permissions */}

          <div className="rounded-2xl border bg-white p-6">
            <h3 className="flex items-center gap-2 text-sm font-bold">
              <ShieldCheck size={17} className="text-emerald-600" />
              Roles and permissions
            </h3>

            <p className="mt-1 text-xs text-slate-500">
              Permissions associated with each platform role.
              Your active role is highlighted.
            </p>

            <div className="mt-4 overflow-auto">
              <table className="w-full min-w-[450px] text-left text-xs">
                <thead className="bg-slate-50 text-slate-600">
                  <tr>
                    <th className="px-3 py-3 font-semibold">Role</th>
                    <th className="px-3 py-3 font-semibold">Permissions</th>
                  </tr>
                </thead>

                <tbody>
                  {roles.map((entry) => (
                    <tr
                      key={entry.role}
                      className={`border-t ${
                        entry.role === role ? 'bg-indigo-50/60' : ''
                      }`}
                    >
                      <td className="px-3 py-3 font-semibold">
                        {entry.role}
                        {entry.role === role && (
                          <span className="ml-2 text-[10px] text-indigo-600">
                            Active
                          </span>
                        )}
                      </td>

                      <td className="px-3 py-3 text-slate-600">
                        <div className="flex flex-wrap gap-1">
                          {(entry.permissions || []).map((permission) => (
                            <span
                              key={permission}
                              className="rounded-md bg-slate-100 px-2 py-1"
                            >
                              {permission}
                            </span>
                          ))}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>

              {roles.length === 0 && (
                <p className="p-4 text-xs text-slate-500">
                  No role information available.
                </p>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}

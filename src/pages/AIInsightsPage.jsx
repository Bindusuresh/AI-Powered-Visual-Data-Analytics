import React, { useEffect, useState } from 'react';
import { Bot, AlertTriangle, Loader2, Sparkles, Upload } from 'lucide-react';

import {
  askAgent,
  detectAnomalies,
  getAgentStatus,
  getIntelligenceStatus,
} from '../services/intelligenceService';

const methods = [
  { id: 'isolation_forest', label: 'Isolation Forest' },
  { id: 'lof', label: 'Local Outlier Factor' },
];

function StatusPill({ tone = 'slate', children }) {
  const tones = {
    slate: 'bg-slate-100 text-slate-600',
    green: 'bg-emerald-100 text-emerald-700',
    amber: 'bg-amber-100 text-amber-700',
  };
  return (
    <span className={`rounded-full px-3 py-1 text-xs font-semibold ${tones[tone]}`}>
      {children}
    </span>
  );
}

export default function AIInsightsPage() {
  const [agentStatus, setAgentStatus] = useState(null);
  const [intelStatus, setIntelStatus] = useState(null);
  const [statusError, setStatusError] = useState('');

  const [file, setFile] = useState(null);
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState(null);
  const [asking, setAsking] = useState(false);
  const [askError, setAskError] = useState('');

  const [method, setMethod] = useState('isolation_forest');
  const [contamination, setContamination] = useState(0.05);
  const [anomalies, setAnomalies] = useState(null);
  const [detecting, setDetecting] = useState(false);
  const [anomalyError, setAnomalyError] = useState('');

  useEffect(() => {
    let active = true;
    Promise.all([getAgentStatus(), getIntelligenceStatus()])
      .then(([agent, intel]) => {
        if (!active) return;
        setAgentStatus(agent);
        setIntelStatus(intel);
      })
      .catch((error) => {
        if (active) setStatusError(error.message);
      });
    return () => {
      active = false;
    };
  }, []);

  const handleAsk = async (event) => {
    event.preventDefault();
    if (!file || !question.trim()) return;
    setAsking(true);
    setAskError('');
    setAnswer(null);
    try {
      setAnswer(await askAgent(file, question.trim()));
    } catch (error) {
      setAskError(error.message);
    } finally {
      setAsking(false);
    }
  };

  const handleDetect = async (event) => {
    event.preventDefault();
    if (!file) return;
    setDetecting(true);
    setAnomalyError('');
    setAnomalies(null);
    try {
      setAnomalies(await detectAnomalies(file, { method, contamination }));
    } catch (error) {
      setAnomalyError(error.message);
    } finally {
      setDetecting(false);
    }
  };

  return (
    <div className="space-y-5">
      <div className="rounded-2xl border bg-white p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold">AI Insights</h2>
            <p className="mt-1 text-sm text-slate-500">
              Ask the agent about a dataset and flag unusual records.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            {agentStatus && (
              <StatusPill tone={agentStatus.configured ? 'green' : 'amber'}>
                {agentStatus.provider} · {agentStatus.model}
                {agentStatus.configured ? '' : ' (no API key)'}
              </StatusPill>
            )}
            {intelStatus && (
              <StatusPill tone="slate">
                SHAP {intelStatus.shap_available ? 'available' : 'not installed'}
              </StatusPill>
            )}
          </div>
        </div>
        {statusError && (
          <p className="mt-3 rounded-lg bg-rose-50 px-3 py-2 text-xs font-semibold text-rose-700">
            {statusError}
          </p>
        )}

        <label className="mt-5 flex cursor-pointer items-center gap-3 rounded-xl border border-dashed p-4 text-sm text-slate-600">
          <Upload size={18} className="text-indigo-500" />
          <span className="font-semibold">
            {file ? file.name : 'Choose a CSV or Excel dataset'}
          </span>
          <input
            type="file"
            accept=".csv,.xlsx,.xls"
            className="hidden"
            onChange={(event) => {
              setFile(event.target.files?.[0] || null);
              setAnswer(null);
              setAnomalies(null);
            }}
          />
        </label>
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <form onSubmit={handleAsk} className="rounded-2xl border bg-white p-6">
          <h3 className="flex items-center gap-2 text-sm font-bold">
            <Bot size={17} className="text-indigo-600" /> Ask the agent
          </h3>
          <textarea
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            rows={3}
            placeholder="Which region had the highest sales last quarter?"
            className="mt-3 w-full rounded-xl border p-3 text-sm"
          />
          <button
            type="submit"
            disabled={!file || !question.trim() || asking}
            className="mt-3 inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-bold text-white disabled:opacity-50"
          >
            {asking && <Loader2 size={15} className="animate-spin" />}
            {asking ? 'Thinking' : 'Ask'}
          </button>

          {askError && (
            <p className="mt-3 rounded-lg bg-rose-50 px-3 py-2 text-xs font-semibold text-rose-700">
              {askError}
            </p>
          )}

          {answer && (
            <div className="mt-4 space-y-3">
              <p className="whitespace-pre-wrap rounded-xl bg-slate-50 p-3 text-sm">
                {answer.answer}
              </p>
              {answer.steps?.length > 0 && (
                <div className="text-xs text-slate-500">
                  <p className="font-semibold uppercase">Tool calls</p>
                  <ul className="mt-1 space-y-1">
                    {answer.steps.map((step, index) => (
                      <li key={index}>
                        {step.tool || step.name || step.action || 'step'}
                        {step.arguments ? ` ${JSON.stringify(step.arguments)}` : ''}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </form>

        <form onSubmit={handleDetect} className="rounded-2xl border bg-white p-6">
          <h3 className="flex items-center gap-2 text-sm font-bold">
            <AlertTriangle size={17} className="text-amber-600" /> Anomaly detection
          </h3>
          <div className="mt-3 grid gap-3 sm:grid-cols-2">
            <label className="text-xs font-semibold text-slate-600">
              Method
              <select
                value={method}
                onChange={(event) => setMethod(event.target.value)}
                className="mt-1 w-full rounded-lg border p-2 text-sm font-normal"
              >
                {methods.map((item) => (
                  <option key={item.id} value={item.id}>
                    {item.label}
                  </option>
                ))}
              </select>
            </label>
            <label className="text-xs font-semibold text-slate-600">
              Expected anomaly share
              <input
                type="number"
                min="0.01"
                max="0.5"
                step="0.01"
                value={contamination}
                onChange={(event) => setContamination(Number(event.target.value))}
                className="mt-1 w-full rounded-lg border p-2 text-sm font-normal"
              />
            </label>
          </div>
          <button
            type="submit"
            disabled={!file || detecting}
            className="mt-3 inline-flex items-center gap-2 rounded-xl bg-amber-600 px-4 py-2 text-sm font-bold text-white disabled:opacity-50"
          >
            {detecting && <Loader2 size={15} className="animate-spin" />}
            {detecting ? 'Scanning' : 'Detect anomalies'}
          </button>

          {anomalyError && (
            <p className="mt-3 rounded-lg bg-rose-50 px-3 py-2 text-xs font-semibold text-rose-700">
              {anomalyError}
            </p>
          )}

          {anomalies && (
            <div className="mt-4 space-y-3 text-sm">
              <p className="text-xs font-semibold uppercase text-slate-500">
                {anomalies.flagged_count ?? anomalies.records?.length ?? 0} flagged of{' '}
                {anomalies.rows ?? 'the'} rows
              </p>
              <div className="max-h-64 overflow-auto rounded-xl border">
                <table className="w-full text-left text-xs">
                  <thead className="bg-slate-50">
                    <tr>
                      {(anomalies.columns || []).map((column) => (
                        <th key={column} className="px-2 py-1 font-semibold">
                          {column}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {(anomalies.records || []).slice(0, 20).map((record, index) => (
                      <tr key={index} className="border-t">
                        {(anomalies.columns || []).map((column) => (
                          <td key={column} className="px-2 py-1">
                            {String(record[column] ?? '')}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <p className="flex items-center gap-2 text-xs text-slate-500">
                <Sparkles size={13} /> {anomalies.summary || anomalies.method}
              </p>
            </div>
          )}
        </form>
      </div>
    </div>
  );
}

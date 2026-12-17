
import React, { useEffect, useState } from 'react';
import {
  Bot,
  AlertTriangle,
  Loader2,
  Sparkles,
  Upload,
  Brain,
  BarChart3,
  Lightbulb,
} from 'lucide-react';

import {
  askAgent,
  detectAnomalies,
  getAgentStatus,
  getIntelligenceStatus,
  explainGlobal,
  explainPrediction,
} from '../services/intelligenceService';

import { getModels } from '../services/mlService';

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

function ErrorMessage({ children }) {
  return (
    <p className="mt-3 rounded-lg bg-rose-50 px-3 py-2 text-xs font-semibold text-rose-700">
      {children}
    </p>
  );
}

export default function AIInsightsPage() {
  const [agentStatus, setAgentStatus] = useState(null);
  const [intelStatus, setIntelStatus] = useState(null);
  const [statusError, setStatusError] = useState('');

  const [file, setFile] = useState(null);

  // AI Agent
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState(null);
  const [asking, setAsking] = useState(false);
  const [askError, setAskError] = useState('');

  // Anomaly detection
  const [method, setMethod] = useState('isolation_forest');
  const [contamination, setContamination] = useState(0.05);
  const [anomalies, setAnomalies] = useState(null);
  const [detecting, setDetecting] = useState(false);
  const [anomalyError, setAnomalyError] = useState('');

  // Explainable AI
  const [models, setModels] = useState([]);
  const [selectedModel, setSelectedModel] = useState('');
  const [modelError, setModelError] = useState('');

  const [globalResult, setGlobalResult] = useState(null);
  const [globalLoading, setGlobalLoading] = useState(false);
  const [globalError, setGlobalError] = useState('');

  const [record, setRecord] = useState({});
  const [predictionResult, setPredictionResult] = useState(null);
  const [predictionLoading, setPredictionLoading] = useState(false);
  const [predictionError, setPredictionError] = useState('');

  const activeModel = models.find(
    (model) => model.model_id === selectedModel
  );

  useEffect(() => {
    let active = true;

    Promise.all([
      getAgentStatus(),
      getIntelligenceStatus(),
      getModels(),
    ])
      .then(([agent, intel, modelList]) => {
        if (!active) return;

        setAgentStatus(agent);
        setIntelStatus(intel);

        const available = Array.isArray(modelList) ? modelList : [];
        setModels(available);

        if (available.length > 0) {
          setSelectedModel(available[0].model_id);
        }
      })
      .catch((error) => {
        if (active) setStatusError(error.message);
      });

    return () => {
      active = false;
    };
  }, []);

  // Clear old explanations when the selected model changes.
  useEffect(() => {
    setGlobalResult(null);
    setGlobalError('');
    setPredictionResult(null);
    setPredictionError('');
    setRecord({});
  }, [selectedModel]);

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
      setAnomalies(
        await detectAnomalies(file, { method, contamination })
      );
    } catch (error) {
      setAnomalyError(error.message);
    } finally {
      setDetecting(false);
    }
  };

  const handleGlobalExplanation = async () => {
    if (!selectedModel) return;

    setGlobalLoading(true);
    setGlobalError('');
    setGlobalResult(null);

    try {
      const result = await explainGlobal(selectedModel, file);
      setGlobalResult(result);
    } catch (error) {
      setGlobalError(error.message);
    } finally {
      setGlobalLoading(false);
    }
  };

  const handlePredictionExplanation = async (event) => {
    event.preventDefault();

    if (!activeModel) return;

    const missing = (activeModel.features || []).filter(
      (feature) =>
        record[feature] === undefined ||
        String(record[feature]).trim() === ''
    );

    if (missing.length > 0) {
      setPredictionError(
        `Please enter values for: ${missing.join(', ')}`
      );
      return;
    }

    const parsedRecord = {};

    for (const feature of activeModel.features || []) {
      const value = record[feature];
      const numericValue = Number(value);

      parsedRecord[feature] =
        String(value).trim() !== '' &&
        Number.isFinite(numericValue)
          ? numericValue
          : value;
    }

    setPredictionLoading(true);
    setPredictionError('');
    setPredictionResult(null);

    try {
      const result = await explainPrediction(
        selectedModel,
        parsedRecord
      );

      setPredictionResult(result);
    } catch (error) {
      setPredictionError(error.message);
    } finally {
      setPredictionLoading(false);
    }
  };

  return (
    <div className="space-y-5">

      {/* Header and dataset upload */}

      <div className="rounded-2xl border bg-white p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold">AI Insights</h2>
            <p className="mt-1 text-sm text-slate-500">
              Explore business data using AI, anomaly detection
              and explainable machine learning.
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
              <StatusPill tone={intelStatus.shap_available ? 'green' : 'amber'}>
                SHAP {intelStatus.shap_available ? 'available' : 'fallback mode'}
              </StatusPill>
            )}
          </div>
        </div>

        {statusError && <ErrorMessage>{statusError}</ErrorMessage>}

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
              setGlobalResult(null);
              setPredictionResult(null);
            }}
          />
        </label>

        <p className="mt-2 text-xs text-slate-400">
          Upload a dataset to use the AI Agent and anomaly detection.
          Global explanations can also use the selected model's default data.
        </p>
      </div>

      {/* AI Agent and Anomaly Detection */}

      <div className="grid gap-5 lg:grid-cols-2">

        <form onSubmit={handleAsk} className="rounded-2xl border bg-white p-6">
          <h3 className="flex items-center gap-2 text-sm font-bold">
            <Bot size={17} className="text-indigo-600" />
            Ask the agent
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

          {askError && <ErrorMessage>{askError}</ErrorMessage>}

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
                        {step.arguments
                          ? ` ${JSON.stringify(step.arguments)}`
                          : ''}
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
            <AlertTriangle size={17} className="text-amber-600" />
            Anomaly detection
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
                onChange={(event) =>
                  setContamination(Number(event.target.value))
                }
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

          {anomalyError && <ErrorMessage>{anomalyError}</ErrorMessage>}

          {anomalies && (
            <div className="mt-4 space-y-3 text-sm">
              <p className="text-xs font-semibold uppercase text-slate-500">
                {anomalies.flagged_count ?? anomalies.records?.length ?? 0}
                {' '}flagged of {anomalies.rows ?? 'the'} rows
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
                           {String(record.values?.[column] ?? '')}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <p className="flex items-center gap-2 text-xs text-slate-500">
                <Sparkles size={13} />
                {anomalies.summary || anomalies.method}
              </p>
            </div>
          )}
        </form>
      </div>

      {/* Explainable AI / SHAP */}

      <div className="rounded-2xl border bg-white p-6 space-y-5">

        <div>
          <h3 className="flex items-center gap-2 text-lg font-bold">
            <Brain size={20} className="text-indigo-600" />
            Explainable AI
          </h3>
          <p className="mt-1 text-sm text-slate-500">
            Understand how trained machine learning models
            make predictions using feature attribution.
          </p>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-600">
            Select trained model
          </label>

          <select
            value={selectedModel}
            onChange={(event) => setSelectedModel(event.target.value)}
            className="mt-2 w-full max-w-lg rounded-lg border p-3 text-sm"
          >
            <option value="">Select a model</option>

            {models.map((model) => (
              <option key={model.model_id} value={model.model_id}>
                {model.best_model || model.model_id} · {model.task}
              </option>
            ))}
          </select>

          {models.length === 0 && (
            <p className="mt-2 text-xs text-amber-700">
              No saved models found. Train a model in the Machine Learning page first.
            </p>
          )}

          {modelError && <ErrorMessage>{modelError}</ErrorMessage>}

          {activeModel && (
            <p className="mt-2 text-xs text-slate-500">
              Model: {activeModel.model_id} ·
              Features: {(activeModel.features || []).join(', ')}
            </p>
          )}
        </div>

        <div className="grid gap-5 lg:grid-cols-2">

          {/* Global importance */}

          <div className="rounded-xl border p-5">
            <h4 className="flex items-center gap-2 font-bold text-sm">
              <BarChart3 size={17} className="text-indigo-600" />
              Global feature importance
            </h4>

            <p className="mt-2 text-xs text-slate-500">
              Shows which input features influence the model most overall.
            </p>

            <button
              type="button"
              onClick={handleGlobalExplanation}
              disabled={!selectedModel || globalLoading}
              className="mt-4 inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-bold text-white disabled:opacity-50"
            >
              {globalLoading && <Loader2 size={15} className="animate-spin" />}
              {globalLoading ? 'Generating' : 'Generate explanation'}
            </button>

            {globalError && <ErrorMessage>{globalError}</ErrorMessage>}

            {globalResult && (
              <div className="mt-5 space-y-4">
                <StatusPill tone="green">
                  Method: {globalResult.method}
                </StatusPill>

                <p className="rounded-lg bg-indigo-50 p-3 text-xs text-indigo-800">
                  {globalResult.explanation}
                </p>

                {(globalResult.features || []).map((item) => (
                  <div key={item.feature}>
                    <div className="mb-1 flex justify-between gap-2 text-xs">
                      <span className="font-semibold">{item.feature}</span>
                      <span className="text-slate-500">
                        {(item.share * 100).toFixed(1)}%
                      </span>
                    </div>

                    <div className="h-2 overflow-hidden rounded-full bg-slate-100">
                      <div
                        className="h-full rounded-full bg-indigo-500"
                        style={{
                          width: `${Math.min(100, item.share * 100)}%`,
                        }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Individual explanation */}

          <div className="rounded-xl border p-5">
            <h4 className="flex items-center gap-2 font-bold text-sm">
              <Lightbulb size={17} className="text-amber-600" />
              Individual prediction explanation
            </h4>

            <p className="mt-2 text-xs text-slate-500">
              Enter values for the selected model's features to
              understand one prediction.
            </p>

            {activeModel && (
              <form onSubmit={handlePredictionExplanation} className="mt-4 space-y-3">

                {(activeModel.features || []).map((feature) => (
                  <label key={feature} className="block text-xs font-semibold text-slate-600">
                    {feature}

                    <input
                      type="text"
                      value={record[feature] ?? ''}
                      onChange={(event) =>
                        setRecord((previous) => ({
                          ...previous,
                          [feature]: event.target.value,
                        }))
                      }
                      placeholder={`Enter ${feature}`}
                      className="mt-1 w-full rounded-lg border p-2 text-sm font-normal"
                    />
                  </label>
                ))}

                <button
                  type="submit"
                  disabled={predictionLoading}
                  className="inline-flex items-center gap-2 rounded-xl bg-amber-600 px-4 py-2 text-sm font-bold text-white disabled:opacity-50"
                >
                  {predictionLoading && (
                    <Loader2 size={15} className="animate-spin" />
                  )}
                  {predictionLoading ? 'Explaining' : 'Explain prediction'}
                </button>
              </form>
            )}

            {!activeModel && (
              <p className="mt-4 text-xs text-slate-500">
                Select a trained model to enter prediction values.
              </p>
            )}

            {predictionError && <ErrorMessage>{predictionError}</ErrorMessage>}

            {predictionResult && (
              <div className="mt-5 space-y-3">
                <div className="rounded-xl bg-amber-50 p-4">
                  <p className="text-xs text-amber-700">Predicted result</p>
                  <p className="mt-1 text-xl font-bold text-amber-900">
                    {String(predictionResult.prediction)}
                  </p>

                  {predictionResult.probability !== null &&
                    predictionResult.probability !== undefined && (
                      <p className="mt-1 text-xs text-amber-700">
                        Probability: {(predictionResult.probability * 100).toFixed(2)}%
                      </p>
                    )}
                </div>

                <StatusPill tone="green">
                  Method: {predictionResult.method}
                </StatusPill>

                <p className="rounded-lg bg-slate-50 p-3 text-xs text-slate-700">
                  {predictionResult.explanation}
                </p>

                <div className="space-y-2">
                  <p className="text-xs font-bold uppercase text-slate-500">
                    Feature contributions
                  </p>

                  {(predictionResult.contributions || []).map((item, index) => (
                    <div
                      key={`${item.feature}-${index}`}
                      className="flex items-center justify-between gap-3 rounded-lg border p-3 text-xs"
                    >
                      <span className="font-semibold">{item.feature}</span>

                      <span className={
                        item.direction === 'up'
                          ? 'font-bold text-emerald-700'
                          : 'font-bold text-rose-700'
                      }>
                        {item.direction === 'up' ? '+' : '-'}
                        {Math.abs(item.contribution)}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

import React, { useState } from 'react';
import { billingCounters } from '../data/sampleData';
import {
  Users,
  Clock,
  Sparkles,
  Zap,
  CheckCircle2,
  AlertTriangle,
  AlertCircle,
  ArrowRight,
  ShieldCheck,
  UserCheck
} from 'lucide-react';

export default function QueueMonitoring({ onSelectTab }) {
  const [filter, setFilter] = useState('all'); // 'all' | 'low' | 'moderate' | 'crowded'
  const [counters, setCounters] = useState(billingCounters);
  const [toastMessage, setToastMessage] = useState(null);

  // Filter counters based on user selection
  const filteredCounters = counters.filter((c) => {
    if (filter === 'all') return true;
    return c.status === filter;
  });

  const leastCrowded = counters.find((c) => c.isRecommended) || counters[0];

  const handleAction = (msg) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 3500);
  };

  const getStatusStyle = (status) => {
    switch (status) {
      case 'low':
        return {
          badge: 'bg-emerald-100 text-emerald-800 border-emerald-300 ring-emerald-500/20',
          dot: 'bg-emerald-500',
          border: 'border-emerald-200 hover:border-emerald-400',
          avatarBg: 'bg-emerald-50 text-emerald-600',
          text: 'text-emerald-700'
        };
      case 'moderate':
        return {
          badge: 'bg-amber-100 text-amber-800 border-amber-300 ring-amber-500/20',
          dot: 'bg-amber-500',
          border: 'border-amber-200 hover:border-amber-400',
          avatarBg: 'bg-amber-50 text-amber-600',
          text: 'text-amber-700'
        };
      case 'crowded':
        return {
          badge: 'bg-rose-100 text-rose-800 border-rose-300 ring-rose-500/20',
          dot: 'bg-rose-500 animate-pulse',
          border: 'border-rose-200 hover:border-rose-400',
          avatarBg: 'bg-rose-50 text-rose-600',
          text: 'text-rose-700'
        };
      default:
        return {
          badge: 'bg-slate-100 text-slate-800 border-slate-300',
          dot: 'bg-slate-500',
          border: 'border-slate-200',
          avatarBg: 'bg-slate-100 text-slate-600',
          text: 'text-slate-700'
        };
    }
  };

  return (
    <div className="rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-6 shadow-sm">
      {/* Toast Feedback */}
      {toastMessage && (
        <div className="fixed bottom-6 right-6 z-50 flex items-center gap-2 rounded-xl bg-slate-900 px-4 py-3 text-xs font-bold text-white shadow-2xl animate-bounce">
          <Sparkles className="h-4 w-4 text-emerald-400" />
          <span>{toastMessage}</span>
        </div>
      )}

      {/* Section Header */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between pb-4 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-amber-50 text-amber-600">
              <Users className="h-4 w-4" />
            </div>
            <h2 className="text-lg font-extrabold text-slate-900 tracking-tight">
              Smart Queue Monitoring
            </h2>
            <span className="rounded-full bg-amber-100 px-2 py-0.5 text-[10px] font-extrabold text-amber-800">
              Real-Time AI
            </span>
          </div>
          <p className="mt-1 text-xs text-slate-500 font-medium">
            Automated customer density detection with load balancing across all 8 counters
          </p>
        </div>

        {/* Filter Pills */}
        <div className="flex flex-wrap items-center gap-1.5 text-xs font-bold">
          <button
            onClick={() => setFilter('all')}
            className={`rounded-lg px-2.5 py-1 transition ${
              filter === 'all'
                ? 'bg-slate-900 text-white shadow-xs'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
            }`}
          >
            All (8)
          </button>
          <button
            onClick={() => setFilter('low')}
            className={`flex items-center gap-1.5 rounded-lg px-2.5 py-1 transition ${
              filter === 'low'
                ? 'bg-emerald-600 text-white shadow-xs'
                : 'bg-emerald-50 text-emerald-700 hover:bg-emerald-100'
            }`}
          >
            <span className="h-2 w-2 rounded-full bg-emerald-500" />
            Low (3)
          </button>
          <button
            onClick={() => setFilter('moderate')}
            className={`flex items-center gap-1.5 rounded-lg px-2.5 py-1 transition ${
              filter === 'moderate'
                ? 'bg-amber-600 text-white shadow-xs'
                : 'bg-amber-50 text-amber-700 hover:bg-amber-100'
            }`}
          >
            <span className="h-2 w-2 rounded-full bg-amber-500" />
            Moderate (3)
          </button>
          <button
            onClick={() => setFilter('crowded')}
            className={`flex items-center gap-1.5 rounded-lg px-2.5 py-1 transition ${
              filter === 'crowded'
                ? 'bg-rose-600 text-white shadow-xs'
                : 'bg-rose-50 text-rose-700 hover:bg-rose-100'
            }`}
          >
            <span className="h-2 w-2 rounded-full bg-rose-500" />
            Crowded (2)
          </button>
        </div>
      </div>

      {/* AI Recommendation Banner for Least Crowded Counter */}
      <div className="my-5 rounded-2xl bg-gradient-to-r from-emerald-600 via-teal-600 to-cyan-700 p-4 sm:p-5 text-white shadow-md shadow-emerald-600/20 relative overflow-hidden">
        {/* Glow backdrop */}
        <div className="absolute -top-10 -right-10 h-32 w-32 rounded-full bg-white/10 blur-xl pointer-events-none" />

        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 relative z-10">
          <div className="flex items-start gap-3.5">
            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-white/20 backdrop-blur-md ring-1 ring-white/30 shadow-inner">
              <Sparkles className="h-6 w-6 text-emerald-200" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="rounded-md bg-white/25 px-2 py-0.5 text-[10px] font-black uppercase tracking-wider text-white">
                  Smart AI Recommendation
                </span>
                <span className="text-[11px] font-bold text-emerald-100">
                  Updated seconds ago
                </span>
              </div>
              <h3 className="mt-1 text-sm sm:text-base font-extrabold text-white">
                Direct incoming shoppers to {leastCrowded.name}
              </h3>
              <p className="mt-0.5 text-xs text-emerald-100/90 leading-relaxed max-w-xl">
                Least crowded counter with only{' '}
                <strong className="text-white font-black">{leastCrowded.queueLength} customer in line</strong>{' '}
                (~{leastCrowded.waitTime} wait). Counter 04 is currently crowded (8 in line).
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 w-full sm:w-auto">
            <button
              onClick={() =>
                handleAction('✅ Auto-redirect signage activated! Shoppers guided to Counter 05.')
              }
              className="flex-1 sm:flex-none rounded-xl bg-white px-4 py-2.5 text-xs font-black text-emerald-800 shadow-md hover:bg-emerald-50 transition active:scale-95"
            >
              Direct Shoppers Here
            </button>
            <button
              onClick={() =>
                handleAction('⚡ Standby Counter 09 alerted and prepared for opening.')
              }
              className="rounded-xl bg-white/15 hover:bg-white/25 border border-white/20 px-3 py-2.5 text-xs font-bold text-white transition"
              title="Open Standby Counter 09"
            >
              + Open C-09
            </button>
          </div>
        </div>
      </div>

      {/* Counters Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {filteredCounters.map((counter) => {
          const style = getStatusStyle(counter.status);

          return (
            <div
              key={counter.id}
              className={`group relative rounded-2xl border ${style.border} bg-white p-4 shadow-xs transition-all duration-200 hover:-translate-y-1 hover:shadow-md`}
            >
              {/* Recommended Top Badge */}
              {counter.isRecommended && (
                <div className="absolute -top-2.5 right-3 rounded-full bg-gradient-to-r from-emerald-600 to-teal-500 px-2 py-0.5 text-[9px] font-black text-white shadow-sm flex items-center gap-1">
                  <Sparkles className="h-2.5 w-2.5" />
                  LEAST CROWDED
                </div>
              )}

              {/* Counter Header */}
              <div className="flex items-start justify-between">
                <div>
                  <span className="text-[10px] font-extrabold uppercase tracking-wider text-slate-400">
                    {counter.id}
                  </span>
                  <h4 className="text-sm font-extrabold text-slate-900 group-hover:text-blue-600 transition-colors">
                    {counter.name}
                  </h4>
                </div>

                <span
                  className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[10px] font-bold ${style.badge}`}
                >
                  <span className={`h-1.5 w-1.5 rounded-full ${style.dot}`} />
                  {counter.status === 'low'
                    ? 'Low'
                    : counter.status === 'moderate'
                    ? 'Moderate'
                    : 'Crowded'}
                </span>
              </div>

              {/* Cashier Info */}
              <p className="mt-1 text-xs text-slate-500 font-medium flex items-center gap-1">
                <UserCheck className="h-3 w-3 text-slate-400" />
                {counter.operator}
              </p>

              {/* Queue Avatars Representation */}
              <div className="mt-3 rounded-xl bg-slate-50 p-2.5 border border-slate-100">
                <div className="flex items-center justify-between text-xs mb-1.5">
                  <span className="font-bold text-slate-700">Shoppers in Queue:</span>
                  <span className={`font-black ${style.text}`}>
                    {counter.queueLength} waiting
                  </span>
                </div>

                {/* Queue dots / avatars */}
                <div className="flex items-center gap-1 overflow-x-auto py-0.5">
                  {Array.from({ length: counter.queueLength }).map((_, idx) => (
                    <div
                      key={idx}
                      className={`h-5 w-5 rounded-md flex items-center justify-center text-[10px] font-bold ${
                        counter.status === 'low'
                          ? 'bg-emerald-500 text-white'
                          : counter.status === 'moderate'
                          ? 'bg-amber-500 text-white'
                          : 'bg-rose-500 text-white'
                      }`}
                    >
                      👤
                    </div>
                  ))}
                  {counter.queueLength === 0 && (
                    <span className="text-[11px] text-slate-400 font-medium">No queue</span>
                  )}
                </div>
              </div>

              {/* Metrics footer */}
              <div className="mt-3 pt-2.5 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-500 font-medium">
                <span className="flex items-center gap-1">
                  <Clock className="h-3 w-3 text-slate-400" />
                  ~{counter.waitTime} wait
                </span>
                <span className="font-semibold text-slate-700">{counter.speed}</span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}


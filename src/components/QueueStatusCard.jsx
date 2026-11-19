import React from 'react';
import { activeCountersList } from '../data/sampleData';
import { Users, Clock, ArrowRight, CheckCircle2, AlertTriangle } from 'lucide-react';

export default function QueueStatusCard({ onNavigateQueue }) {
  return (
    <div className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-sm">
      <div className="flex items-center justify-between pb-4 border-b border-slate-100">
        <div>
          <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
            <Users className="h-5 w-5 text-emerald-600" />
            Active Billing Counters
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Real-time queue depth & cashier performance
          </p>
        </div>
        <button
          onClick={onNavigateQueue}
          className="inline-flex items-center gap-1 text-xs font-bold text-emerald-600 hover:text-emerald-700 hover:underline"
        >
          View all 10
          <ArrowRight className="h-3.5 w-3.5" />
        </button>
      </div>

      <div className="mt-4 space-y-3">
        {activeCountersList.slice(0, 4).map((counter) => {
          const isCongested = counter.status === 'Congested';
          const isBusy = counter.status === 'Busy';

          return (
            <div
              key={counter.id}
              className="flex items-center justify-between p-3 rounded-xl bg-slate-50 hover:bg-slate-100/80 transition border border-slate-100"
            >
              <div className="flex items-center gap-3">
                <div
                  className={`h-9 w-9 rounded-lg flex items-center justify-center font-bold text-xs ${
                    isCongested
                      ? 'bg-rose-100 text-rose-700'
                      : isBusy
                      ? 'bg-amber-100 text-amber-700'
                      : 'bg-emerald-100 text-emerald-700'
                  }`}
                >
                  {counter.id}
                </div>
                <div>
                  <p className="text-xs font-bold text-slate-800">{counter.name}</p>
                  <p className="text-[11px] text-slate-500">{counter.operator}</p>
                </div>
              </div>

              <div className="flex items-center gap-4 text-right">
                <div>
                  <span className="text-xs font-extrabold text-slate-800">
                    {counter.queueLength} in line
                  </span>
                  <div className="flex items-center gap-1 text-[11px] text-slate-400 justify-end">
                    <Clock className="h-3 w-3" />
                    <span>{counter.waitTime} wait</span>
                  </div>
                </div>

                <span
                  className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-bold ${
                    isCongested
                      ? 'bg-rose-100 text-rose-700'
                      : isBusy
                      ? 'bg-amber-100 text-amber-700'
                      : 'bg-emerald-100 text-emerald-700'
                  }`}
                >
                  {isCongested ? (
                    <AlertTriangle className="h-2.5 w-2.5" />
                  ) : (
                    <CheckCircle2 className="h-2.5 w-2.5" />
                  )}
                  {counter.status}
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}


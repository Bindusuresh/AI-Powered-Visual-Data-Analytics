import React, { useState } from 'react';
import { initialNotifications } from '../data/sampleData';
import { Camera, Sparkles, ChevronRight, Zap, ShieldAlert, X } from 'lucide-react';

export default function AiAlertsBanner() {
  const [closed, setClosed] = useState(false);
  const [activeAlert, setActiveAlert] = useState(0);

  if (closed) return null;

  return (
    <div className="relative overflow-hidden rounded-2xl border border-indigo-200/80 bg-gradient-to-r from-blue-900 via-indigo-900 to-slate-900 p-4 sm:p-5 text-white shadow-lg shadow-indigo-950/20">
      {/* Decorative gradient glow orbs */}
      <div className="pointer-events-none absolute -right-10 -top-10 h-32 w-32 rounded-full bg-blue-500/20 blur-2xl" />
      <div className="pointer-events-none absolute left-1/3 -bottom-10 h-28 w-28 rounded-full bg-purple-500/20 blur-xl" />

      <div className="relative z-10 flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
        <div className="flex items-start gap-3.5">
          <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-tr from-blue-500 via-indigo-500 to-purple-600 text-white shadow-md ring-2 ring-white/20">
            <Sparkles className="h-5 w-5" />
          </div>

          <div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded-full bg-blue-500/30 border border-blue-400/40 px-2.5 py-0.5 text-[10px] font-black uppercase tracking-wider text-blue-200">
                Live AI Vision Feeds
              </span>
              <span className="flex items-center gap-1 text-[11px] font-bold text-emerald-400">
                <span className="h-2 w-2 rounded-full bg-emerald-400 animate-pulse" />
                Autonomous Queue Detection
              </span>
            </div>

            <h3 className="mt-1 text-sm sm:text-base font-extrabold text-white">
              AI Surveillance flagged queue surge at Counter 04 & shelf restock in Aisle 3
            </h3>
            <p className="mt-0.5 text-xs text-slate-300 max-w-2xl leading-relaxed">
              Optical sensors detect 8 shoppers at Counter 04. Automated recommendation routed new customers to Counter 05 (1 in line).
            </p>
          </div>
        </div>

        {/* Right Action buttons */}
        <div className="flex items-center gap-2.5 self-end lg:self-center">
          <button
            onClick={() => alert("Simulating automated cashier dispatch for Counter 04 queue balance.")}
            className="rounded-xl bg-gradient-to-r from-blue-500 to-indigo-600 px-4 py-2 text-xs font-bold text-white shadow-md hover:from-blue-600 hover:to-indigo-700 transition active:scale-95"
          >
            Auto-Balance Queue
          </button>
          <button
            onClick={() => setClosed(true)}
            className="rounded-xl bg-white/10 hover:bg-white/20 p-2 text-slate-300 hover:text-white transition"
            title="Dismiss banner"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );
}

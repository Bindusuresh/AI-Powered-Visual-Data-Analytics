import React, { useState } from 'react';
import { summaryMetrics } from '../data/sampleData';
import SummaryCard from './SummaryCard';
import SalesChart from './SalesChart';
import ProductPerformanceChart from './ProductPerformanceChart';
import QueueMonitoring from './QueueMonitoring';
import RecentActivity from './RecentActivity';
import CategoryDistribution from './CategoryDistribution';
import AiAlertsBanner from './AiAlertsBanner';
import { Download, RefreshCw, Sparkles, Store, CheckCircle } from 'lucide-react';

export default function DashboardHome({ onNavigateTab }) {
  const [syncNotice, setSyncNotice] = useState(null);

  const handleSync = () => {
    setSyncNotice('🔄 Real-time data synchronized across all 18 cameras and 10 POS lanes.');
    setTimeout(() => setSyncNotice(null), 3500);
  };

  const handleExport = () => {
    setSyncNotice('📊 Generating comprehensive Supermarket Operations Report (PDF/Excel)...');
    setTimeout(() => setSyncNotice(null), 3500);
  };

  return (
    <div className="space-y-6">
      {/* Toast Notice */}
      {syncNotice && (
        <div className="fixed top-24 left-1/2 -translate-x-1/2 z-50 flex items-center gap-2 rounded-2xl bg-slate-900 px-5 py-3 text-xs font-bold text-white shadow-2xl animate-fade-in border border-indigo-500/30">
          <Sparkles className="h-4 w-4 text-emerald-400" />
          <span>{syncNotice}</span>
        </div>
      )}

      {/* Top Welcome Banner with Deep Navy / Vibrant Accents */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-slate-900 via-indigo-950 to-slate-900 p-6 sm:p-8 text-white shadow-xl shadow-slate-900/10 border border-indigo-500/20">
        {/* Glow orbs */}
        <div className="pointer-events-none absolute -right-12 -top-12 h-64 w-64 rounded-full bg-blue-500/20 blur-3xl" />
        <div className="pointer-events-none absolute left-1/3 -bottom-12 h-56 w-56 rounded-full bg-purple-500/20 blur-3xl" />

        <div className="relative z-10 flex flex-col gap-5 md:flex-row md:items-center md:justify-between">
          <div>
            <div className="inline-flex items-center gap-2 rounded-full bg-gradient-to-r from-blue-500/20 to-purple-500/20 border border-blue-400/30 px-3 py-1 text-xs font-extrabold text-blue-300">
              <Sparkles className="h-3.5 w-3.5 text-blue-400" />
              <span>VisionDesk AI • Intelligent Supermarket Management</span>
            </div>
            <h2 className="mt-3 text-2xl font-black tracking-tight sm:text-3xl text-white">
              Supermarket Operations Hub
            </h2>
            <p className="mt-1 text-xs sm:text-sm text-slate-300 max-w-2xl leading-relaxed">
              Real-time monitoring across 10 billing counters, customer queue flows, AI optical shelf gap detection, and sales velocity.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <button
              onClick={handleSync}
              className="inline-flex items-center gap-2 rounded-xl bg-white/10 hover:bg-white/20 border border-white/15 px-4 py-2.5 text-xs font-bold text-white transition active:scale-95 backdrop-blur-sm"
            >
              <RefreshCw className="h-3.5 w-3.5" />
              Sync Feeds
            </button>
            <button
              onClick={handleExport}
              className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 px-4 py-2.5 text-xs font-black text-white shadow-lg shadow-indigo-500/30 transition active:scale-95"
            >
              <Download className="h-3.5 w-3.5" />
              Export Summary
            </button>
          </div>
        </div>
      </div>

      {/* AI Intelligence Notification Banner */}
      <AiAlertsBanner />

      {/* 4 Required Gradient Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
        {/* Total Sales – blue gradient */}
        <SummaryCard metric={summaryMetrics.totalSales} />
        {/* Total Orders – purple gradient */}
        <SummaryCard metric={summaryMetrics.totalOrders} />
        {/* Best-Selling Product – teal gradient */}
        <SummaryCard metric={summaryMetrics.bestSellingProduct} />
        {/* Active Billing Counters – orange gradient */}
        <SummaryCard metric={summaryMetrics.activeCounters} />
      </div>

      {/* Charts Section: Sales Overview & Product Performance */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Sales Overview Chart (7 Cols) */}
        <div className="lg:col-span-7">
          <SalesChart />
        </div>

        {/* Product Performance Chart (5 Cols) */}
        <div className="lg:col-span-5">
          <ProductPerformanceChart />
        </div>
      </div>

      {/* Queue Monitoring Section */}
      <QueueMonitoring onSelectTab={onNavigateTab} />

      {/* Category Breakdown & Recent Activity */}
      <div className="grid grid-cols-1 gap-6">
        <CategoryDistribution />
        <RecentActivity />
      </div>
    </div>
  );
}

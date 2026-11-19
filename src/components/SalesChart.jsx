import React, { useState } from 'react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip
} from 'recharts';
import { salesTrends } from '../data/sampleData';
import { TrendingUp, Users, DollarSign, Calendar, Sparkles } from 'lucide-react';

// Custom rich tooltip for hover details
const CustomTooltip = ({ active, payload, label }) => {
  if (active && payload && payload.length) {
    const data = payload[0].payload;
    return (
      <div className="rounded-2xl border border-indigo-100 bg-white/95 p-3.5 shadow-xl backdrop-blur-md ring-1 ring-slate-900/5 min-w-[190px]">
        <div className="flex items-center justify-between border-b border-slate-100 pb-2">
          <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">
            {label}
          </span>
          <span className="rounded-full bg-blue-100 px-2 py-0.5 text-[10px] font-extrabold text-blue-700">
            Recorded
          </span>
        </div>

        <div className="mt-2.5 space-y-1.5 text-xs">
          <div className="flex items-center justify-between">
            <span className="flex items-center gap-1.5 font-medium text-slate-600">
              <span className="h-2 w-2 rounded-full bg-blue-600" />
              Sales Revenue
            </span>
            <span className="font-extrabold text-slate-900">
              ${data.sales?.toLocaleString()}
            </span>
          </div>

          <div className="flex items-center justify-between">
            <span className="flex items-center gap-1.5 font-medium text-slate-600">
              <span className="h-2 w-2 rounded-full bg-purple-500" />
              Shopper Footfall
            </span>
            <span className="font-extrabold text-purple-700">
              {data.footfall?.toLocaleString()}
            </span>
          </div>

          {data.orders && (
            <div className="flex items-center justify-between pt-1 border-t border-slate-100">
              <span className="text-slate-400 font-medium">Orders Count</span>
              <span className="font-bold text-slate-700">{data.orders}</span>
            </div>
          )}
        </div>
      </div>
    );
  }
  return null;
};

export default function SalesChart() {
  const [timeRange, setTimeRange] = useState('weekly'); // 'today' | 'weekly' | 'monthly'
  const [activeMetric, setActiveMetric] = useState('both'); // 'sales' | 'footfall' | 'both'

  const currentData = salesTrends[timeRange];

  // Aggregated calculations
  const totalSales = currentData.reduce((acc, curr) => acc + curr.sales, 0);
  const totalFootfall = currentData.reduce((acc, curr) => acc + curr.footfall, 0);
  const avgBasket = (totalSales / (totalFootfall * 0.72 || 1)).toFixed(2);

  return (
    <div className="rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-6 shadow-sm hover:shadow-md transition-shadow">
      {/* Header and Controls */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between pb-5 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-blue-50 text-blue-600">
              <TrendingUp className="h-4 w-4" />
            </div>
            <h2 className="text-lg font-extrabold text-slate-900 tracking-tight">
              Supermarket Sales Overview
            </h2>
            <span className="rounded-full bg-gradient-to-r from-blue-500 to-indigo-600 px-2 py-0.5 text-[10px] font-extrabold text-white shadow-xs">
              Live POS Stream
            </span>
          </div>
          <p className="mt-1 text-xs text-slate-500 font-medium">
            Real-time revenue stream mapped against in-store shopper traffic
          </p>
        </div>

        {/* Range Selector Tabs */}
        <div className="flex flex-wrap items-center gap-1.5 rounded-xl bg-slate-100/80 p-1.5 text-xs font-bold text-slate-600 border border-slate-200/50">
          <button
            onClick={() => setTimeRange('today')}
            className={`rounded-lg px-3 py-1.5 transition-all duration-200 ${
              timeRange === 'today'
                ? 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white shadow-md shadow-blue-500/20'
                : 'hover:text-slate-900 hover:bg-white/60'
            }`}
          >
            Today (Hourly)
          </button>
          <button
            onClick={() => setTimeRange('weekly')}
            className={`rounded-lg px-3 py-1.5 transition-all duration-200 ${
              timeRange === 'weekly'
                ? 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white shadow-md shadow-blue-500/20'
                : 'hover:text-slate-900 hover:bg-white/60'
            }`}
          >
            This Week
          </button>
          <button
            onClick={() => setTimeRange('monthly')}
            className={`rounded-lg px-3 py-1.5 transition-all duration-200 ${
              timeRange === 'monthly'
                ? 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white shadow-md shadow-blue-500/20'
                : 'hover:text-slate-900 hover:bg-white/60'
            }`}
          >
            This Year
          </button>
        </div>
      </div>

      {/* Metric Quick Stats Bar */}
      <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 my-4 p-3 rounded-xl bg-gradient-to-r from-blue-50/50 via-indigo-50/30 to-purple-50/40 border border-indigo-100/60">
        <div className="space-y-0.5">
          <span className="text-[10px] font-extrabold uppercase tracking-wider text-slate-400">
            Total Revenue
          </span>
          <p className="text-base sm:text-lg font-black text-slate-900">
            ${totalSales.toLocaleString()}
          </p>
        </div>

        <div className="space-y-0.5">
          <span className="text-[10px] font-extrabold uppercase tracking-wider text-slate-400">
            Total Footfall
          </span>
          <p className="text-base sm:text-lg font-black text-purple-700 flex items-center gap-1">
            <Users className="h-4 w-4" />
            {totalFootfall.toLocaleString()}
          </p>
        </div>

        <div className="col-span-2 sm:col-span-1 space-y-0.5">
          <span className="text-[10px] font-extrabold uppercase tracking-wider text-slate-400">
            Average Basket Size
          </span>
          <p className="text-base sm:text-lg font-black text-emerald-600">
            ${avgBasket}
          </p>
        </div>
      </div>

      {/* Chart Display using Recharts */}
      <div className="h-64 sm:h-72 w-full mt-2">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart
            data={currentData}
            margin={{ top: 10, right: 10, left: -15, bottom: 0 }}
          >
            <defs>
              <linearGradient id="salesGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#2563eb" stopOpacity={0.35} />
                <stop offset="95%" stopColor="#2563eb" stopOpacity={0.0} />
              </linearGradient>
              <linearGradient id="footfallGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#a855f7" stopOpacity={0.25} />
                <stop offset="95%" stopColor="#a855f7" stopOpacity={0.0} />
              </linearGradient>
            </defs>

            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />

            <XAxis
              dataKey="label"
              tickLine={false}
              axisLine={{ stroke: '#e2e8f0' }}
              tick={{ fill: '#64748b', fontSize: 11, fontWeight: 600 }}
            />

            <YAxis
              yAxisId="sales"
              tickLine={false}
              axisLine={false}
              tick={{ fill: '#64748b', fontSize: 10 }}
              tickFormatter={(val) => `$${val >= 1000 ? `${(val / 1000).toFixed(0)}k` : val}`}
            />

            {activeMetric === 'both' && (
              <YAxis
                yAxisId="footfall"
                orientation="right"
                tickLine={false}
                axisLine={false}
                tick={{ fill: '#9333ea', fontSize: 10 }}
                tickFormatter={(val) => val >= 1000 ? `${(val / 1000).toFixed(0)}k` : val}
              />
            )}

            <Tooltip content={<CustomTooltip />} />

            {(activeMetric === 'sales' || activeMetric === 'both') && (
              <Area
                yAxisId="sales"
                type="monotone"
                dataKey="sales"
                stroke="#2563eb"
                strokeWidth={3}
                fillOpacity={1}
                fill="url(#salesGrad)"
                name="Sales ($)"
                activeDot={{ r: 6, fill: '#1d4ed8', stroke: '#ffffff', strokeWidth: 2 }}
              />
            )}

            {(activeMetric === 'footfall' || activeMetric === 'both') && (
              <Area
                yAxisId={activeMetric === 'both' ? 'footfall' : 'sales'}
                type="monotone"
                dataKey="footfall"
                stroke="#9333ea"
                strokeWidth={2.5}
                strokeDasharray="4 4"
                fillOpacity={1}
                fill="url(#footfallGrad)"
                name="Footfall"
                activeDot={{ r: 5, fill: '#7e22ce', stroke: '#ffffff', strokeWidth: 2 }}
              />
            )}
          </AreaChart>
        </ResponsiveContainer>
      </div>

      {/* Chart Legend & Metric Toggles */}
      <div className="mt-4 flex flex-wrap items-center justify-between gap-3 text-xs border-t border-slate-100 pt-3">
        <div className="flex items-center gap-4">
          <button
            onClick={() => setActiveMetric('both')}
            className={`inline-flex items-center gap-1.5 font-bold transition ${
              activeMetric === 'both' ? 'text-slate-900 font-extrabold' : 'text-slate-400 hover:text-slate-700'
            }`}
          >
            <span className="h-2.5 w-2.5 rounded-full bg-blue-600 ring-2 ring-blue-200" />
            Revenue & Footfall
          </button>
          <button
            onClick={() => setActiveMetric('sales')}
            className={`inline-flex items-center gap-1.5 font-bold transition ${
              activeMetric === 'sales' ? 'text-blue-600 font-extrabold' : 'text-slate-400 hover:text-slate-700'
            }`}
          >
            <span className="h-2.5 w-2.5 rounded-full bg-blue-600" />
            Revenue Only
          </button>
          <button
            onClick={() => setActiveMetric('footfall')}
            className={`inline-flex items-center gap-1.5 font-bold transition ${
              activeMetric === 'footfall' ? 'text-purple-600 font-extrabold' : 'text-slate-400 hover:text-slate-700'
            }`}
          >
            <span className="h-2.5 w-2.5 rounded-full bg-purple-500" />
            Footfall Only
          </button>
        </div>

        <span className="text-[11px] text-slate-400 font-medium">
          Hover points for live values
        </span>
      </div>
    </div>
  );
}

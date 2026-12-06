import React, { useState } from 'react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  Cell,
  CartesianGrid
} from 'recharts';
import { productPerformanceData } from '../data/sampleData';
import { Award, Sparkles, Filter, ShoppingBag } from 'lucide-react';

const ProductTooltip = ({ active, payload }) => {
  if (active && payload && payload.length) {
    const data = payload[0].payload;
    return (
      <div className="rounded-2xl border border-slate-100 bg-white/95 p-3.5 shadow-xl backdrop-blur-md min-w-[200px]">
        <div className="flex items-center justify-between border-b border-slate-100 pb-1.5">
          <span className="text-xs font-black text-slate-800">{data.name}</span>
          <span className="rounded-md bg-slate-100 px-1.5 py-0.5 text-[10px] font-bold text-slate-600">
            {data.category}
          </span>
        </div>
        <div className="mt-2 space-y-1 text-xs">
          <div className="flex justify-between">
            <span className="text-slate-500">Gross Sales:</span>
            <span className="font-extrabold text-blue-600">${data.sales.toLocaleString()}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-500">Units Sold:</span>
            <span className="font-bold text-slate-700">{data.units.toLocaleString()} units</span>
          </div>
        </div>
      </div>
    );
  }
  return null;
};

export default function ProductPerformanceChart() {
  const [metricKey, setMetricKey] = useState('sales'); // 'sales' | 'units'

  return (
    <div className="rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-6 shadow-sm hover:shadow-md transition-shadow">
      {/* Header and Filter */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between pb-4 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-purple-50 text-purple-600">
              <Award className="h-4 w-4" />
            </div>
            <h2 className="text-lg font-extrabold text-slate-900 tracking-tight">
              Top Product Performance
            </h2>
            <span className="rounded-full bg-purple-100 px-2.5 py-0.5 text-[10px] font-extrabold text-purple-700">
              High Velocity
            </span>
          </div>
          <p className="mt-1 text-xs text-slate-500 font-medium">
            Best performing SKUs by volume and cashier checkout count
          </p>
        </div>

        {/* View Toggle */}
        <div className="flex items-center rounded-xl bg-slate-100 p-1 text-xs font-bold text-slate-600">
          <button
            onClick={() => setMetricKey('sales')}
            className={`rounded-lg px-3 py-1.5 transition-all duration-150 ${
              metricKey === 'sales'
                ? 'bg-gradient-to-r from-purple-600 to-indigo-600 text-white shadow-sm'
                : 'hover:text-slate-900'
            }`}
          >
            By Revenue ($)
          </button>
          <button
            onClick={() => setMetricKey('units')}
            className={`rounded-lg px-3 py-1.5 transition-all duration-150 ${
              metricKey === 'units'
                ? 'bg-gradient-to-r from-purple-600 to-indigo-600 text-white shadow-sm'
                : 'hover:text-slate-900'
            }`}
          >
            By Units Sold
          </button>
        </div>
      </div>

      {/* Bar Chart using Recharts */}
      <div className="h-64 sm:h-72 w-full mt-4">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={productPerformanceData}
            layout="vertical"
            margin={{ top: 5, right: 30, left: 15, bottom: 5 }}
          >
            <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#f1f5f9" />
            <XAxis
              type="number"
              tickLine={false}
              axisLine={{ stroke: '#e2e8f0' }}
              tick={{ fill: '#64748b', fontSize: 10 }}
              tickFormatter={(val) =>
                metricKey === 'sales'
                  ? `$${val >= 1000 ? `${(val / 1000).toFixed(1)}k` : val}`
                  : `${val}`
              }
            />
            <YAxis
              type="category"
              dataKey="name"
              tickLine={false}
              axisLine={false}
              width={110}
              tick={{ fill: '#1e293b', fontSize: 11, fontWeight: 600 }}
            />
            <Tooltip content={<ProductTooltip />} />
            <Bar
              dataKey={metricKey}
              radius={[0, 8, 8, 0]}
              barSize={16}
            >
              {productPerformanceData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.fill} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Bottom Product Badges */}
      <div className="mt-3 flex flex-wrap items-center justify-between gap-2 pt-3 border-t border-slate-100 text-xs">
        <div className="flex flex-wrap items-center gap-3">
          {productPerformanceData.slice(0, 4).map((p, i) => (
            <div key={i} className="flex items-center gap-1.5">
              <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: p.fill }} />
              <span className="text-[11px] font-semibold text-slate-700">{p.name}</span>
            </div>
          ))}
        </div>
        <span className="text-[11px] font-bold text-purple-600 bg-purple-50 px-2 py-0.5 rounded-md">
          Top Category: Dairy ($8,470)
        </span>
      </div>
    </div>
  );
}


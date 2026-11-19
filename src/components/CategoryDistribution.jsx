import React from 'react';
import { categoryBreakdown } from '../data/sampleData';
import { Layers, ArrowUpRight } from 'lucide-react';

export default function CategoryDistribution() {
  const totalSales = categoryBreakdown.reduce((acc, cat) => acc + cat.sales, 0);

  return (
    <div className="rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-6 shadow-sm hover:shadow-md transition-shadow">
      <div className="flex items-center justify-between pb-4 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-teal-50 text-teal-600">
              <Layers className="h-4 w-4" />
            </div>
            <h2 className="text-lg font-extrabold text-slate-900 tracking-tight">
              Top Product Categories
            </h2>
          </div>
          <p className="text-xs text-slate-500 font-medium mt-0.5">
            Revenue contribution breakdown across store departments
          </p>
        </div>
        <span className="text-xs font-black text-slate-900 bg-slate-100 px-2.5 py-1 rounded-lg">
          ${totalSales.toLocaleString()}
        </span>
      </div>

      <div className="mt-4 space-y-3.5">
        {categoryBreakdown.map((cat, idx) => (
          <div key={idx} className="group space-y-1.5">
            <div className="flex items-center justify-between text-xs font-semibold">
              <div className="flex items-center gap-2">
                <span className={`h-2.5 w-2.5 rounded-full ${cat.barColor}`} />
                <span className="text-slate-700 group-hover:text-slate-900 font-bold transition-colors">
                  {cat.name}
                </span>
              </div>

              <div className="flex items-center gap-2">
                <span className="text-slate-900 font-black">
                  ${cat.sales.toLocaleString()}
                </span>
                <span className="text-slate-400 font-medium w-8 text-right">
                  {cat.percentage}%
                </span>
              </div>
            </div>

            {/* Progress bar with vibrant gradient */}
            <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
              <div
                className={`h-full rounded-full bg-gradient-to-r ${cat.color} transition-all duration-700 group-hover:opacity-90`}
                style={{ width: `${cat.percentage}%` }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

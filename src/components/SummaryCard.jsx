import React from 'react';
import {
  DollarSign,
  ShoppingCart,
  Award,
  CreditCard,
  TrendingUp,
  ArrowUpRight,
  Sparkles
} from 'lucide-react';

const iconConfig = {
  DollarSign: DollarSign,
  ShoppingCart: ShoppingCart,
  Award: Award,
  CreditCard: CreditCard
};

export default function SummaryCard({ metric }) {
  const Icon = iconConfig[metric.icon] || DollarSign;

  // Mini sparkline renderer for visual flair
  const sparklinePoints = metric.sparkline || [40, 50, 45, 60, 55, 70, 85];
  const maxPt = Math.max(...sparklinePoints);
  const minPt = Math.min(...sparklinePoints);
  const range = maxPt - minPt || 1;
  const width = 120;
  const height = 34;

  const pointsString = sparklinePoints
    .map((pt, idx) => {
      const x = (idx / (sparklinePoints.length - 1)) * width;
      const y = height - ((pt - minPt) / range) * (height - 8) - 4;
      return `${x},${y}`;
    })
    .join(' ');

  return (
    <div
      className={`group relative overflow-hidden rounded-2xl bg-gradient-to-br ${metric.gradient} p-5 text-white shadow-lg ${metric.shadow} transition-all duration-300 hover:-translate-y-1.5 hover:shadow-2xl cursor-default`}
    >
      {/* Background radial glow */}
      <div className="absolute -top-12 -right-12 h-36 w-36 rounded-full bg-white/10 blur-2xl group-hover:bg-white/20 transition-all pointer-events-none" />
      <div className="absolute -bottom-8 -left-8 h-28 w-28 rounded-full bg-black/10 blur-xl pointer-events-none" />

      {/* Top Header: Title & Glass Icon */}
      <div className="flex items-start justify-between relative z-10">
        <div>
          <div className="flex items-center gap-1.5">
            <span className="text-[11px] font-extrabold uppercase tracking-wider text-white/80">
              {metric.title}
            </span>
            <span className="rounded-full bg-white/20 px-2 py-0.5 text-[10px] font-bold text-white backdrop-blur-xs">
              {metric.badge}
            </span>
          </div>

          <div className="mt-2 text-2xl font-black tracking-tight sm:text-3xl text-white drop-shadow-xs">
            {metric.value}
          </div>
        </div>

        <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-white/15 backdrop-blur-md ring-1 ring-white/30 shadow-md group-hover:scale-110 group-hover:bg-white/25 transition-all duration-300">
          <Icon className="h-6 w-6 text-white" />
        </div>
      </div>

      {/* Bottom Area: Percentage badge, Sparkline, & Subtext */}
      <div className="mt-4 pt-3 border-t border-white/15 flex items-center justify-between relative z-10">
        <div className="flex items-center gap-2">
          <span className="inline-flex items-center gap-1 rounded-lg bg-white/20 px-2 py-0.5 text-xs font-black text-white backdrop-blur-sm shadow-xs">
            <TrendingUp className="h-3 w-3" />
            {metric.change}
          </span>
          <span className="text-[11px] font-medium text-white/80 truncate max-w-[130px] sm:max-w-[160px]">
            {metric.subtext}
          </span>
        </div>

        {/* Decorative mini sparkline */}
        <div className="hidden sm:block opacity-75 group-hover:opacity-100 transition-opacity">
          <svg width={width} height={height} className="overflow-visible">
            <polyline
              fill="none"
              stroke="rgba(255, 255, 255, 0.75)"
              strokeWidth="2.5"
              strokeLinecap="round"
              strokeLinejoin="round"
              points={pointsString}
            />
          </svg>
        </div>
      </div>
    </div>
  );
}

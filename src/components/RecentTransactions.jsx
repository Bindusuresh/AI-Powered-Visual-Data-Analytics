import React from 'react';
import { recentTransactions } from '../data/sampleData';
import { Receipt, CheckCircle, Clock } from 'lucide-react';

export default function RecentTransactions() {
  return (
    <div className="rounded-2xl border border-slate-200/80 bg-white p-6 shadow-sm">
      <div className="flex items-center justify-between pb-4 border-b border-slate-100">
        <div>
          <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
            <Receipt className="h-5 w-5 text-emerald-600" />
            Recent Billing Transactions
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Live point-of-sale customer checkouts
          </p>
        </div>
      </div>

      <div className="mt-4 overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-slate-200 text-[11px] font-bold uppercase tracking-wider text-slate-400">
              <th className="pb-3 pl-2">Receipt ID</th>
              <th className="pb-3">Customer</th>
              <th className="pb-3">Counter</th>
              <th className="pb-3">Items</th>
              <th className="pb-3">Total</th>
              <th className="pb-3">Method</th>
              <th className="pb-3">Status</th>
              <th className="pb-3 pr-2 text-right">Time</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 font-medium">
            {recentTransactions.map((tx) => (
              <tr key={tx.id} className="hover:bg-slate-50/80 transition-colors">
                <td className="py-3 pl-2 font-mono font-bold text-emerald-700">
                  {tx.id}
                </td>
                <td className="py-3 font-semibold text-slate-800">{tx.customer}</td>
                <td className="py-3 text-slate-600">{tx.counter}</td>
                <td className="py-3 text-slate-500">{tx.items} items</td>
                <td className="py-3 font-extrabold text-slate-900">{tx.amount}</td>
                <td className="py-3 text-slate-600">{tx.method}</td>
                <td className="py-3">
                  <span
                    className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-bold ${
                      tx.status === 'Completed'
                        ? 'bg-emerald-50 text-emerald-700'
                        : 'bg-amber-50 text-amber-700'
                    }`}
                  >
                    {tx.status === 'Completed' ? (
                      <CheckCircle className="h-3 w-3" />
                    ) : (
                      <Clock className="h-3 w-3" />
                    )}
                    {tx.status}
                  </span>
                </td>
                <td className="py-3 pr-2 text-right text-slate-400">{tx.time}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}


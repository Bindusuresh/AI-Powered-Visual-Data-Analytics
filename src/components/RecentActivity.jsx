import React, { useState } from 'react';
import { recentSalesActivity, initialNotifications } from '../data/sampleData';
import {
  Receipt,
  Bell,
  CheckCircle2,
  AlertTriangle,
  Clock,
  Sparkles,
  CreditCard,
  X,
  Filter,
  CheckCheck,
  Search
} from 'lucide-react';

export default function RecentActivity() {
  const [notifications, setNotifications] = useState(initialNotifications);
  const [salesSearch, setSalesSearch] = useState('');
  const [notifFilter, setNotifFilter] = useState('all'); // 'all' | 'unread' | 'queue'
  const [actionNotice, setActionNotice] = useState(null);

  const showNotice = (msg) => {
    setActionNotice(msg);
    setTimeout(() => setActionNotice(null), 3000);
  };

  // Dismiss a notification
  const handleDismiss = (id) => {
    setNotifications((prev) => prev.filter((n) => n.id !== id));
    showNotice('Notification dismissed.');
  };

  // Mark all as read
  const handleMarkAllRead = () => {
    setNotifications((prev) => prev.map((n) => ({ ...n, read: true })));
    showNotice('All notifications marked as read.');
  };

  // Filter sales
  const filteredSales = recentSalesActivity.filter(
    (sale) =>
      sale.customer.toLowerCase().includes(salesSearch.toLowerCase()) ||
      sale.id.toLowerCase().includes(salesSearch.toLowerCase()) ||
      sale.counter.toLowerCase().includes(salesSearch.toLowerCase())
  );

  // Filter notifications
  const filteredNotifications = notifications.filter((n) => {
    if (notifFilter === 'unread') return !n.read;
    if (notifFilter === 'queue') return n.category === 'queue';
    return true;
  });

  const getSeverityStyle = (sev) => {
    switch (sev) {
      case 'crowded':
        return {
          bg: 'bg-rose-50 border-rose-200',
          dot: 'bg-rose-500',
          badge: 'bg-rose-100 text-rose-700',
          text: 'text-rose-900',
          icon: AlertTriangle
        };
      case 'moderate':
        return {
          bg: 'bg-amber-50 border-amber-200',
          dot: 'bg-amber-500',
          badge: 'bg-amber-100 text-amber-700',
          text: 'text-amber-900',
          icon: Clock
        };
      case 'low':
        return {
          bg: 'bg-emerald-50 border-emerald-200',
          dot: 'bg-emerald-500',
          badge: 'bg-emerald-100 text-emerald-700',
          text: 'text-emerald-900',
          icon: CheckCircle2
        };
      default:
        return {
          bg: 'bg-purple-50 border-purple-200',
          dot: 'bg-purple-500',
          badge: 'bg-purple-100 text-purple-700',
          text: 'text-purple-900',
          icon: Sparkles
        };
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      {/* Temporary Toast Notice */}
      {actionNotice && (
        <div className="fixed top-24 right-8 z-50 rounded-xl bg-slate-900 px-4 py-2 text-xs font-bold text-white shadow-xl">
          {actionNotice}
        </div>
      )}

      {/* Left 2 Cols: Recent Sales Activity */}
      <div className="lg:col-span-2 rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-6 shadow-sm">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between pb-4 border-b border-slate-100 gap-3">
          <div>
            <div className="flex items-center gap-2">
              <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-blue-50 text-blue-600">
                <Receipt className="h-4 w-4" />
              </div>
              <h2 className="text-lg font-extrabold text-slate-900 tracking-tight">
                Recent Sales Activity
              </h2>
              <span className="rounded-full bg-blue-100 px-2.5 py-0.5 text-[10px] font-extrabold text-blue-800">
                Live POS
              </span>
            </div>
            <p className="mt-1 text-xs text-slate-500 font-medium">
              Real-time point of sale transactions recorded at checkout counters
            </p>
          </div>

          {/* Quick Search */}
          <div className="relative w-full sm:w-48">
            <Search className="pointer-events-none absolute left-3 top-2.5 h-3.5 w-3.5 text-slate-400" />
            <input
              type="text"
              value={salesSearch}
              onChange={(e) => setSalesSearch(e.target.value)}
              placeholder="Filter transactions..."
              className="w-full rounded-xl border border-slate-200 bg-slate-50 py-1.5 pl-8 pr-3 text-xs font-medium text-slate-800 placeholder-slate-400 focus:border-blue-500 focus:bg-white focus:outline-none"
            />
          </div>
        </div>

        {/* Transactions Table */}
        <div className="mt-4 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-100 text-[10px] font-extrabold uppercase tracking-wider text-slate-400">
                <th className="pb-3 pl-2">Receipt ID</th>
                <th className="pb-3">Shopper</th>
                <th className="pb-3">Counter</th>
                <th className="pb-3">Items</th>
                <th className="pb-3">Amount</th>
                <th className="pb-3">Payment</th>
                <th className="pb-3">Status</th>
                <th className="pb-3 pr-2 text-right">Time</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100/80 font-medium">
              {filteredSales.map((tx) => (
                <tr
                  key={tx.id}
                  className="hover:bg-slate-50/80 transition-colors group cursor-default"
                >
                  <td className="py-3 pl-2 font-mono font-bold text-blue-600 group-hover:text-indigo-600">
                    {tx.id}
                  </td>
                  <td className="py-3">
                    <div className="flex items-center gap-2">
                      <div className="h-6 w-6 rounded-full bg-gradient-to-tr from-blue-500 to-indigo-600 flex items-center justify-center text-[10px] font-bold text-white shadow-2xs">
                        {tx.avatar}
                      </div>
                      <span className="font-bold text-slate-800">{tx.customer}</span>
                    </div>
                  </td>
                  <td className="py-3 text-slate-600 font-semibold">{tx.counter}</td>
                  <td className="py-3 text-slate-500">{tx.items} items</td>
                  <td className="py-3 font-extrabold text-slate-900">{tx.amount}</td>
                  <td className="py-3 text-slate-600 font-medium">{tx.method}</td>
                  <td className="py-3">
                    <span
                      className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[10px] font-bold ${
                        tx.status === 'Completed'
                          ? 'bg-emerald-50 text-emerald-700'
                          : 'bg-amber-50 text-amber-700'
                      }`}
                    >
                      {tx.status === 'Completed' ? (
                        <CheckCircle2 className="h-3 w-3" />
                      ) : (
                        <Clock className="h-3 w-3" />
                      )}
                      {tx.status}
                    </span>
                  </td>
                  <td className="py-3 pr-2 text-right text-slate-400 font-medium">
                    {tx.time}
                  </td>
                </tr>
              ))}
              {filteredSales.length === 0 && (
                <tr>
                  <td colSpan="8" className="py-8 text-center text-xs text-slate-400">
                    No transactions matching "{salesSearch}"
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Right 1 Col: Queue Updates & Notification Cards */}
      <div className="rounded-2xl border border-slate-200/80 bg-white p-5 sm:p-6 shadow-sm flex flex-col">
        <div className="flex items-center justify-between pb-3 border-b border-slate-100">
          <div>
            <div className="flex items-center gap-2">
              <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-purple-50 text-purple-600">
                <Bell className="h-4 w-4" />
              </div>
              <h2 className="text-base font-extrabold text-slate-900 tracking-tight">
                Queue & AI Updates
              </h2>
            </div>
            <p className="mt-0.5 text-xs text-slate-500 font-medium">
              Live alerts from cameras and cashier lanes
            </p>
          </div>

          <button
            onClick={handleMarkAllRead}
            title="Mark all as read"
            className="flex items-center gap-1 text-[11px] font-bold text-blue-600 hover:text-blue-700 hover:underline"
          >
            <CheckCheck className="h-3.5 w-3.5" />
            Clear
          </button>
        </div>

        {/* Filter Tabs */}
        <div className="flex items-center gap-1.5 my-3 text-xs font-bold">
          <button
            onClick={() => setNotifFilter('all')}
            className={`rounded-lg px-2 py-1 transition ${
              notifFilter === 'all'
                ? 'bg-slate-900 text-white'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
            }`}
          >
            All ({notifications.length})
          </button>
          <button
            onClick={() => setNotifFilter('unread')}
            className={`rounded-lg px-2 py-1 transition ${
              notifFilter === 'unread'
                ? 'bg-slate-900 text-white'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
            }`}
          >
            Unread ({notifications.filter((n) => !n.read).length})
          </button>
          <button
            onClick={() => setNotifFilter('queue')}
            className={`rounded-lg px-2 py-1 transition ${
              notifFilter === 'queue'
                ? 'bg-slate-900 text-white'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
            }`}
          >
            Queue ({notifications.filter((n) => n.category === 'queue').length})
          </button>
        </div>

        {/* Notification Cards List */}
        <div className="space-y-3 flex-1 overflow-y-auto max-h-[360px] pr-1">
          {filteredNotifications.map((notif) => {
            const style = getSeverityStyle(notif.severity);
            const Icon = style.icon;

            return (
              <div
                key={notif.id}
                className={`group relative rounded-xl border p-3.5 transition-all duration-200 hover:shadow-sm ${
                  style.bg
                } ${notif.read ? 'opacity-85' : 'ring-1 ring-blue-500/20'}`}
              >
                {/* Dismiss Button */}
                <button
                  onClick={() => handleDismiss(notif.id)}
                  className="absolute top-2.5 right-2.5 rounded-md p-1 text-slate-400 hover:bg-black/5 hover:text-slate-700 transition"
                  title="Dismiss alert"
                >
                  <X className="h-3.5 w-3.5" />
                </button>

                <div className="flex items-start gap-2.5">
                  <div
                    className={`mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg ${style.badge}`}
                  >
                    <Icon className="h-3.5 w-3.5" />
                  </div>

                  <div className="pr-4">
                    <div className="flex items-center gap-1.5">
                      <h4 className={`text-xs font-black ${style.text}`}>
                        {notif.title}
                      </h4>
                      {!notif.read && (
                        <span className="h-1.5 w-1.5 rounded-full bg-blue-600 animate-pulse" />
                      )}
                    </div>

                    <p className="mt-1 text-[11px] text-slate-600 leading-snug">
                      {notif.description}
                    </p>

                    {notif.recommendation && (
                      <p className="mt-1.5 rounded-md bg-white/70 p-1.5 text-[10px] font-semibold text-slate-700 border border-slate-200/50">
                        💡 {notif.recommendation}
                      </p>
                    )}

                    <div className="mt-2 flex items-center justify-between text-[10px] text-slate-400 font-medium">
                      <span>{notif.time}</span>
                      <span className="uppercase font-bold tracking-wider">
                        {notif.category}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            );
          })}

          {filteredNotifications.length === 0 && (
            <div className="py-12 text-center text-xs text-slate-400">
              No notifications in this filter.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}


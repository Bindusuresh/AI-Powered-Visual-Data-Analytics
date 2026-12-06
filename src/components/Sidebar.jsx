import React from 'react';
import {
  LayoutDashboard,
  TrendingUp,
  Camera,
  Users,
  Bot,
  FileText,
  Settings,
  Store,
  Sparkles,
  ChevronRight,
  ShieldCheck,
  X
} from 'lucide-react';

const navigationItems = [
  {
    id: 'dashboard',
    name: 'Dashboard',
    icon: LayoutDashboard,
    badge: 'Live',
    iconColor: 'from-blue-500 to-indigo-600',
    iconBg: 'bg-blue-50 text-blue-600 group-hover:bg-blue-600 group-hover:text-white'
  },
  {
    id: 'sales',
    name: 'Sales Analytics',
    icon: TrendingUp,
    badge: '+14.2%',
    badgeColor: 'bg-emerald-100 text-emerald-800',
    iconColor: 'from-emerald-500 to-teal-600',
    iconBg: 'bg-emerald-50 text-emerald-600 group-hover:bg-emerald-600 group-hover:text-white'
  },
  {
    id: 'image-analytics',
    name: 'Image Analytics',
    icon: Camera,
    badge: 'Vision AI',
    badgeColor: 'bg-purple-100 text-purple-800',
    iconColor: 'from-purple-500 to-fuchsia-600',
    iconBg: 'bg-purple-50 text-purple-600 group-hover:bg-purple-600 group-hover:text-white'
  },
  {
    id: 'queue',
    name: 'Smart Queue Management',
    icon: Users,
    badge: '8 Active',
    badgeColor: 'bg-amber-100 text-amber-800',
    iconColor: 'from-amber-500 to-orange-600',
    iconBg: 'bg-amber-50 text-amber-600 group-hover:bg-amber-600 group-hover:text-white'
  },
  {
    id: 'chatbot',
    name: 'AI Chatbot',
    icon: Bot,
    badge: 'Copilot',
    badgeColor: 'bg-cyan-100 text-cyan-800',
    iconColor: 'from-cyan-500 to-blue-600',
    iconBg: 'bg-cyan-50 text-cyan-600 group-hover:bg-cyan-600 group-hover:text-white'
  },
  {
    id: 'reports',
    name: 'Reports',
    icon: FileText,
    badge: null,
    iconColor: 'from-pink-500 to-rose-600',
    iconBg: 'bg-pink-50 text-pink-600 group-hover:bg-pink-600 group-hover:text-white'
  },
  {
    id: 'settings',
    name: 'Settings',
    icon: Settings,
    badge: null,
    iconColor: 'from-slate-600 to-indigo-600',
    iconBg: 'bg-slate-100 text-slate-600 group-hover:bg-slate-700 group-hover:text-white'
  },
];

export default function Sidebar({ currentTab, setCurrentTab, mobileOpen, setMobileOpen }) {
  return (
    <>
      {/* Mobile Backdrop */}
      {mobileOpen && (
        <div
          className="fixed inset-0 z-40 bg-slate-900/60 backdrop-blur-sm lg:hidden transition-opacity duration-300"
          onClick={() => setMobileOpen(false)}
        />
      )}

      {/* Sidebar Container */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-72 flex-col bg-white/95 backdrop-blur-md border-r border-slate-200/80 transition-all duration-300 ease-in-out lg:static lg:translate-x-0 ${
          mobileOpen ? 'translate-x-0 shadow-2xl' : '-translate-x-full'
        }`}
      >
        {/* Brand Header */}
        <div className="flex h-20 items-center justify-between px-6 border-b border-slate-100/90 bg-gradient-to-r from-white via-blue-50/20 to-indigo-50/30">
          <div className="flex items-center gap-3">
            <div className="relative flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-tr from-blue-600 via-indigo-600 to-purple-600 text-white shadow-lg shadow-indigo-500/30 ring-2 ring-indigo-500/20 transition-transform duration-300 hover:scale-105">
              <Store className="h-6 w-6" />
              <span className="absolute -top-1 -right-1 flex h-3.5 w-3.5 items-center justify-center rounded-full bg-emerald-400 ring-2 ring-white animate-pulse" />
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <span className="text-xl font-extrabold tracking-tight bg-gradient-to-r from-slate-900 via-indigo-950 to-blue-900 bg-clip-text text-transparent">
                  VisionDesk
                </span>
                <span className="rounded-lg bg-gradient-to-r from-blue-600 to-indigo-600 px-1.5 py-0.5 text-[11px] font-black text-white shadow-xs">
                  AI
                </span>
              </div>
              <p className="text-[11px] font-semibold text-slate-500 tracking-wide">
                Smart Supermarket Intelligence
              </p>
            </div>
          </div>

          <button
            onClick={() => setMobileOpen(false)}
            className="rounded-xl p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-600 lg:hidden transition"
            aria-label="Close sidebar"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Navigation Items */}
        <div className="flex-1 overflow-y-auto px-4 py-5 space-y-6">
          <div>
            <div className="mb-3 px-3 text-[11px] font-extrabold uppercase tracking-wider text-slate-400 flex items-center justify-between">
              <span>Main Operations</span>
              <Sparkles className="h-3 w-3 text-indigo-400" />
            </div>

            <nav className="space-y-1.5">
              {navigationItems.map((item) => {
                const Icon = item.icon;
                const isActive = currentTab === item.id;

                return (
                  <button
                    key={item.id}
                    onClick={() => {
                      setCurrentTab(item.id);
                      setMobileOpen(false);
                    }}
                    className={`group relative flex w-full items-center justify-between rounded-xl px-3.5 py-3 text-xs font-bold transition-all duration-200 ${
                      isActive
                        ? 'bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 text-white shadow-lg shadow-indigo-500/25 scale-[1.02]'
                        : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900 hover:translate-x-1'
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <div
                        className={`flex h-8 w-8 items-center justify-center rounded-lg transition-all duration-200 ${
                          isActive
                            ? 'bg-white/20 text-white ring-1 ring-white/30'
                            : item.iconBg
                        }`}
                      >
                        <Icon className="h-4 w-4" />
                      </div>
                      <span className="tracking-tight">{item.name}</span>
                    </div>

                    <div className="flex items-center gap-1.5">
                      {item.badge && (
                        <span
                          className={`rounded-full px-2 py-0.5 text-[10px] font-extrabold transition-colors ${
                            isActive
                              ? 'bg-white/20 text-white backdrop-blur-xs'
                              : item.badgeColor || 'bg-slate-100 text-slate-600'
                          }`}
                        >
                          {item.badge}
                        </span>
                      )}
                      {isActive && (
                        <ChevronRight className="h-4 w-4 text-white/80 animate-pulse" />
                      )}
                    </div>
                  </button>
                );
              })}
            </nav>
          </div>

          {/* Quick AI Vision System Status Widget */}
          <div className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-900 p-4 text-white shadow-xl shadow-slate-950/20 border border-indigo-500/20">
            {/* Glow orb */}
            <div className="absolute -top-10 -right-10 h-24 w-24 rounded-full bg-blue-500/20 blur-xl pointer-events-none" />

            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center gap-2">
                <span className="flex h-2 w-2 rounded-full bg-emerald-400 animate-ping" />
                <span className="text-[11px] font-extrabold uppercase tracking-wider text-emerald-400">
                  AI Vision Active
                </span>
              </div>
              <span className="text-[10px] font-bold bg-white/10 px-2 py-0.5 rounded-full text-slate-200">
                18 Cameras
              </span>
            </div>

            <p className="text-xs font-bold text-slate-100">Downtown Superstore #104</p>
            <p className="mt-1 text-[11px] text-slate-300 leading-relaxed">
              Real-time shelf gap detection & queue depth monitoring operational.
            </p>

            <div className="mt-3 flex items-center justify-between text-[11px] border-t border-white/10 pt-2.5">
              <span className="text-slate-300 font-medium">System Health</span>
              <span className="inline-flex items-center gap-1 text-emerald-400 font-bold">
                <ShieldCheck className="h-3.5 w-3.5" /> 99.8% Online
              </span>
            </div>
          </div>
        </div>

        {/* Footer info */}
        <div className="border-t border-slate-100 p-4 bg-slate-50/50">
          <div className="flex items-center justify-between rounded-xl bg-white p-2.5 border border-slate-200/60 shadow-xs">
            <div className="flex items-center gap-2.5">
              <div className="h-8 w-8 rounded-lg bg-gradient-to-tr from-blue-600 to-indigo-600 flex items-center justify-center text-white font-extrabold text-xs shadow-xs">
                VD
              </div>
              <div>
                <p className="text-xs font-bold text-slate-800">VisionDesk AI</p>
                <p className="text-[10px] text-slate-400 font-medium">Enterprise Edition</p>
              </div>
            </div>
            <span className="rounded-md bg-emerald-50 px-2 py-0.5 text-[10px] font-bold text-emerald-700">
              v2.0
            </span>
          </div>
        </div>
      </aside>
    </>
  );
}

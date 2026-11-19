import React, { useState } from 'react';
import {
  Menu,
  Search,
  Bell,
  MapPin,
  Sparkles,
  ChevronDown,
  X,
  CheckCircle2
} from 'lucide-react';
import { initialNotifications } from '../data/sampleData';

export default function Navbar({ onOpenMobileSidebar, activeTabName }) {
  const [showNotifications, setShowNotifications] = useState(false);
  const [unreadCount, setUnreadCount] = useState(2);

  return (
    <header className="sticky top-0 z-30 flex h-20 items-center justify-between border-b border-slate-200/80 bg-white/95 px-4 sm:px-8 backdrop-blur-md shadow-2xs">
      {/* Left section: Hamburger & Breadcrumb */}
      <div className="flex items-center gap-4">
        <button
          onClick={onOpenMobileSidebar}
          className="rounded-xl border border-slate-200 p-2 text-slate-600 hover:bg-slate-100 lg:hidden transition"
          aria-label="Open navigation menu"
        >
          <Menu className="h-5 w-5" />
        </button>

        <div>
          <div className="flex items-center gap-1.5 text-[11px] font-extrabold uppercase tracking-wider text-blue-600">
            <Sparkles className="h-3.5 w-3.5" />
            <span>VisionDesk AI • Supermarket Intelligence</span>
          </div>
          <h1 className="text-xl sm:text-2xl font-black text-slate-900 tracking-tight capitalize">
            {activeTabName}
          </h1>
        </div>
      </div>

      {/* Middle: Search Bar */}
      <div className="hidden md:flex flex-1 max-w-md mx-6">
        <div className="relative w-full">
          <div className="pointer-events-none absolute inset-y-0 left-0 flex items-center pl-3.5 text-slate-400">
            <Search className="h-4 w-4" />
          </div>
          <input
            type="text"
            placeholder="Search items, billing counters, queue alerts, receipts..."
            className="w-full rounded-xl border border-slate-200 bg-slate-50/80 py-2 pl-10 pr-10 text-xs font-semibold text-slate-800 placeholder-slate-400 transition-all focus:border-blue-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-blue-500/20"
          />
          <kbd className="pointer-events-none absolute right-2.5 top-2 rounded border border-slate-200 bg-white px-1.5 py-0.5 text-[10px] font-bold text-slate-400 shadow-2xs">
            ⌘K
          </kbd>
        </div>
      </div>

      {/* Right section: Store Selector & Profile */}
      <div className="flex items-center gap-3">
        {/* Branch Selector Pill */}
        <div className="hidden sm:flex items-center gap-2 rounded-xl border border-slate-200/90 bg-gradient-to-r from-slate-50 to-blue-50/30 px-3.5 py-1.5 text-xs font-bold text-slate-700 hover:bg-slate-100 cursor-pointer transition shadow-2xs">
          <MapPin className="h-3.5 w-3.5 text-blue-600" />
          <span>Downtown Branch #104</span>
          <ChevronDown className="h-3 w-3 text-slate-400" />
        </div>

        {/* Live System Indicator */}
        <div className="hidden xl:flex items-center gap-2 rounded-xl bg-emerald-50 border border-emerald-200/60 px-3 py-1.5 text-xs font-black text-emerald-700 shadow-2xs">
          <span className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse" />
          <span>AI Vision Feeds Online</span>
        </div>

        {/* Notification Bell with Dropdown */}
        <div className="relative">
          <button
            onClick={() => setShowNotifications(!showNotifications)}
            className="relative rounded-xl border border-slate-200 p-2.5 text-slate-600 hover:bg-slate-100 hover:text-slate-900 transition shadow-2xs"
            aria-label="View notifications"
          >
            <Bell className="h-4 w-4" />
            {unreadCount > 0 && (
              <span className="absolute -top-1 -right-1 flex h-4 w-4 items-center justify-center rounded-full bg-gradient-to-r from-rose-500 to-pink-600 text-[10px] font-black text-white ring-2 ring-white">
                {unreadCount}
              </span>
            )}
          </button>

          {/* Quick Notification Dropdown */}
          {showNotifications && (
            <div className="absolute right-0 mt-2 w-80 rounded-2xl border border-slate-200 bg-white p-4 shadow-2xl z-50 animate-in fade-in slide-in-from-top-2">
              <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                <div className="flex items-center gap-1.5 font-extrabold text-xs text-slate-900">
                  <Bell className="h-3.5 w-3.5 text-blue-600" />
                  <span>Real-Time Notifications</span>
                </div>
                <button
                  onClick={() => setUnreadCount(0)}
                  className="text-[11px] font-bold text-blue-600 hover:underline"
                >
                  Mark read
                </button>
              </div>

              <div className="mt-3 space-y-2 max-h-60 overflow-y-auto">
                {initialNotifications.slice(0, 3).map((item) => (
                  <div
                    key={item.id}
                    className="p-2.5 rounded-xl bg-slate-50 border border-slate-100 text-xs"
                  >
                    <p className="font-extrabold text-slate-800">{item.title}</p>
                    <p className="text-[11px] text-slate-500 mt-0.5">{item.description}</p>
                    <span className="text-[10px] font-bold text-slate-400 mt-1 block">
                      {item.time}
                    </span>
                  </div>
                ))}
              </div>

              <div className="mt-3 pt-2 border-t border-slate-100 text-center">
                <button
                  onClick={() => setShowNotifications(false)}
                  className="w-full text-xs font-bold text-slate-600 hover:text-slate-900 py-1"
                >
                  Close Menu
                </button>
              </div>
            </div>
          )}
        </div>

        {/* User Profile */}
        <div className="flex items-center gap-3 pl-2 sm:border-l border-slate-200">
          <div className="h-10 w-10 rounded-xl bg-gradient-to-tr from-blue-600 via-indigo-600 to-purple-600 flex items-center justify-center text-white font-black text-xs shadow-md ring-2 ring-blue-500/20">
            AM
          </div>
          <div className="hidden md:block text-left">
            <p className="text-xs font-extrabold text-slate-900 leading-tight">Alex Morgan</p>
            <p className="text-[10px] font-semibold text-slate-400">General Store GM</p>
          </div>
        </div>
      </div>
    </header>
  );
}

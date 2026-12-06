import React, { useState } from 'react';
import {
  TrendingUp,
  Camera,
  Users,
  Bot,
  FileText,
  Settings,
  ArrowLeft,
  Sparkles,
  ShieldCheck,
  CheckCircle2,
  Scan,
  Send,
  Download,
  Sliders
} from 'lucide-react';

const moduleConfigs = {
  sales: {
    title: 'Sales Analytics Intelligence',
    subtitle: 'Deep dive store revenues, gross margins, basket sizes, and cashier velocity',
    icon: TrendingUp,
    badge: 'Analytics Engine Ready',
    color: 'from-blue-600 via-indigo-600 to-purple-600',
    iconColor: 'text-blue-500 bg-blue-50',
    stats: [
      { label: 'Weekly Gross Sales', val: '$148,450.00' },
      { label: 'Avg Margin %', val: '24.8%' },
      { label: 'POS Transactions', val: '4,280' }
    ],
    features: [
      'Hourly, daily, weekly, and monthly sales breakdowns',
      'Average order value (AOV) and gross margin calculations',
      'Exportable POS receipt records and payment gateway reconciliations'
    ]
  },
  'image-analytics': {
    title: 'Image & Computer Vision AI',
    subtitle: '18 CCTV feeds analyzing shelf stockout gaps, footfall heatmaps, and cart tracking',
    icon: Camera,
    badge: '18/18 Camera Feeds Active',
    color: 'from-purple-600 via-violet-600 to-indigo-700',
    iconColor: 'text-purple-500 bg-purple-50',
    stats: [
      { label: 'Active Camera Feeds', val: '18 / 18 Online' },
      { label: 'Shelf Stock Out Alerts', val: '2 Aisle Gaps' },
      { label: 'Customer Detection Rate', val: '99.4%' }
    ],
    features: [
      'Real-time CCTV feed frame analysis',
      'Empty shelf / low-stock object detection',
      'Store aisle foot-traffic heatmaps and customer journey tracking'
    ]
  },
  queue: {
    title: 'Smart Queue Management',
    subtitle: 'Computer vision assisted cashier queue balancing and customer wait-time mitigation',
    icon: Users,
    badge: 'Active Load Balancer',
    color: 'from-amber-500 via-orange-600 to-rose-600',
    iconColor: 'text-amber-500 bg-amber-50',
    stats: [
      { label: 'Active Counters', val: '8 / 10 Active' },
      { label: 'Avg Customer Wait', val: '1.8 mins' },
      { label: 'Current Congested Lanes', val: '1 Lane (C-04)' }
    ],
    features: [
      'Real-time queue depth detection using camera sensors',
      'Automated cashier alert when queue exceeds 5 customers',
      'Dynamic signage guidance to route shoppers to shortest line'
    ]
  },
  chatbot: {
    title: 'VisionDesk AI Chatbot & Copilot',
    subtitle: 'Conversational assistant for supermarket store managers, supervisors, and cashiers',
    icon: Bot,
    badge: 'Retail NLP Model',
    color: 'from-cyan-500 via-blue-600 to-indigo-700',
    iconColor: 'text-cyan-500 bg-cyan-50',
    stats: [
      { label: 'Assistant Model', val: 'VisionDesk LLM' },
      { label: 'Query Response', val: '<350ms' },
      { label: 'Knowledge Base', val: 'POS + Inventory' }
    ],
    features: [
      'Ask questions like: "What was our highest selling item between 2 PM and 4 PM?"',
      'Predict stock shortages for the upcoming weekend',
      'Draft instant restocking and staffing schedules'
    ]
  },
  reports: {
    title: 'Executive Store Reports',
    subtitle: 'Generate and export automated PDF, CSV, and Excel operational audits',
    icon: FileText,
    badge: 'Export Engine Ready',
    color: 'from-pink-500 via-rose-600 to-purple-700',
    iconColor: 'text-pink-500 bg-pink-50',
    stats: [
      { label: 'Daily Reports', val: 'Ready for Export' },
      { label: 'Weekly Rollup', val: 'Completed' },
      { label: 'Shrinkage Audit', val: '0.4% Loss Rate' }
    ],
    features: [
      'Daily end-of-day store closing audit report',
      'Inventory shrinkage and perishable goods wastage summaries',
      'Cashier efficiency and scanning speed performance'
    ]
  },
  settings: {
    title: 'System & Branch Settings',
    subtitle: 'Manage supermarket branch configurations, camera bindings, and staff credentials',
    icon: Settings,
    badge: 'Admin Access',
    color: 'from-slate-700 via-indigo-900 to-slate-900',
    iconColor: 'text-slate-600 bg-slate-100',
    stats: [
      { label: 'Store Branch', val: 'Downtown #104' },
      { label: 'Role', val: 'General Store GM' },
      { label: 'API Connection', val: 'Mock Data Mode' }
    ],
    features: [
      'Store branch profile and billing counter IP mappings',
      'AI Vision detection thresholds and sensitivity tuning',
      'Role-based access control (Manager, Supervisor, Cashier)'
    ]
  }
};

export default function PlaceholderView({ tabId, onBackToDashboard }) {
  const [chatInput, setChatInput] = useState('');
  const [chatMessages, setChatMessages] = useState([
    { sender: 'ai', text: 'Hello Alex! I am your VisionDesk AI Supermarket Copilot. How can I help with store operations today?' }
  ]);

  const current = moduleConfigs[tabId] || moduleConfigs.sales;
  const Icon = current.icon;

  const handleSendMessage = (e) => {
    e.preventDefault();
    if (!chatInput.trim()) return;

    const userMsg = chatInput;
    setChatMessages((prev) => [...prev, { sender: 'user', text: userMsg }]);
    setChatInput('');

    setTimeout(() => {
      setChatMessages((prev) => [
        ...prev,
        {
          sender: 'ai',
          text: `Sample Copilot response: Based on today's store data, Counter 05 is currently the fastest checkout lane (50 items/min), and Organic Whole Milk is your top selling SKU ($5,680 revenue).`
        }
      ]);
    }, 600);
  };

  return (
    <div className="space-y-6">
      {/* Back button */}
      <div>
        <button
          onClick={onBackToDashboard}
          className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2 text-xs font-bold text-slate-700 shadow-2xs hover:bg-slate-50 hover:text-slate-900 transition"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Dashboard
        </button>
      </div>

      {/* Main Module Card */}
      <div className="overflow-hidden rounded-3xl border border-slate-200/80 bg-white shadow-sm">
        {/* Module Header with Vibrant Gradient Banner */}
        <div className={`bg-gradient-to-r ${current.color} p-6 sm:p-10 text-white relative`}>
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 relative z-10">
            <div className="flex items-center gap-4">
              <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-white/20 backdrop-blur-md ring-2 ring-white/30 shadow-lg text-white">
                <Icon className="h-8 w-8" />
              </div>
              <div>
                <span className="rounded-full bg-white/25 px-3 py-1 text-xs font-black uppercase tracking-wider text-white">
                  {current.badge}
                </span>
                <h2 className="mt-2 text-2xl sm:text-3xl font-black tracking-tight text-white">
                  {current.title}
                </h2>
                <p className="mt-1 text-xs sm:text-sm text-white/80 max-w-xl">
                  {current.subtitle}
                </p>
              </div>
            </div>

            <button
              onClick={onBackToDashboard}
              className="rounded-xl bg-white px-5 py-2.5 text-xs font-extrabold text-slate-900 shadow-md hover:bg-slate-50 transition active:scale-95 self-start sm:self-auto"
            >
              Return to Dashboard
            </button>
          </div>
        </div>

        {/* Quick Sample Stats Bar */}
        <div className="grid grid-cols-1 sm:grid-cols-3 divide-y sm:divide-y-0 sm:divide-x divide-slate-100 border-b border-slate-100 bg-slate-50/60 p-4">
          {current.stats.map((st, i) => (
            <div key={i} className="p-3 text-center sm:text-left">
              <span className="text-[10px] font-extrabold uppercase tracking-wider text-slate-400">
                {st.label}
              </span>
              <p className="text-lg font-black text-slate-900 mt-0.5">{st.val}</p>
            </div>
          ))}
        </div>

        {/* Interactive Feature Preview / Content */}
        <div className="p-6 sm:p-10">
          {tabId === 'chatbot' ? (
            /* Interactive Chatbot Preview */
            <div className="max-w-2xl mx-auto rounded-2xl border border-slate-200 bg-slate-50/50 p-4 shadow-inner">
              <div className="flex items-center gap-2 pb-3 border-b border-slate-200 text-xs font-bold text-slate-700">
                <Bot className="h-4 w-4 text-cyan-600" />
                <span>Live Supermarket Copilot Demonstration</span>
              </div>

              <div className="mt-4 space-y-3 max-h-64 overflow-y-auto pr-2">
                {chatMessages.map((msg, i) => (
                  <div
                    key={i}
                    className={`flex ${msg.sender === 'user' ? 'justify-end' : 'justify-start'}`}
                  >
                    <div
                      className={`max-w-[85%] rounded-2xl px-4 py-2.5 text-xs font-medium leading-relaxed ${
                        msg.sender === 'user'
                          ? 'bg-blue-600 text-white shadow-sm'
                          : 'bg-white text-slate-800 border border-slate-200 shadow-xs'
                      }`}
                    >
                      {msg.text}
                    </div>
                  </div>
                ))}
              </div>

              <form onSubmit={handleSendMessage} className="mt-4 flex gap-2">
                <input
                  type="text"
                  value={chatInput}
                  onChange={(e) => setChatInput(e.target.value)}
                  placeholder="Ask VisionDesk AI about store queues, stock, or sales..."
                  className="flex-1 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-medium text-slate-800 focus:border-blue-500 focus:outline-none"
                />
                <button
                  type="submit"
                  className="rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 px-4 py-2 text-xs font-bold text-white shadow-sm hover:from-cyan-700 hover:to-blue-700 transition"
                >
                  <Send className="h-3.5 w-3.5" />
                </button>
              </form>
            </div>
          ) : (
            /* Feature Roadmap Checklist */
            <div className="max-w-2xl mx-auto space-y-4">
              <h3 className="text-xs font-black uppercase tracking-wider text-slate-400">
                Module Foundation Capabilities
              </h3>
              <div className="space-y-3">
                {current.features.map((feat, idx) => (
                  <div
                    key={idx}
                    className="flex items-start gap-3 rounded-xl border border-slate-100 bg-slate-50/80 p-3.5 text-xs text-slate-800 font-semibold"
                  >
                    <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-md bg-emerald-100 text-emerald-700 font-bold text-[10px]">
                      ✓
                    </span>
                    <span>{feat}</span>
                  </div>
                ))}
              </div>

              <div className="pt-4 flex items-center justify-center gap-3">
                <button
                  onClick={onBackToDashboard}
                  className="rounded-xl bg-gradient-to-r from-blue-600 to-indigo-600 px-6 py-2.5 text-xs font-bold text-white shadow-md hover:from-blue-700 hover:to-indigo-700 transition"
                >
                  Back to Dashboard
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

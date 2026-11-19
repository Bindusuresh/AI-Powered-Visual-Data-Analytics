import React, { useState } from 'react';
import Sidebar from './components/Sidebar';
import Navbar from './components/Navbar';
import DashboardHome from './components/DashboardHome';
import PlaceholderView from './components/PlaceholderView';

export default function App() {
  const [currentTab, setCurrentTab] = useState('dashboard');
  const [mobileOpen, setMobileOpen] = useState(false);

  // Map tab IDs to human-readable titles
  const tabNames = {
    dashboard: 'Supermarket Intelligence Dashboard',
    sales: 'Sales Analytics',
    'image-analytics': 'Image & Vision Analytics',
    queue: 'Smart Queue Management',
    chatbot: 'AI Supermarket Chatbot',
    reports: 'Store Analytics Reports',
    settings: 'System & Branch Settings'
  };

  return (
    <div className="flex min-h-screen bg-slate-50 text-slate-800 font-sans">
      {/* Sidebar Navigation */}
      <Sidebar
        currentTab={currentTab}
        setCurrentTab={setCurrentTab}
        mobileOpen={mobileOpen}
        setMobileOpen={setMobileOpen}
      />

      {/* Main Content Area */}
      <div className="flex flex-1 flex-col overflow-hidden">
        {/* Top Navbar */}
        <Navbar
          onOpenMobileSidebar={() => setMobileOpen(true)}
          activeTabName={tabNames[currentTab] || 'Dashboard'}
        />

        {/* Page Body */}
        <main className="flex-1 overflow-y-auto px-4 py-6 sm:px-8">
          <div className="mx-auto max-w-7xl">
            {currentTab === 'dashboard' ? (
              <DashboardHome onNavigateTab={(tab) => setCurrentTab(tab)} />
            ) : (
              <PlaceholderView
                tabId={currentTab}
                onBackToDashboard={() => setCurrentTab('dashboard')}
              />
            )}
          </div>
        </main>

        {/* Minimal Footer */}
        <footer className="border-t border-slate-200 bg-white/70 py-4 px-8 text-center text-xs text-slate-400">
          <p>© 2026 VisionDesk AI – Smart Supermarket Intelligence and Management System. Frontend Foundation.</p>
        </footer>
      </div>
    </div>
  );
}


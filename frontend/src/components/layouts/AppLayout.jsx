import React, { useState } from 'react';
import { Outlet } from 'react-router-dom';
import { CheckCircle2, AlertCircle, Info } from 'lucide-react';
import { Sidebar } from '../navigation/Sidebar';
import { Header } from '../navigation/Header';
import { useApp } from '../../context/AppContext';

export function AppLayout() {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const { toast } = useApp();

  return (
    <div className="flex min-h-screen bg-surface-bg text-ink">
      <Sidebar
        collapsed={collapsed}
        setCollapsed={setCollapsed}
        mobileOpen={mobileOpen}
        setMobileOpen={setMobileOpen}
      />
      <div className="flex flex-1 flex-col min-w-0">
        <Header onOpenMobileMenu={() => setMobileOpen(true)} />
        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-[1600px] w-full mx-auto">
          <Outlet />
        </main>
        <footer className="border-t border-slate-200/70 bg-white/60 px-6 py-3 text-xs text-ink-subtle flex flex-col sm:flex-row sm:items-center sm:justify-between gap-1">
          <span>NEXGILE – FactoryIQ · Manufacturing Intelligence. Connected Operations. Better Decisions.</span>
          <span>v1.0.0 · Enterprise SaaS Portal</span>
        </footer>
      </div>

      {/* Toast notification */}
      {toast && (
        <div className="fixed bottom-5 right-5 z-[60] flex items-center gap-2.5 rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm font-medium text-ink shadow-dropdown animate-fade-in">
          {toast.tone === 'danger' ? (
            <AlertCircle className="h-4 w-4 text-danger" />
          ) : toast.tone === 'info' ? (
            <Info className="h-4 w-4 text-brand-600" />
          ) : (
            <CheckCircle2 className="h-4 w-4 text-success" />
          )}
          <span>{toast.message}</span>
        </div>
      )}
    </div>
  );
}

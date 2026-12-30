import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  BarChart3,
  Bell,
  ChevronLeft,
  ChevronRight,
  Cpu,
  Factory,
  FileText,
  FolderKanban,
  HelpCircle,
  LayoutDashboard,
  Settings,
  ShieldCheck,
  Truck,
  Wrench,
  X,
} from 'lucide-react';
import { useApp } from '../../context/AppContext';

export const NAV_ITEMS = [
  { key: 'overview', label: 'Overview', to: '/', icon: LayoutDashboard },
  { key: 'projects', label: 'Programs & Projects', to: '/projects', icon: FolderKanban },
  { key: 'production', label: 'Production', to: '/production', icon: Factory },
  { key: 'quality', label: 'Quality & Compliance', to: '/quality', icon: ShieldCheck },
  { key: 'supply-chain', label: 'Supply Chain', to: '/supply-chain', icon: Truck },
  { key: 'after-sales', label: 'After-Sales Service', to: '/after-sales', icon: Wrench },
  { key: 'documents', label: 'Documents', to: '/documents', icon: FileText },
  { key: 'analytics', label: 'Analytics & Reports', to: '/analytics', icon: BarChart3 },
];

export const BOTTOM_NAV_ITEMS = [
  { key: 'notifications', label: 'Notifications', to: '/notifications', icon: Bell, showBadge: true },
  { key: 'settings', label: 'Settings', to: '/settings', icon: Settings },
  { key: 'help', label: 'Help & Support', to: '/help', icon: HelpCircle },
];

export function Sidebar({ collapsed, setCollapsed, mobileOpen, setMobileOpen }) {
  const { activeRole, unreadCount } = useApp();
  const visibleItems = NAV_ITEMS.filter((item) => activeRole.navKeys.includes(item.key));

  const renderContent = (isMobile = false) => (
    <div className="flex h-full flex-col bg-navy-900 text-slate-300 select-none">
      {/* Brand header */}
      <div className={`flex h-16 items-center border-b border-white/10 ${collapsed && !isMobile ? 'justify-center px-2' : 'justify-between px-4'}`}>
        <div className="flex items-center gap-2.5 overflow-hidden">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-brand-600 text-white shadow-sm">
            <Cpu className="h-5 w-5" />
          </div>
          {(!collapsed || isMobile) && (
            <div className="leading-tight">
              <div className="text-[13px] font-extrabold tracking-widest text-white">NEXGILE</div>
              <div className="text-[11px] font-medium text-blue-300">FactoryIQ</div>
            </div>
          )}
        </div>
        {isMobile ? (
          <button onClick={() => setMobileOpen(false)} className="rounded-lg p-1.5 text-slate-400 hover:bg-white/10 hover:text-white">
            <X className="h-5 w-5" />
          </button>
        ) : (
          !collapsed && (
            <button
              onClick={() => setCollapsed(true)}
              title="Collapse sidebar"
              className="rounded-lg p-1.5 text-slate-400 transition hover:bg-white/10 hover:text-white"
            >
              <ChevronLeft className="h-4 w-4" />
            </button>
          )
        )}
      </div>

      {/* Expand button when collapsed */}
      {collapsed && !isMobile && (
        <button
          onClick={() => setCollapsed(false)}
          title="Expand sidebar"
          className="mx-auto mt-3 flex h-7 w-7 items-center justify-center rounded-lg border border-white/10 text-slate-400 transition hover:bg-white/10 hover:text-white"
        >
          <ChevronRight className="h-4 w-4" />
        </button>
      )}

      {/* Main navigation */}
      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
        {(!collapsed || isMobile) && (
          <p className="mb-2 px-2.5 text-[10px] font-semibold uppercase tracking-widest text-slate-500">
            Operations
          </p>
        )}
        {visibleItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.key}
              to={item.to}
              end={item.to === '/'}
              onClick={() => isMobile && setMobileOpen(false)}
              title={collapsed && !isMobile ? item.label : undefined}
              className={({ isActive }) =>
                `group relative flex items-center gap-3 rounded-lg px-2.5 py-2.5 text-sm font-medium transition-all ${
                  collapsed && !isMobile ? 'justify-center' : ''
                } ${
                  isActive
                    ? 'bg-brand-600 text-white shadow-sm'
                    : 'text-slate-300 hover:bg-white/10 hover:text-white'
                }`
              }
            >
              <Icon className="h-[18px] w-[18px] shrink-0" />
              {(!collapsed || isMobile) && <span className="truncate">{item.label}</span>}
            </NavLink>
          );
        })}
      </nav>

      {/* Bottom navigation */}
      <div className="border-t border-white/10 px-3 py-3 space-y-1">
        {BOTTOM_NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.key}
              to={item.to}
              onClick={() => isMobile && setMobileOpen(false)}
              title={collapsed && !isMobile ? item.label : undefined}
              className={({ isActive }) =>
                `relative flex items-center gap-3 rounded-lg px-2.5 py-2 text-sm font-medium transition-all ${
                  collapsed && !isMobile ? 'justify-center' : ''
                } ${
                  isActive
                    ? 'bg-white/15 text-white'
                    : 'text-slate-400 hover:bg-white/10 hover:text-white'
                }`
              }
            >
              <Icon className="h-[18px] w-[18px] shrink-0" />
              {(!collapsed || isMobile) && <span className="flex-1 truncate">{item.label}</span>}
              {item.showBadge && unreadCount > 0 && (
                <span
                  className={`flex h-5 min-w-[20px] items-center justify-center rounded-full bg-danger px-1.5 text-[10px] font-bold text-white ${
                    collapsed && !isMobile ? 'absolute -right-0.5 -top-0.5 h-4 min-w-[16px] text-[9px]' : ''
                  }`}
                >
                  {unreadCount}
                </span>
              )}
            </NavLink>
          );
        })}
      </div>

      {/* Role tag */}
      {(!collapsed || isMobile) && (
        <div className="mx-3 mb-3 rounded-xl bg-white/5 px-3 py-2.5 border border-white/10">
          <div className="flex items-center justify-between">
            <span className="text-[10px] font-semibold uppercase tracking-wider text-blue-300">
              {activeRole.group} Role
            </span>
            <span className="h-2 w-2 rounded-full bg-emerald-400" />
          </div>
          <p className="mt-0.5 truncate text-xs font-semibold text-white">{activeRole.label}</p>
        </div>
      )}
    </div>
  );

  return (
    <>
      {/* Desktop sidebar */}
      <aside
        className={`hidden lg:block shrink-0 transition-all duration-300 ${
          collapsed ? 'w-[72px]' : 'w-[256px]'
        }`}
      >
        <div className="sticky top-0 h-screen">{renderContent(false)}</div>
      </aside>

      {/* Mobile drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <div className="fixed inset-0 bg-navy-950/55 backdrop-blur-[1px]" onClick={() => setMobileOpen(false)} />
          <div className="relative h-full w-64 max-w-[85vw] shadow-2xl">{renderContent(true)}</div>
        </div>
      )}
    </>
  );
}

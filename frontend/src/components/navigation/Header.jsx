import React, { useEffect, useRef, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import {
  Bell,
  Building2,
  Check,
  ChevronDown,
  ChevronRight,
  LogIn,
  LogOut,
  Menu,
  Search,
  UserCheck,
  Wifi,
  WifiOff,
} from 'lucide-react';
import { useApp } from '../../context/AppContext';
import { Modal } from '../common/UI';

const ROUTE_LABELS = {
  '': 'Overview',
  projects: 'Programs & Projects',
  production: 'Production',
  quality: 'Quality & Compliance',
  'supply-chain': 'Supply Chain',
  'after-sales': 'After-Sales Service',
  documents: 'Documents',
  analytics: 'Analytics & Reports',
  notifications: 'Notifications',
  settings: 'Settings',
  help: 'Help & Support',
};

export function Header({ onOpenMobileMenu }) {
  const {
    roles,
    activeRole,
    setActiveRole,
    organizations,
    selectedOrg,
    setSelectedOrg,
    globalSearch,
    setGlobalSearch,
    unreadCount,
    notifications,
    markNotificationRead,
    markAllNotificationsRead,
    liveConnected,
    liveUser,
    loginToBackend,
    logoutBackend,
    isConnecting,
    apiError,
  } = useApp();

  const location = useLocation();
  const navigate = useNavigate();
  const [notifOpen, setNotifOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const [orgOpen, setOrgOpen] = useState(false);
  const [loginOpen, setLoginOpen] = useState(false);
  const [loginEmail, setLoginEmail] = useState('admin@nexgile.example');
  const [loginPass, setLoginPass] = useState('FactoryIQ@2026');

  const notifRef = useRef(null);
  const profileRef = useRef(null);
  const orgRef = useRef(null);

  useEffect(() => {
    const handleClick = (e) => {
      if (notifRef.current && !notifRef.current.contains(e.target)) setNotifOpen(false);
      if (profileRef.current && !profileRef.current.contains(e.target)) setProfileOpen(false);
      if (orgRef.current && !orgRef.current.contains(e.target)) setOrgOpen(false);
    };
    document.addEventListener('mousedown', handleClick);
    return () => document.removeEventListener('mousedown', handleClick);
  }, []);

  const segments = location.pathname.split('/').filter(Boolean);
  const customerRoles = roles.filter((r) => r.group === 'Customer');
  const internalRoles = roles.filter((r) => r.group === 'Internal');

  const handleLogin = async (e) => {
    e.preventDefault();
    const res = await loginToBackend(loginEmail, loginPass);
    if (res.ok) setLoginOpen(false);
  };

  return (
    <>
      <header className="sticky top-0 z-30 flex h-16 items-center justify-between gap-4 border-b border-slate-200/80 bg-white/95 px-4 backdrop-blur-sm lg:px-6">
        {/* Left: mobile menu + breadcrumbs */}
        <div className="flex items-center gap-3 min-w-0">
          <button
            onClick={onOpenMobileMenu}
            className="rounded-lg p-2 text-ink-muted hover:bg-slate-100 hover:text-ink lg:hidden"
          >
            <Menu className="h-5 w-5" />
          </button>

          <nav className="hidden sm:flex items-center gap-1.5 text-sm min-w-0">
            <Link to="/" className="text-ink-subtle hover:text-ink transition font-medium">
              FactoryIQ
            </Link>
            {segments.length === 0 ? (
              <>
                <ChevronRight className="h-3.5 w-3.5 text-slate-300" />
                <span className="font-semibold text-ink">Overview</span>
              </>
            ) : (
              segments.map((seg, i) => (
                <React.Fragment key={seg + i}>
                  <ChevronRight className="h-3.5 w-3.5 text-slate-300 shrink-0" />
                  <span
                    className={`truncate ${
                      i === segments.length - 1 ? 'font-semibold text-ink' : 'text-ink-muted'
                    }`}
                  >
                    {ROUTE_LABELS[seg] || seg}
                  </span>
                </React.Fragment>
              ))
            )}
          </nav>
        </div>

        {/* Center: Global Search */}
        <div className="hidden md:flex flex-1 max-w-md relative">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-subtle" />
          <input
            type="text"
            value={globalSearch}
            onChange={(e) => setGlobalSearch(e.target.value)}
            placeholder="Search projects, NCRs, work orders, POs, documents..."
            className="w-full rounded-lg border border-slate-200 bg-slate-50/70 py-1.5 pl-9 pr-3 text-sm text-ink placeholder:text-ink-subtle transition focus:border-brand-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-brand-500/15"
          />
        </div>

        {/* Right: Org selector, live indicator, notifications, profile */}
        <div className="flex items-center gap-2 sm:gap-3">
          {/* API Live badge */}
          <button
            onClick={() => setLoginOpen(true)}
            title={liveConnected ? 'Connected to live Django API' : 'Demo mode — click to connect Django API'}
            className={`hidden xl:inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-[11px] font-semibold transition ${
              liveConnected
                ? 'border-emerald-200 bg-emerald-50 text-emerald-700'
                : 'border-slate-200 bg-slate-50 text-ink-muted hover:border-brand-300 hover:text-brand-700'
            }`}
          >
            {liveConnected ? <Wifi className="h-3 w-3" /> : <WifiOff className="h-3 w-3" />}
            {liveConnected ? 'API Live' : 'Demo Mode'}
          </button>

          {/* Org Selector */}
          <div className="relative" ref={orgRef}>
            <button
              onClick={() => setOrgOpen((v) => !v)}
              className="hidden sm:inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-medium text-ink transition hover:bg-slate-50"
            >
              <Building2 className="h-3.5 w-3.5 text-ink-subtle" />
              <span className="max-w-[130px] truncate">{selectedOrg.name}</span>
              <ChevronDown className="h-3.5 w-3.5 text-ink-subtle" />
            </button>
            {orgOpen && (
              <div className="absolute right-0 mt-2 w-60 rounded-xl border border-slate-200 bg-white p-1.5 shadow-dropdown z-40">
                <p className="px-2.5 py-1.5 text-[10px] font-semibold uppercase tracking-wider text-ink-subtle">
                  Customer / Organization
                </p>
                {organizations.map((org) => (
                  <button
                    key={org.id}
                    onClick={() => {
                      setSelectedOrg(org);
                      setOrgOpen(false);
                    }}
                    className="flex w-full items-center justify-between rounded-lg px-2.5 py-2 text-left text-xs font-medium text-ink transition hover:bg-slate-50"
                  >
                    <span className="truncate">{org.name}</span>
                    {selectedOrg.id === org.id && <Check className="h-3.5 w-3.5 text-brand-600" />}
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Notifications */}
          <div className="relative" ref={notifRef}>
            <button
              onClick={() => setNotifOpen((v) => !v)}
              className="relative flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 bg-white text-ink-muted transition hover:bg-slate-50 hover:text-ink"
            >
              <Bell className="h-4 w-4" />
              {unreadCount > 0 && (
                <span className="absolute -right-1 -top-1 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-danger px-1 text-[10px] font-bold text-white ring-2 ring-white">
                  {unreadCount}
                </span>
              )}
            </button>
            {notifOpen && (
              <div className="absolute right-0 mt-2 w-80 sm:w-96 rounded-xl border border-slate-200 bg-white shadow-dropdown z-40 overflow-hidden">
                <div className="flex items-center justify-between border-b border-slate-100 px-4 py-3">
                  <div>
                    <h4 className="text-sm font-semibold text-ink">Notifications</h4>
                    <p className="text-[11px] text-ink-subtle">{unreadCount} unread alerts</p>
                  </div>
                  <button
                    onClick={markAllNotificationsRead}
                    className="text-xs font-medium text-brand-600 hover:text-brand-700"
                  >
                    Mark all read
                  </button>
                </div>
                <div className="max-h-80 divide-y divide-slate-100 overflow-y-auto">
                  {notifications.slice(0, 6).map((n) => (
                    <button
                      key={n.id}
                      onClick={() => markNotificationRead(n.id)}
                      className={`w-full px-4 py-3 text-left transition hover:bg-slate-50 ${
                        !n.read ? 'bg-blue-50/40' : ''
                      }`}
                    >
                      <div className="flex items-start justify-between gap-2">
                        <p className="text-xs font-semibold text-ink">{n.title}</p>
                        {!n.read && <span className="mt-1 h-2 w-2 shrink-0 rounded-full bg-brand-600" />}
                      </div>
                      <p className="mt-0.5 text-[11px] text-ink-muted line-clamp-2">{n.message}</p>
                      <p className="mt-1 text-[10px] text-ink-subtle">{n.time}</p>
                    </button>
                  ))}
                </div>
                <button
                  onClick={() => {
                    setNotifOpen(false);
                    navigate('/notifications');
                  }}
                  className="block w-full border-t border-slate-100 bg-slate-50/60 py-2.5 text-center text-xs font-semibold text-brand-600 hover:bg-slate-50"
                >
                  View all notifications
                </button>
              </div>
            )}
          </div>

          {/* Profile & Demo Role Switcher */}
          <div className="relative" ref={profileRef}>
            <button
              onClick={() => setProfileOpen((v) => !v)}
              className="flex items-center gap-2.5 rounded-lg border border-transparent py-1 pl-1 pr-2 transition hover:border-slate-200 hover:bg-slate-50"
            >
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-navy-900 text-xs font-bold text-white">
                {activeRole.avatarInitials}
              </div>
              <div className="hidden lg:block text-left leading-tight">
                <p className="text-xs font-semibold text-ink">{liveUser?.full_name || activeRole.userName}</p>
                <p className="text-[10px] text-ink-muted">{activeRole.label}</p>
              </div>
              <ChevronDown className="hidden lg:block h-3.5 w-3.5 text-ink-subtle" />
            </button>

            {profileOpen && (
              <div className="absolute right-0 mt-2 w-72 rounded-xl border border-slate-200 bg-white shadow-dropdown z-40 overflow-hidden">
                <div className="border-b border-slate-100 bg-slate-50/60 px-4 py-3">
                  <p className="text-xs font-bold text-ink">{liveUser?.full_name || activeRole.userName}</p>
                  <p className="text-[11px] text-ink-muted">{liveUser?.email || activeRole.email}</p>
                  <span className="mt-1.5 inline-flex items-center gap-1 rounded-full bg-brand-50 px-2 py-0.5 text-[10px] font-semibold text-brand-700">
                    <UserCheck className="h-3 w-3" />
                    {activeRole.group}: {activeRole.label}
                  </span>
                </div>

                <div className="max-h-64 overflow-y-auto p-2">
                  <p className="px-2 py-1 text-[10px] font-semibold uppercase tracking-wider text-ink-subtle">
                    Switch Demo Role — Internal
                  </p>
                  {internalRoles.map((r) => (
                    <button
                      key={r.id}
                      onClick={() => {
                        setActiveRole(r);
                        setProfileOpen(false);
                      }}
                      className={`flex w-full items-center justify-between rounded-lg px-2 py-1.5 text-left text-xs transition ${
                        activeRole.id === r.id ? 'bg-brand-50 font-semibold text-brand-700' : 'text-ink hover:bg-slate-50'
                      }`}
                    >
                      <span>{r.label}</span>
                      {activeRole.id === r.id && <Check className="h-3.5 w-3.5" />}
                    </button>
                  ))}

                  <p className="mt-2 px-2 py-1 text-[10px] font-semibold uppercase tracking-wider text-ink-subtle">
                    Switch Demo Role — Customer
                  </p>
                  {customerRoles.map((r) => (
                    <button
                      key={r.id}
                      onClick={() => {
                        setActiveRole(r);
                        setProfileOpen(false);
                      }}
                      className={`flex w-full items-center justify-between rounded-lg px-2 py-1.5 text-left text-xs transition ${
                        activeRole.id === r.id ? 'bg-brand-50 font-semibold text-brand-700' : 'text-ink hover:bg-slate-50'
                      }`}
                    >
                      <span>{r.label}</span>
                      {activeRole.id === r.id && <Check className="h-3.5 w-3.5" />}
                    </button>
                  ))}
                </div>

                <div className="border-t border-slate-100 p-2">
                  {liveConnected ? (
                    <button
                      onClick={() => {
                        logoutBackend();
                        setProfileOpen(false);
                      }}
                      className="flex w-full items-center gap-2 rounded-lg px-2.5 py-2 text-xs font-medium text-danger hover:bg-red-50"
                    >
                      <LogOut className="h-3.5 w-3.5" />
                      Disconnect Django API
                    </button>
                  ) : (
                    <button
                      onClick={() => {
                        setProfileOpen(false);
                        setLoginOpen(true);
                      }}
                      className="flex w-full items-center gap-2 rounded-lg px-2.5 py-2 text-xs font-medium text-brand-600 hover:bg-brand-50"
                    >
                      <LogIn className="h-3.5 w-3.5" />
                      Connect Live Django API (JWT)
                    </button>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>
      </header>

      {/* Django API JWT Login Modal */}
      <Modal
        open={loginOpen}
        onClose={() => setLoginOpen(false)}
        title="Connect to Live Django REST API"
        subtitle="Sign in with a seeded FactoryIQ account to sync live SQLite backend data via JWT."
        size="sm"
      >
        <form onSubmit={handleLogin} className="space-y-4">
          {apiError && (
            <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-700">
              {apiError}
            </div>
          )}
          <div>
            <label className="fiq-label">Email</label>
            <input
              type="email"
              required
              value={loginEmail}
              onChange={(e) => setLoginEmail(e.target.value)}
              className="fiq-input"
            />
          </div>
          <div>
            <label className="fiq-label">Password</label>
            <input
              type="password"
              required
              value={loginPass}
              onChange={(e) => setLoginPass(e.target.value)}
              className="fiq-input"
            />
          </div>
          <div className="rounded-lg bg-slate-50 p-3 text-[11px] text-ink-muted">
            Demo logins (password <code className="font-semibold text-ink">FactoryIQ@2026</code>):
            <br />
            <code>admin@nexgile.example</code> · <code>pm@nexgile.example</code> · <code>buyer@aerodyne.example</code>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setLoginOpen(false)} className="fiq-btn-secondary">
              Cancel
            </button>
            <button type="submit" disabled={isConnecting} className="fiq-btn-primary">
              {isConnecting ? 'Connecting...' : 'Sign In & Sync'}
            </button>
          </div>
        </form>
      </Modal>
    </>
  );
}

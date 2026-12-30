import React from 'react';
import { Bell, BookOpen, Check, CheckCheck, Mail, Server, Shield, UserCheck } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { PageHeader, StatusBadge } from '../components/common/UI';
import { API_BASE_URL } from '../services/api';

export function NotificationsPage() {
  const { notifications, unreadCount, markNotificationRead, markAllNotificationsRead } = useApp();

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Alert Center"
        title="Notifications"
        subtitle={`${unreadCount} unread operational alerts across projects, quality, shipments, and certifications.`}
        actions={
          <button onClick={markAllNotificationsRead} className="fiq-btn-secondary">
            <CheckCheck className="h-4 w-4" />
            Mark All Read
          </button>
        }
      />

      <div className="fiq-card divide-y divide-slate-100 overflow-hidden">
        {notifications.map((n) => (
          <div
            key={n.id}
            className={`flex flex-col gap-3 p-5 sm:flex-row sm:items-center sm:justify-between transition ${
              !n.read ? 'bg-blue-50/35' : ''
            }`}
          >
            <div className="flex items-start gap-3">
              <div className="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-slate-100 text-navy-900">
                <Bell className="h-4 w-4" />
              </div>
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <p className="text-sm font-bold text-ink">{n.title}</p>
                  <StatusBadge status={n.severity} />
                </div>
                <p className="mt-1 text-xs text-ink-muted">{n.message}</p>
                <p className="mt-1 text-[11px] text-ink-subtle">{n.type.replace(/_/g, ' ')} · {n.time}</p>
              </div>
            </div>
            {!n.read && (
              <button onClick={() => markNotificationRead(n.id)} className="fiq-btn-secondary text-xs shrink-0">
                <Check className="h-3.5 w-3.5" />
                Mark read
              </button>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export function SettingsPage() {
  const { roles, activeRole, setActiveRole, liveConnected, liveUser } = useApp();

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Workspace Preferences"
        title="Settings"
        subtitle="Role-based demo preview, API integration status, and portal configuration."
      />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="fiq-card p-6 space-y-4">
          <div className="flex items-center gap-2">
            <Server className="h-5 w-5 text-brand-600" />
            <h2 className="text-base font-bold text-ink">Django Backend Integration</h2>
          </div>
          <div className="rounded-xl bg-slate-50 border border-slate-100 p-4 text-xs space-y-2">
            <p><span className="text-ink-muted">API Base URL:</span> <code className="font-mono font-semibold text-ink">{API_BASE_URL}</code></p>
            <p><span className="text-ink-muted">Connection Status:</span> <StatusBadge status={liveConnected ? 'ACTIVE' : 'PENDING'} label={liveConnected ? 'Connected (JWT)' : 'Demo Mode'} /></p>
            {liveUser && <p><span className="text-ink-muted">Authenticated As:</span> <strong>{liveUser.email}</strong> ({liveUser.role})</p>}
          </div>
          <p className="text-xs text-ink-muted">
            Use the profile menu in the top-right header to sign in with any seeded Django account (password: <code>FactoryIQ@2026</code>) and sync live backend data.
          </p>
        </div>

        <div className="fiq-card p-6 space-y-4">
          <div className="flex items-center gap-2">
            <UserCheck className="h-5 w-5 text-brand-600" />
            <h2 className="text-base font-bold text-ink">Active Demo Role</h2>
          </div>
          <p className="text-xs text-ink-muted">
            Switch roles to preview tailored sidebar navigation and dashboard focus. Actual authorization is enforced by Django REST Framework.
          </p>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 max-h-64 overflow-y-auto pr-1">
            {roles.map((r) => (
              <button
                key={r.id}
                onClick={() => setActiveRole(r)}
                className={`rounded-xl border p-3 text-left transition ${
                  activeRole.id === r.id
                    ? 'border-brand-500 bg-brand-50/70'
                    : 'border-slate-200 hover:bg-slate-50'
                }`}
              >
                <p className="text-[10px] font-semibold uppercase tracking-wider text-ink-subtle">{r.group}</p>
                <p className="text-xs font-bold text-ink">{r.label}</p>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export function HelpPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Portal Assistance"
        title="Help & Support"
        subtitle="Quick references for FactoryIQ workflows, API documentation, and engineering support."
      />
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <div className="fiq-card p-6">
          <BookOpen className="h-6 w-6 text-brand-600 mb-3" />
          <h3 className="text-sm font-bold text-ink">OpenAPI / Swagger Docs</h3>
          <p className="mt-1 text-xs text-ink-muted">Browse all 9 Django REST Framework modules interactively at <code>/api/docs/</code>.</p>
        </div>
        <div className="fiq-card p-6">
          <Shield className="h-6 w-6 text-success mb-3" />
          <h3 className="text-sm font-bold text-ink">Role-Based Access</h3>
          <p className="mt-1 text-xs text-ink-muted">Customer accounts are strictly isolated to their own organization records across all modules.</p>
        </div>
        <div className="fiq-card p-6">
          <Mail className="h-6 w-6 text-navy-900 mb-3" />
          <h3 className="text-sm font-bold text-ink">Platform Support</h3>
          <p className="mt-1 text-xs text-ink-muted">Reach the Nexgile Manufacturing Operations desk at <strong>ops@nexgile.example</strong>.</p>
        </div>
      </div>
    </div>
  );
}

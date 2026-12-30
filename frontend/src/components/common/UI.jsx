import React from 'react';
import { ArrowDownRight, ArrowUpRight, X } from 'lucide-react';

const BADGE_STYLES = {
  // Health & generic statuses
  GREEN: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  ON_TRACK: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  ACTIVE: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  APPROVED: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  COMPLETED: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  CLOSED: 'bg-slate-100 text-slate-700 border-slate-200',
  DELIVERED: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  RECEIVED: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  AVAILABLE: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  IN_STOCK: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  PREFERRED: 'bg-blue-50 text-brand-700 border-blue-200',
  PUBLISHED: 'bg-blue-50 text-brand-700 border-blue-200',

  YELLOW: 'bg-amber-50 text-amber-700 border-amber-200',
  AT_RISK: 'bg-amber-50 text-amber-700 border-amber-200',
  WARNING: 'bg-amber-50 text-amber-700 border-amber-200',
  EXPIRING_SOON: 'bg-amber-50 text-amber-700 border-amber-200',
  LOW_STOCK: 'bg-amber-50 text-amber-700 border-amber-200',
  IN_REVIEW: 'bg-amber-50 text-amber-700 border-amber-200',
  PENDING_APPROVAL: 'bg-amber-50 text-amber-700 border-amber-200',
  PARTIALLY_RECEIVED: 'bg-amber-50 text-amber-700 border-amber-200',
  ON_HOLD: 'bg-amber-50 text-amber-700 border-amber-200',
  UNDER_REVIEW: 'bg-amber-50 text-amber-700 border-amber-200',
  UNDER_INVESTIGATION: 'bg-amber-50 text-amber-700 border-amber-200',
  IDLE: 'bg-amber-50 text-amber-700 border-amber-200',
  PROBATION: 'bg-amber-50 text-amber-700 border-amber-200',
  CUSTOMS: 'bg-amber-50 text-amber-700 border-amber-200',
  MAJOR: 'bg-amber-50 text-amber-700 border-amber-200',
  MEDIUM: 'bg-amber-50 text-amber-700 border-amber-200',

  RED: 'bg-red-50 text-red-700 border-red-200',
  DELAYED: 'bg-red-50 text-red-700 border-red-200',
  CRITICAL: 'bg-red-50 text-red-700 border-red-200',
  OVERDUE: 'bg-red-50 text-red-700 border-red-200',
  OUT_OF_STOCK: 'bg-red-50 text-red-700 border-red-200',
  BACKORDER: 'bg-red-50 text-red-700 border-red-200',
  CAPA_REQUIRED: 'bg-red-50 text-red-700 border-red-200',
  HIGH: 'bg-red-50 text-red-700 border-red-200',
  URGENT: 'bg-red-50 text-red-700 border-red-200',
  EXPIRED: 'bg-red-50 text-red-700 border-red-200',

  IN_PROGRESS: 'bg-blue-50 text-brand-700 border-blue-200',
  IN_TRANSIT: 'bg-blue-50 text-brand-700 border-blue-200',
  RELEASED: 'bg-blue-50 text-brand-700 border-blue-200',
  REPAIRING: 'bg-blue-50 text-brand-700 border-blue-200',
  PRODUCTION: 'bg-blue-50 text-brand-700 border-blue-200',
  NPI: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  R_AND_D: 'bg-slate-100 text-slate-700 border-slate-200',
  'R&D': 'bg-slate-100 text-slate-700 border-slate-200',
  OPEN: 'bg-blue-50 text-brand-700 border-blue-200',
  SUBMITTED: 'bg-blue-50 text-brand-700 border-blue-200',
  REQUESTED: 'bg-blue-50 text-brand-700 border-blue-200',
  PLANNED: 'bg-slate-100 text-slate-700 border-slate-200',
  PENDING: 'bg-slate-100 text-slate-600 border-slate-200',
  MAINTENANCE: 'bg-amber-50 text-amber-700 border-amber-200',
  MINOR: 'bg-slate-100 text-slate-700 border-slate-200',
  SUPERSEDED: 'bg-slate-100 text-slate-500 border-slate-200',
  INFO: 'bg-blue-50 text-brand-700 border-blue-200',
};

const LABEL_MAP = {
  GREEN: 'On Track',
  YELLOW: 'At Risk',
  RED: 'Delayed',
  R_AND_D: 'R&D',
};

export function StatusBadge({ status, label }) {
  const key = String(status || '').toUpperCase();
  const cls = BADGE_STYLES[key] || BADGE_STYLES[status] || 'bg-slate-100 text-slate-700 border-slate-200';
  const text = label || LABEL_MAP[key] || String(status || '').replace(/_/g, ' ');
  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold tracking-wide ${cls}`}>
      <span className="h-1.5 w-1.5 rounded-full bg-current opacity-80" />
      {text}
    </span>
  );
}

export function PageHeader({ title, subtitle, actions, eyebrow }) {
  return (
    <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
      <div>
        {eyebrow && (
          <p className="mb-1 text-xs font-semibold uppercase tracking-wider text-brand-600">
            {eyebrow}
          </p>
        )}
        <h1 className="text-2xl font-bold tracking-tight text-ink">{title}</h1>
        {subtitle && <p className="mt-1 text-sm text-ink-muted">{subtitle}</p>}
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2.5">{actions}</div>}
    </div>
  );
}

export function KpiCard({ title, value, subtitle, delta, deltaPositive = true, icon: Icon, accent = 'blue' }) {
  const accentMap = {
    blue: 'bg-blue-50 text-brand-600',
    navy: 'bg-navy-50 text-navy-900',
    green: 'bg-emerald-50 text-emerald-600',
    amber: 'bg-amber-50 text-amber-600',
    red: 'bg-red-50 text-red-600',
    indigo: 'bg-indigo-50 text-indigo-600',
  };

  return (
    <div className="fiq-card-hover p-5 flex flex-col justify-between">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-xs font-medium text-ink-muted">{title}</p>
          <p className="mt-2 text-2xl font-bold tracking-tight text-ink">{value}</p>
        </div>
        {Icon && (
          <div className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-xl ${accentMap[accent] || accentMap.blue}`}>
            <Icon className="h-5 w-5" />
          </div>
        )}
      </div>
      <div className="mt-3 flex items-center justify-between gap-2 text-xs">
        <span className="text-ink-subtle truncate">{subtitle}</span>
        {delta && (
          <span
            className={`inline-flex shrink-0 items-center gap-0.5 font-semibold ${
              deltaPositive ? 'text-emerald-600' : 'text-red-600'
            }`}
          >
            {deltaPositive ? <ArrowUpRight className="h-3.5 w-3.5" /> : <ArrowDownRight className="h-3.5 w-3.5" />}
            {delta}
          </span>
        )}
      </div>
    </div>
  );
}

export function ProgressBar({ value = 0, tone = 'blue', showLabel = false, height = 'h-2' }) {
  const colors = {
    blue: 'bg-brand-600',
    green: 'bg-emerald-500',
    amber: 'bg-amber-500',
    red: 'bg-red-500',
    navy: 'bg-navy-900',
  };
  const clamped = Math.max(0, Math.min(100, Number(value || 0)));
  return (
    <div className="flex items-center gap-2.5 w-full">
      <div className={`flex-1 overflow-hidden rounded-full bg-slate-100 ${height}`}>
        <div
          className={`${height} rounded-full transition-all duration-500 ${colors[tone] || colors.blue}`}
          style={{ width: `${clamped}%` }}
        />
      </div>
      {showLabel && <span className="w-9 text-right text-xs font-semibold text-ink-muted">{clamped}%</span>}
    </div>
  );
}

export function Tabs({ tabs, active, onChange }) {
  return (
    <div className="flex items-center gap-1 overflow-x-auto border-b border-slate-200 pb-px">
      {tabs.map((tab) => {
        const isActive = tab.id === active;
        return (
          <button
            key={tab.id}
            onClick={() => onChange(tab.id)}
            className={`relative whitespace-nowrap px-4 py-2.5 text-sm font-medium transition ${
              isActive ? 'text-brand-600' : 'text-ink-muted hover:text-ink'
            }`}
          >
            <span className="inline-flex items-center gap-2">
              {tab.label}
              {tab.count !== undefined && (
                <span
                  className={`rounded-full px-1.5 py-0.5 text-[10px] font-semibold ${
                    isActive ? 'bg-brand-50 text-brand-700' : 'bg-slate-100 text-ink-muted'
                  }`}
                >
                  {tab.count}
                </span>
              )}
            </span>
            {isActive && <span className="absolute bottom-0 left-0 right-0 h-0.5 rounded-full bg-brand-600" />}
          </button>
        );
      })}
    </div>
  );
}

export function Modal({ open, onClose, title, subtitle, children, size = 'md' }) {
  if (!open) return null;
  const sizes = {
    sm: 'max-w-md',
    md: 'max-w-lg',
    lg: 'max-w-2xl',
    xl: 'max-w-4xl',
  };
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="fixed inset-0 bg-navy-950/45 backdrop-blur-[2px]" onClick={onClose} />
      <div className={`relative z-10 w-full ${sizes[size]} max-h-[90vh] flex flex-col rounded-2xl bg-white shadow-dropdown border border-slate-200`}>
        <div className="flex items-start justify-between border-b border-slate-100 px-6 py-4">
          <div>
            <h3 className="text-base font-bold text-ink">{title}</h3>
            {subtitle && <p className="mt-0.5 text-xs text-ink-muted">{subtitle}</p>}
          </div>
          <button
            onClick={onClose}
            className="rounded-lg p-1.5 text-ink-subtle transition hover:bg-slate-100 hover:text-ink"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
        <div className="overflow-y-auto px-6 py-5">{children}</div>
      </div>
    </div>
  );
}

export function EmptyState({ icon: Icon, title, description, action }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-slate-200 bg-slate-50/50 py-12 px-6 text-center">
      {Icon && (
        <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-full bg-white shadow-sm border border-slate-100 text-ink-subtle">
          <Icon className="h-6 w-6" />
        </div>
      )}
      <p className="text-sm font-semibold text-ink">{title}</p>
      {description && <p className="mt-1 max-w-sm text-xs text-ink-muted">{description}</p>}
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

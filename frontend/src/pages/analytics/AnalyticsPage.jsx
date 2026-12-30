import React from 'react';
import { AlertTriangle, BarChart3, Download, Gauge, ShieldCheck, Truck } from 'lucide-react';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { useApp } from '../../context/AppContext';
import { KpiCard, PageHeader, StatusBadge } from '../../components/common/UI';
import { PORTFOLIO_ANALYTICS_SERIES, SHIPMENTS } from '../../data/mockData';
import { exportToCsv } from '../../utils/formatters';

export function AnalyticsPage() {
  const { dateRange, setDateRange, showToast } = useApp();

  const handleExport = () => {
    exportToCsv(`FactoryIQ_Analytics_${dateRange}`, PORTFOLIO_ANALYTICS_SERIES);
    showToast('Analytics KPI dataset exported as CSV.');
  };

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Executive Intelligence"
        title="Analytics & Reports"
        subtitle="Cross-functional portfolio health, OTD, quality trends, capacity utilization, and delivery risk."
        actions={
          <>
            <div className="inline-flex rounded-lg border border-slate-200 bg-white p-1">
              {['30D', '90D', '6M', 'YTD'].map((rng) => (
                <button
                  key={rng}
                  onClick={() => setDateRange(rng)}
                  className={`rounded-md px-3 py-1 text-xs font-semibold transition ${
                    dateRange === rng ? 'bg-navy-900 text-white' : 'text-ink-muted hover:text-ink'
                  }`}
                >
                  {rng}
                </button>
              ))}
            </div>
            <button onClick={handleExport} className="fiq-btn-primary">
              <Download className="h-4 w-4" />
              Export CSV
            </button>
          </>
        }
      />

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard title="Portfolio Health Index" value="88 / 100" subtitle="6 active programs" delta="+3.2%" icon={BarChart3} accent="navy" />
        <KpiCard title="On-Time Delivery" value="95.1%" subtitle="Target: 94.0%" delta="+1.8%" icon={Truck} accent="blue" />
        <KpiCard title="Quality First-Pass Yield" value="97.7%" subtitle="6-month average" delta="+0.6%" icon={ShieldCheck} accent="green" />
        <KpiCard title="Capacity Utilization" value="85.0%" subtitle="Across 3 sites" delta="+2.0%" icon={Gauge} accent="indigo" />
      </div>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <div className="fiq-card p-6">
          <h2 className="text-base font-bold text-ink mb-1">On-Time Delivery & Quality Trends</h2>
          <p className="text-xs text-ink-muted mb-4">6-month rolling KPI comparison ({dateRange})</p>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={PORTFOLIO_ANALYTICS_SERIES}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                <XAxis dataKey="month" tick={{ fill: '#64748B', fontSize: 12 }} axisLine={false} tickLine={false} />
                <YAxis domain={[88, 100]} unit="%" tick={{ fill: '#64748B', fontSize: 12 }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ borderRadius: 10, border: '1px solid #e2e8f0', fontSize: 12 }} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Line type="monotone" dataKey="otd" name="On-Time Delivery %" stroke="#2563EB" strokeWidth={2.5} dot={{ r: 4 }} />
                <Line type="monotone" dataKey="quality" name="Quality FPY %" stroke="#16A34A" strokeWidth={2.5} dot={{ r: 4 }} />
                <Line type="monotone" dataKey="serviceSla" name="Service SLA %" stroke="#F59E0B" strokeWidth={2} dot={{ r: 3 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="fiq-card p-6">
          <h2 className="text-base font-bold text-ink mb-1">Production Capacity Utilization</h2>
          <p className="text-xs text-ink-muted mb-4">Weighted factory floor load across all lines</p>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={PORTFOLIO_ANALYTICS_SERIES}>
                <defs>
                  <linearGradient id="capFill" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#2563EB" stopOpacity={0.22} />
                    <stop offset="95%" stopColor="#2563EB" stopOpacity={0.02} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                <XAxis dataKey="month" tick={{ fill: '#64748B', fontSize: 12 }} axisLine={false} tickLine={false} />
                <YAxis domain={[60, 100]} unit="%" tick={{ fill: '#64748B', fontSize: 12 }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ borderRadius: 10, border: '1px solid #e2e8f0', fontSize: 12 }} />
                <Area type="monotone" dataKey="capacity" name="Capacity %" stroke="#2563EB" strokeWidth={2.5} fill="url(#capFill)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Supply Disruption & Delivery Risk */}
      <div className="fiq-card p-6">
        <div className="flex items-center gap-2 mb-4">
          <AlertTriangle className="h-5 w-5 text-warning" />
          <h2 className="text-base font-bold text-ink">Delivery Risk & Supply Disruption Alerts</h2>
        </div>
        <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
          {SHIPMENTS.map((s) => (
            <div key={s.id} className="flex items-center justify-between rounded-xl border border-slate-100 bg-slate-50/50 p-4">
              <div>
                <p className="text-sm font-semibold text-ink">{s.id} · {s.carrier}</p>
                <p className="text-xs text-ink-muted">{s.origin} → {s.destination} · ETA {s.eta}</p>
                {s.alert && <p className="mt-1 text-xs font-medium text-amber-700">{s.alert}</p>}
              </div>
              <StatusBadge status={s.status} />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

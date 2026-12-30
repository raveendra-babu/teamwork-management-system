import React, { useMemo } from 'react';
import { Link } from 'react-router-dom';
import {
  Activity,
  AlertTriangle,
  Calendar,
  CheckCircle2,
  ClipboardCheck,
  Clock,
  Download,
  FileCheck2,
  FolderKanban,
  Gauge,
  Package,
  ShieldCheck,
  Truck,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { useApp } from '../../context/AppContext';
import { KpiCard, ProgressBar, StatusBadge } from '../../components/common/UI';
import {
  INVENTORY_ITEMS,
  PLANNED_VS_ACTUAL_DATA,
  PURCHASE_ORDERS,
  QUALITY_TREND_DATA,
  RECENT_ACTIVITIES,
  SHIPMENTS,
  UPCOMING_DEADLINES,
} from '../../data/mockData';
import { exportToCsv, formatCurrency, formatDate } from '../../utils/formatters';

const HEALTH_COLORS = {
  GREEN: '#16A34A',
  YELLOW: '#F59E0B',
  RED: '#DC2626',
};

const ACTIVITY_DOT = {
  QUALITY: 'bg-red-500',
  SHIPMENT: 'bg-amber-500',
  DOCUMENT: 'bg-brand-600',
  PROJECT: 'bg-indigo-500',
  PRODUCTION: 'bg-emerald-500',
};

export function OverviewPage() {
  const {
    activeRole,
    selectedOrg,
    dateRange,
    setDateRange,
    projects,
    ncrs,
    documents,
    liveStats,
    showToast,
  } = useApp();

  const scopedProjects = useMemo(() => {
    if (selectedOrg.id === 'all') return projects;
    return projects.filter((p) => p.orgId === selectedOrg.id);
  }, [projects, selectedOrg]);

  const healthData = useMemo(() => {
    const counts = { GREEN: 0, YELLOW: 0, RED: 0 };
    scopedProjects.forEach((p) => {
      counts[p.health] = (counts[p.health] || 0) + 1;
    });
    return [
      { name: 'On Track', key: 'GREEN', value: counts.GREEN, color: HEALTH_COLORS.GREEN },
      { name: 'At Risk', key: 'YELLOW', value: counts.YELLOW, color: HEALTH_COLORS.YELLOW },
      { name: 'Delayed', key: 'RED', value: counts.RED, color: HEALTH_COLORS.RED },
    ];
  }, [scopedProjects]);

  const openNcrs = ncrs.filter((n) => n.status !== 'CLOSED').length;
  const pendingDocs = documents.filter((d) => d.status === 'IN_REVIEW').length;
  const delayedShipments = SHIPMENTS.filter((s) => s.status === 'DELAYED').length;
  const lowStockCount = INVENTORY_ITEMS.filter((i) => i.status !== 'IN_STOCK').length;
  const totalPoValue = PURCHASE_ORDERS.reduce((sum, p) => sum + p.value, 0);

  const handleExport = () => {
    exportToCsv(
      `FactoryIQ_Overview_${dateRange}`,
      scopedProjects.map((p) => ({
        ProjectID: p.id,
        Name: p.name,
        Customer: p.customer,
        Stage: p.stage,
        Health: p.health,
        Progress: `${p.progress}%`,
        TargetDate: p.targetDate,
      }))
    );
    showToast('Executive summary report exported as CSV.');
  };

  return (
    <div className="space-y-6">
      {/* Welcome Section */}
      <div className="flex flex-col gap-4 rounded-2xl border border-slate-200/80 bg-white p-6 shadow-card lg:flex-row lg:items-center lg:justify-between">
        <div>
          <div className="mb-1.5 inline-flex items-center gap-2 rounded-full bg-brand-50 px-2.5 py-0.5 text-[11px] font-semibold text-brand-700">
            <span className="h-1.5 w-1.5 rounded-full bg-brand-600" />
            {activeRole.label} View · {activeRole.focusTag}
          </div>
          <h1 className="text-2xl font-bold tracking-tight text-ink sm:text-[26px]">
            Good morning, Welcome back!
          </h1>
          <p className="mt-1 text-sm text-ink-muted">
            Here's what's happening across your manufacturing operations.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <div className="inline-flex rounded-lg border border-slate-200 bg-slate-50 p-1">
            {['7D', '30D', '90D', 'YTD'].map((rng) => (
              <button
                key={rng}
                onClick={() => setDateRange(rng)}
                className={`rounded-md px-3 py-1.5 text-xs font-semibold transition ${
                  dateRange === rng
                    ? 'bg-white text-ink shadow-sm'
                    : 'text-ink-muted hover:text-ink'
                }`}
              >
                {rng}
              </button>
            ))}
          </div>
          <button onClick={handleExport} className="fiq-btn-primary">
            <Download className="h-4 w-4" />
            Export Report
          </button>
        </div>
      </div>

      {/* 6 KPI Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3 2xl:grid-cols-6">
        <KpiCard
          title="Active Programs"
          value={liveStats?.projects?.total_projects ?? scopedProjects.length}
          subtitle={`${selectedOrg.id === 'all' ? '3 customers' : selectedOrg.name}`}
          delta="+2.4%"
          deltaPositive
          icon={FolderKanban}
          accent="navy"
        />
        <KpiCard
          title="On-Time Delivery"
          value={`${liveStats?.delivery?.on_time_delivery_rate_percent ?? 95.1}%`}
          subtitle="vs 94.0% target"
          delta="+1.8%"
          deltaPositive
          icon={Truck}
          accent="blue"
        />
        <KpiCard
          title="Production Efficiency"
          value={`${liveStats?.production?.attainment_percent ?? 96.4}%`}
          subtitle="Planned vs actual"
          delta="+0.9%"
          deltaPositive
          icon={Gauge}
          accent="indigo"
        />
        <KpiCard
          title="Quality Score"
          value={`${liveStats?.production?.yield_rate_percent ?? 98.2}%`}
          subtitle="First-pass yield"
          delta="+0.4%"
          deltaPositive
          icon={ShieldCheck}
          accent="green"
        />
        <KpiCard
          title="Open NCR Issues"
          value={liveStats?.quality?.open_ncrs ?? openNcrs}
          subtitle="1 critical active"
          delta="-12.5%"
          deltaPositive={false}
          icon={AlertTriangle}
          accent="red"
        />
        <KpiCard
          title="Pending Approvals"
          value={pendingDocs}
          subtitle="ECOs & drawings"
          delta="Due soon"
          deltaPositive
          icon={ClipboardCheck}
          accent="amber"
        />
      </div>

      {/* Row 1: Project Health + Production Performance */}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
        {/* A. Project Health */}
        <div className="fiq-card p-6 xl:col-span-5 flex flex-col">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-base font-bold text-ink">Project Health</h2>
              <p className="text-xs text-ink-muted">Portfolio RAG distribution across active builds</p>
            </div>
            <Link to="/projects" className="text-xs font-semibold text-brand-600 hover:text-brand-700">
              View all →
            </Link>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 items-center flex-1">
            <div className="h-52">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={healthData}
                    cx="50%"
                    cy="50%"
                    innerRadius={56}
                    outerRadius={80}
                    paddingAngle={4}
                    dataKey="value"
                  >
                    {healthData.map((entry) => (
                      <Cell key={entry.key} fill={entry.color} stroke="none" />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      borderRadius: 10,
                      border: '1px solid #e2e8f0',
                      boxShadow: '0 4px 12px rgba(20,36,58,0.08)',
                      fontSize: 12,
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>

            <div className="space-y-4">
              {healthData.map((item) => {
                const pct = scopedProjects.length
                  ? Math.round((item.value / scopedProjects.length) * 100)
                  : 0;
                const tone = item.key === 'GREEN' ? 'green' : item.key === 'YELLOW' ? 'amber' : 'red';
                return (
                  <div key={item.key}>
                    <div className="mb-1.5 flex items-center justify-between text-xs">
                      <span className="flex items-center gap-2 font-semibold text-ink">
                        <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: item.color }} />
                        {item.name}
                      </span>
                      <span className="font-bold text-ink">
                        {item.value} <span className="font-normal text-ink-subtle">({pct}%)</span>
                      </span>
                    </div>
                    <ProgressBar value={pct} tone={tone} height="h-2" />
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* B. Production Performance */}
        <div className="fiq-card p-6 xl:col-span-7">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-base font-bold text-ink">Production Performance</h2>
              <p className="text-xs text-ink-muted">Planned vs actual unit output ({dateRange})</p>
            </div>
            <Link to="/production" className="text-xs font-semibold text-brand-600 hover:text-brand-700">
              Monitor lines →
            </Link>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={PLANNED_VS_ACTUAL_DATA} barGap={6}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                <XAxis dataKey="period" tick={{ fill: '#64748B', fontSize: 12 }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fill: '#64748B', fontSize: 12 }} axisLine={false} tickLine={false} />
                <Tooltip
                  contentStyle={{
                    borderRadius: 10,
                    border: '1px solid #e2e8f0',
                    boxShadow: '0 4px 12px rgba(20,36,58,0.08)',
                    fontSize: 12,
                  }}
                />
                <Legend wrapperStyle={{ fontSize: 12, paddingTop: 8 }} />
                <Bar dataKey="planned" name="Planned Units" fill="#CBD5E1" radius={[6, 6, 0, 0]} maxBarSize={32} />
                <Bar dataKey="actual" name="Actual Output" fill="#2563EB" radius={[6, 6, 0, 0]} maxBarSize={32} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Row 2: Quality Analytics + Supply Chain Overview */}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
        {/* C. Quality Analytics */}
        <div className="fiq-card p-6 xl:col-span-7">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-base font-bold text-ink">Quality Analytics</h2>
              <p className="text-xs text-ink-muted">Defect rate & rework percentage trend</p>
            </div>
            <Link to="/quality" className="text-xs font-semibold text-brand-600 hover:text-brand-700">
              Quality hub →
            </Link>
          </div>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={QUALITY_TREND_DATA}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                <XAxis dataKey="month" tick={{ fill: '#64748B', fontSize: 12 }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fill: '#64748B', fontSize: 12 }} axisLine={false} tickLine={false} unit="%" />
                <Tooltip
                  contentStyle={{
                    borderRadius: 10,
                    border: '1px solid #e2e8f0',
                    boxShadow: '0 4px 12px rgba(20,36,58,0.08)',
                    fontSize: 12,
                  }}
                />
                <Legend wrapperStyle={{ fontSize: 12, paddingTop: 8 }} />
                <Line type="monotone" dataKey="defectRate" name="Defect Rate %" stroke="#DC2626" strokeWidth={2.5} dot={{ r: 4 }} />
                <Line type="monotone" dataKey="rework" name="Rework %" stroke="#F59E0B" strokeWidth={2.5} dot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* D. Supply Chain Overview */}
        <div className="fiq-card p-6 xl:col-span-5 flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-base font-bold text-ink">Supply Chain Overview</h2>
                <p className="text-xs text-ink-muted">PO value, inventory readiness & logistics risk</p>
              </div>
              <Link to="/supply-chain" className="text-xs font-semibold text-brand-600 hover:text-brand-700">
                Open →
              </Link>
            </div>

            <div className="grid grid-cols-3 gap-3 mb-5">
              <div className="rounded-xl bg-slate-50 p-3.5 border border-slate-100">
                <p className="text-[11px] font-medium text-ink-muted">Active POs</p>
                <p className="mt-1 text-lg font-bold text-ink">{PURCHASE_ORDERS.length}</p>
                <p className="text-[11px] text-ink-subtle">{formatCurrency(totalPoValue)}</p>
              </div>
              <div className="rounded-xl bg-amber-50/70 p-3.5 border border-amber-100">
                <p className="text-[11px] font-medium text-amber-800">Low / Out Stock</p>
                <p className="mt-1 text-lg font-bold text-amber-700">{lowStockCount}</p>
                <p className="text-[11px] text-amber-700/70">of {INVENTORY_ITEMS.length} SKUs</p>
              </div>
              <div className="rounded-xl bg-red-50/70 p-3.5 border border-red-100">
                <p className="text-[11px] font-medium text-red-800">Delayed Shipments</p>
                <p className="mt-1 text-lg font-bold text-red-700">{delayedShipments}</p>
                <p className="text-[11px] text-red-700/70">Needs action</p>
              </div>
            </div>
          </div>

          <div className="space-y-3">
            {SHIPMENTS.slice(0, 3).map((shp) => (
              <div key={shp.id} className="flex items-center justify-between rounded-lg border border-slate-100 px-3.5 py-2.5 hover:bg-slate-50 transition">
                <div className="flex items-center gap-3 min-w-0">
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-navy-50 text-navy-900">
                    <Package className="h-4 w-4" />
                  </div>
                  <div className="min-w-0">
                    <p className="text-xs font-semibold text-ink truncate">{shp.id} · {shp.carrier}</p>
                    <p className="text-[11px] text-ink-subtle truncate">{shp.origin} → {shp.destination}</p>
                  </div>
                </div>
                <StatusBadge status={shp.status} />
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Row 3: Recent Activities + Upcoming Deadlines */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* E. Recent Activities */}
        <div className="fiq-card p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-ink">Recent Activities</h2>
            <Activity className="h-4 w-4 text-ink-subtle" />
          </div>
          <div className="relative space-y-4 before:absolute before:left-[7px] before:top-2 before:bottom-2 before:w-px before:bg-slate-200">
            {RECENT_ACTIVITIES.map((act) => (
              <div key={act.id} className="relative pl-6">
                <span
                  className={`absolute left-0 top-1.5 h-3.5 w-3.5 rounded-full ring-4 ring-white ${
                    ACTIVITY_DOT[act.category] || 'bg-slate-400'
                  }`}
                />
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="text-sm font-medium text-ink">{act.title}</p>
                    <p className="text-xs text-ink-muted">{act.meta}</p>
                  </div>
                  <span className="shrink-0 text-[11px] text-ink-subtle">{act.time}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* F. Upcoming Deadlines */}
        <div className="fiq-card p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-ink">Upcoming Deadlines</h2>
            <Calendar className="h-4 w-4 text-ink-subtle" />
          </div>
          <div className="space-y-3">
            {UPCOMING_DEADLINES.map((dl) => (
              <div key={dl.id} className="flex items-center justify-between gap-3 rounded-xl border border-slate-100 p-3.5 transition hover:bg-slate-50">
                <div className="flex items-center gap-3 min-w-0">
                  <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-slate-100 text-navy-900">
                    {dl.type === 'CERT' ? (
                      <FileCheck2 className="h-4 w-4" />
                    ) : dl.type === 'QUALITY' ? (
                      <AlertTriangle className="h-4 w-4 text-danger" />
                    ) : dl.type === 'DELIVERY' ? (
                      <Truck className="h-4 w-4 text-brand-600" />
                    ) : (
                      <CheckCircle2 className="h-4 w-4 text-success" />
                    )}
                  </div>
                  <div className="min-w-0">
                    <p className="text-sm font-semibold text-ink truncate">{dl.title}</p>
                    <p className="text-xs text-ink-muted truncate">{dl.subtitle}</p>
                  </div>
                </div>
                <div className="text-right shrink-0">
                  <p className="flex items-center gap-1 text-xs font-semibold text-ink">
                    <Clock className="h-3 w-3 text-ink-subtle" />
                    {formatDate(dl.date)}
                  </p>
                  <div className="mt-1">
                    <StatusBadge status={dl.urgency} />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

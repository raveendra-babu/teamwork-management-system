import React, { useMemo, useState } from 'react';
import { Activity, Factory, Gauge, Layers, ShieldAlert } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { KpiCard, PageHeader, ProgressBar, StatusBadge } from '../../components/common/UI';
import { DataTable } from '../../components/tables/DataTable';
import {
  PLANNED_VS_ACTUAL_DATA,
  PRODUCTION_FACILITIES,
  PRODUCTION_LINES,
  SHIFT_PERFORMANCE,
  WORK_ORDERS,
} from '../../data/mockData';
import { formatDate, formatNumber } from '../../utils/formatters';

export function ProductionPage() {
  const [selectedSite, setSelectedSite] = useState('ALL');

  const lines = useMemo(
    () => (selectedSite === 'ALL' ? PRODUCTION_LINES : PRODUCTION_LINES.filter((l) => l.facility === selectedSite)),
    [selectedSite]
  );

  const workOrders = useMemo(
    () => (selectedSite === 'ALL' ? WORK_ORDERS : WORK_ORDERS.filter((w) => w.facility === selectedSite)),
    [selectedSite]
  );

  const totalPlanned = workOrders.reduce((s, w) => s + w.planned, 0);
  const totalActual = workOrders.reduce((s, w) => s + w.actual, 0);
  const totalScrap = workOrders.reduce((s, w) => s + w.scrap, 0);
  const totalRework = workOrders.reduce((s, w) => s + w.rework, 0);
  const avgUtil = Math.round(lines.reduce((s, l) => s + l.utilization, 0) / Math.max(1, lines.length));
  const yieldPct = totalActual + totalScrap > 0 ? ((totalActual / (totalActual + totalScrap)) * 100).toFixed(1) : '100.0';
  const reworkPct = totalActual > 0 ? ((totalRework / totalActual) * 100).toFixed(2) : '0.00';

  const woCols = [
    { key: 'id', label: 'Work Order', render: (r) => <span className="font-mono text-xs font-semibold text-ink">{r.id}</span> },
    { key: 'name', label: 'Product', render: (r) => <div><p className="font-medium text-ink">{r.name}</p><p className="text-[11px] text-ink-subtle">{r.sku}</p></div> },
    { key: 'facility', label: 'Site' },
    { key: 'line', label: 'Line', render: (r) => <span className="font-mono text-xs">{r.line}</span> },
    { key: 'planned', label: 'Planned', align: 'right', render: (r) => formatNumber(r.planned) },
    { key: 'actual', label: 'Actual', align: 'right', render: (r) => <span className="font-semibold">{formatNumber(r.actual)}</span> },
    {
      key: 'attainment',
      label: 'Attainment',
      render: (r) => <div className="w-24"><ProgressBar value={Math.round((r.actual / r.planned) * 100)} tone={r.status === 'ON_HOLD' ? 'amber' : 'blue'} showLabel /></div>,
    },
    { key: 'due', label: 'Due', render: (r) => <span className="text-xs">{formatDate(r.due)}</span> },
    { key: 'status', label: 'Status', render: (r) => <StatusBadge status={r.status} /> },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Shop-Floor Telemetry"
        title="Production Monitoring"
        subtitle="Real-time factory line status, work-in-progress, yield, rework, and shift performance."
        actions={
          <select
            value={selectedSite}
            onChange={(e) => setSelectedSite(e.target.value)}
            className="fiq-input w-auto font-medium"
          >
            <option value="ALL">All Manufacturing Sites</option>
            {PRODUCTION_FACILITIES.map((f) => (
              <option key={f.id} value={f.name}>{f.name}</option>
            ))}
          </select>
        }
      />

      {/* KPIs */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-5">
        <KpiCard title="Work In Progress" value={formatNumber(totalPlanned - totalActual)} subtitle="Units remaining" icon={Layers} accent="navy" />
        <KpiCard title="Actual Output" value={formatNumber(totalActual)} subtitle={`of ${formatNumber(totalPlanned)} planned`} delta="+4.2%" icon={Factory} accent="blue" />
        <KpiCard title="Production Yield" value={`${yieldPct}%`} subtitle="First-pass output" delta="+0.3%" icon={Activity} accent="green" />
        <KpiCard title="Rework Rate" value={`${reworkPct}%`} subtitle={`${totalRework} units reworked`} delta="-0.2%" deltaPositive={false} icon={ShieldAlert} accent="amber" />
        <KpiCard title="Machine Utilization" value={`${avgUtil}%`} subtitle={`${lines.filter((l) => l.status === 'ACTIVE').length}/${lines.length} lines active`} icon={Gauge} accent="indigo" />
      </div>

      {/* Line status grid */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
        {lines.map((line) => (
          <div key={line.id} className="fiq-card-hover p-5">
            <div className="flex items-start justify-between gap-2 mb-3">
              <div>
                <p className="font-mono text-[11px] text-ink-subtle">{line.id} · {line.type}</p>
                <h3 className="text-sm font-bold text-ink">{line.name}</h3>
                <p className="text-xs text-ink-muted">{line.facility}</p>
              </div>
              <StatusBadge status={line.status} />
            </div>
            <div className="space-y-2.5 text-xs">
              <div>
                <div className="flex justify-between mb-1">
                  <span className="text-ink-muted">Utilization</span>
                  <span className="font-semibold text-ink">{line.utilization}%</span>
                </div>
                <ProgressBar value={line.utilization} tone={line.utilization > 80 ? 'green' : line.utilization > 55 ? 'amber' : 'red'} />
              </div>
              <div className="grid grid-cols-3 gap-2 pt-2 border-t border-slate-100 text-center">
                <div><p className="text-ink-subtle text-[10px]">Output/hr</p><p className="font-bold text-ink">{line.outputHr}/{line.capacityHr}</p></div>
                <div><p className="text-ink-subtle text-[10px]">Yield</p><p className="font-bold text-emerald-600">{line.yield}%</p></div>
                <div><p className="text-ink-subtle text-[10px]">Active WO</p><p className="font-mono text-[11px] font-semibold text-ink">{line.activeWO}</p></div>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Charts: Planned vs Actual + Shift Performance */}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
        <div className="fiq-card p-6 xl:col-span-7">
          <h2 className="text-base font-bold text-ink mb-1">Planned vs Actual Output</h2>
          <p className="text-xs text-ink-muted mb-4">Monthly unit output attainment</p>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={PLANNED_VS_ACTUAL_DATA} barGap={6}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                <XAxis dataKey="period" tick={{ fill: '#64748B', fontSize: 12 }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fill: '#64748B', fontSize: 12 }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ borderRadius: 10, border: '1px solid #e2e8f0', fontSize: 12 }} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Bar dataKey="planned" name="Planned" fill="#CBD5E1" radius={[6, 6, 0, 0]} maxBarSize={32} />
                <Bar dataKey="actual" name="Actual" fill="#2563EB" radius={[6, 6, 0, 0]} maxBarSize={32} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="fiq-card p-6 xl:col-span-5">
          <h2 className="text-base font-bold text-ink mb-1">Shift Performance</h2>
          <p className="text-xs text-ink-muted mb-4">Output, yield, and downtime by shift</p>
          <div className="space-y-4">
            {SHIFT_PERFORMANCE.map((sh) => (
              <div key={sh.shift} className="rounded-xl border border-slate-100 bg-slate-50/60 p-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-bold text-ink">{sh.shift}</span>
                  <span className="text-xs font-semibold text-emerald-600">{sh.yield}% yield</span>
                </div>
                <ProgressBar value={Math.round((sh.output / sh.target) * 100)} tone={sh.output / sh.target >= 0.96 ? 'green' : 'amber'} showLabel />
                <div className="mt-2 flex justify-between text-[11px] text-ink-muted">
                  <span>{formatNumber(sh.output)} / {formatNumber(sh.target)} units</span>
                  <span>Downtime: {sh.downtime}m</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Work Orders Table */}
      <DataTable
        columns={woCols}
        data={workOrders}
        searchPlaceholder="Search work orders by ID, SKU, or product..."
      />
    </div>
  );
}

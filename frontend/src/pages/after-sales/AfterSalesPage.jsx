import React, { useState } from 'react';
import { BellRing, Package, Plus, RotateCcw, Shield, Wrench } from 'lucide-react';
import { useApp } from '../../context/AppContext';
import { KpiCard, Modal, PageHeader, StatusBadge, Tabs } from '../../components/common/UI';
import { DataTable } from '../../components/tables/DataTable';
import { EOL_NOTICES, REPAIR_CASES, SPARE_PARTS, WARRANTY_CLAIMS } from '../../data/mockData';
import { formatCurrency, formatDate } from '../../utils/formatters';

export function AfterSalesPage() {
  const { rmas, addRMA } = useApp();
  const [tab, setTab] = useState('rmas');
  const [createOpen, setCreateOpen] = useState(false);
  const [form, setForm] = useState({
    customer: 'AeroDyne Systems Ltd',
    sku: 'AV-900-PCB',
    serial: '',
    category: 'DEFECT',
    resolution: 'REPAIR',
    description: '',
  });

  const tabs = [
    { id: 'rmas', label: 'RMA Requests', count: rmas.length },
    { id: 'repairs', label: 'Repair Cases', count: REPAIR_CASES.length },
    { id: 'warranties', label: 'Warranty Claims', count: WARRANTY_CLAIMS.length },
    { id: 'spares', label: 'Spare Parts', count: SPARE_PARTS.length },
    { id: 'eol', label: 'EOL Notices', count: EOL_NOTICES.length },
  ];

  const handleSubmit = (e) => {
    e.preventDefault();
    addRMA(form);
    setCreateOpen(false);
    setForm((f) => ({ ...f, serial: '', description: '' }));
  };

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Lifecycle Support"
        title="After-Sales Service"
        subtitle="Manage RMAs, repair bench cases, warranty claims, spare parts catalog, and EOL notices."
        actions={
          <button onClick={() => setCreateOpen(true)} className="fiq-btn-primary">
            <Plus className="h-4 w-4" />
            New RMA Request
          </button>
        }
      />

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard title="Active RMAs" value={rmas.filter((r) => r.status !== 'CLOSED').length} subtitle="In triage / repair" icon={RotateCcw} accent="blue" />
        <KpiCard title="Open Repairs" value={REPAIR_CASES.filter((r) => r.status !== 'COMPLETED').length} subtitle="Bench turnaround 3.2d" icon={Wrench} accent="navy" />
        <KpiCard title="Warranty Claims" value={formatCurrency(WARRANTY_CLAIMS.reduce((s, w) => s + w.amount, 0))} subtitle={`${WARRANTY_CLAIMS.length} total claims`} icon={Shield} accent="green" />
        <KpiCard title="Published EOLs" value={EOL_NOTICES.length} subtitle="Active notices" icon={BellRing} accent="amber" />
      </div>

      <Tabs tabs={tabs} active={tab} onChange={setTab} />

      {tab === 'rmas' && (
        <DataTable
          columns={[
            { key: 'id', label: 'RMA #', render: (r) => <span className="font-mono text-xs font-semibold">{r.id}</span> },
            { key: 'customer', label: 'Customer', render: (r) => <span className="font-semibold text-ink">{r.customer}</span> },
            { key: 'sku', label: 'SKU / Serial', render: (r) => <div><p className="font-mono text-xs">{r.sku}</p><p className="text-[11px] text-ink-subtle">{r.serial}</p></div> },
            { key: 'category', label: 'Category' },
            { key: 'resolution', label: 'Resolution' },
            { key: 'requested', label: 'Requested', render: (r) => formatDate(r.requested) },
            { key: 'status', label: 'Status', render: (r) => <StatusBadge status={r.status} /> },
          ]}
          data={rmas}
        />
      )}

      {tab === 'repairs' && (
        <DataTable
          columns={[
            { key: 'id', label: 'Case #', render: (r) => <span className="font-mono text-xs font-semibold">{r.id}</span> },
            { key: 'rma', label: 'RMA' },
            { key: 'technician', label: 'Technician' },
            { key: 'diagnosis', label: 'Diagnosis' },
            { key: 'laborHours', label: 'Hours', align: 'right' },
            { key: 'cost', label: 'Cost', align: 'right', render: (r) => formatCurrency(r.cost) },
            { key: 'status', label: 'Status', render: (r) => <StatusBadge status={r.status} /> },
          ]}
          data={REPAIR_CASES}
        />
      )}

      {tab === 'warranties' && (
        <DataTable
          columns={[
            { key: 'id', label: 'Claim #', render: (r) => <span className="font-mono text-xs font-semibold">{r.id}</span> },
            { key: 'customer', label: 'Customer' },
            { key: 'sku', label: 'SKU', render: (r) => <span className="font-mono text-xs">{r.sku}</span> },
            { key: 'expiry', label: 'Warranty Expiry', render: (r) => formatDate(r.expiry) },
            { key: 'amount', label: 'Amount', align: 'right', render: (r) => formatCurrency(r.amount) },
            { key: 'status', label: 'Status', render: (r) => <StatusBadge status={r.status} /> },
          ]}
          data={WARRANTY_CLAIMS}
        />
      )}

      {tab === 'spares' && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          {SPARE_PARTS.map((sp) => (
            <div key={sp.sku} className="fiq-card-hover p-5">
              <div className="flex items-start justify-between mb-3">
                <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-slate-100 text-navy-900">
                  <Package className="h-4 w-4" />
                </div>
                <StatusBadge status={sp.status} />
              </div>
              <p className="font-mono text-[11px] text-ink-subtle">{sp.sku}</p>
              <h3 className="text-sm font-bold text-ink mt-0.5">{sp.name}</h3>
              <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3 text-xs">
                <span className="text-ink-muted">Stock: <strong className="text-ink">{sp.stock}</strong></span>
                <span className="font-bold text-ink">{formatCurrency(sp.price)}</span>
              </div>
            </div>
          ))}
        </div>
      )}

      {tab === 'eol' && (
        <div className="space-y-3">
          {EOL_NOTICES.map((e) => (
            <div key={e.id} className="fiq-card p-5 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <span className="font-mono text-xs font-semibold text-brand-600">{e.id}</span>
                  <StatusBadge status={e.status} />
                </div>
                <h3 className="text-base font-bold text-ink">{e.title}</h3>
                <p className="text-xs text-ink-muted mt-0.5">
                  SKU: <strong>{e.sku}</strong> → Replacement: <strong>{e.replacement}</strong>
                </p>
              </div>
              <div className="text-xs sm:text-right shrink-0 space-y-1">
                <p className="text-ink-muted">Last-Time Buy: <strong className="text-ink">{formatDate(e.ltbDate)}</strong></p>
                <p className="text-ink-muted">End of Service: <strong className="text-ink">{formatDate(e.eosDate)}</strong></p>
              </div>
            </div>
          ))}
        </div>
      )}

      <Modal open={createOpen} onClose={() => setCreateOpen(false)} title="Submit RMA Request" size="md">
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="fiq-label">Customer</label>
            <select className="fiq-input" value={form.customer} onChange={(e) => setForm({ ...form, customer: e.target.value })}>
              <option>AeroDyne Systems Ltd</option>
              <option>MedCore Diagnostics Inc</option>
              <option>Apex Robotics Corp</option>
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="fiq-label">Product SKU *</label>
              <input required className="fiq-input" value={form.sku} onChange={(e) => setForm({ ...form, sku: e.target.value })} />
            </div>
            <div>
              <label className="fiq-label">Serial Number *</label>
              <input required className="fiq-input" value={form.serial} onChange={(e) => setForm({ ...form, serial: e.target.value })} placeholder="SN-XXXX" />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="fiq-label">Issue Category</label>
              <select className="fiq-input" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                <option value="DEFECT">Product Defect</option>
                <option value="WARRANTY">Warranty</option>
                <option value="DAMAGE_IN_TRANSIT">Damage in Transit</option>
                <option value="PERFORMANCE">Performance</option>
              </select>
            </div>
            <div>
              <label className="fiq-label">Preferred Resolution</label>
              <select className="fiq-input" value={form.resolution} onChange={(e) => setForm({ ...form, resolution: e.target.value })}>
                <option value="REPAIR">Repair</option>
                <option value="REPLACE">Replace</option>
                <option value="CREDIT">Credit</option>
              </select>
            </div>
          </div>
          <div>
            <label className="fiq-label">Failure Description *</label>
            <textarea required rows={3} className="fiq-input" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setCreateOpen(false)} className="fiq-btn-secondary">Cancel</button>
            <button type="submit" className="fiq-btn-primary">Submit RMA</button>
          </div>
        </form>
      </Modal>
    </div>
  );
}

import React, { useState } from 'react';
import { Award, CheckCircle2, FileWarning, Paperclip, Plus, ShieldCheck } from 'lucide-react';
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { useApp } from '../../context/AppContext';
import { KpiCard, Modal, PageHeader, StatusBadge, Tabs } from '../../components/common/UI';
import { DataTable } from '../../components/tables/DataTable';
import { AUDITS, CAPAS, CERTIFICATIONS, QUALITY_TREND_DATA } from '../../data/mockData';
import { formatDate } from '../../utils/formatters';

export function QualityPage() {
  const { ncrs, addNCR } = useApp();
  const [tab, setTab] = useState('ncrs');
  const [selectedNcr, setSelectedNcr] = useState(null);
  const [createOpen, setCreateOpen] = useState(false);
  const [form, setForm] = useState({
    title: '',
    project: 'PRJ-2026-0001',
    customer: 'AeroDyne Systems Ltd',
    workOrder: 'WO-2026-0001',
    source: 'INTERNAL',
    severity: 'MAJOR',
    affectedQty: 1,
    dueDate: '2027-01-20',
    owner: 'Ananya Iyer',
    description: '',
    rootCause: '',
  });

  const tabs = [
    { id: 'ncrs', label: 'NCR Management', count: ncrs.length },
    { id: 'capa', label: 'CAPA', count: CAPAS.length },
    { id: 'audits', label: 'Audits', count: AUDITS.length },
    { id: 'certs', label: 'Certifications', count: CERTIFICATIONS.length },
    { id: 'spc', label: 'Control Charts & Trends' },
  ];

  const ncrCols = [
    { key: 'id', label: 'NCR #', render: (r) => <span className="font-mono text-xs font-semibold">{r.id}</span> },
    { key: 'title', label: 'Issue Title', render: (r) => <div><p className="font-semibold text-ink">{r.title}</p><p className="text-[11px] text-ink-subtle">{r.project} · {r.customer}</p></div> },
    { key: 'source', label: 'Source' },
    { key: 'severity', label: 'Severity', render: (r) => <StatusBadge status={r.severity} /> },
    { key: 'affectedQty', label: 'Qty', align: 'right' },
    { key: 'owner', label: 'Owner' },
    { key: 'dueDate', label: 'Due', render: (r) => <span className="text-xs">{formatDate(r.dueDate)}</span> },
    { key: 'status', label: 'Status', render: (r) => <StatusBadge status={r.status} /> },
  ];

  const handleCreate = (e) => {
    e.preventDefault();
    addNCR(form);
    setCreateOpen(false);
    setForm((f) => ({ ...f, title: '', description: '', rootCause: '' }));
  };

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="QMS & Compliance"
        title="Quality & Compliance"
        subtitle="Non-conformance tracking, 5-Why root cause, CAPA workflows, audits, and ISO certifications."
        actions={
          <button onClick={() => setCreateOpen(true)} className="fiq-btn-primary">
            <Plus className="h-4 w-4" />
            Log NCR
          </button>
        }
      />

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard title="Open NCRs" value={ncrs.filter((n) => n.status !== 'CLOSED').length} subtitle="1 critical active" icon={FileWarning} accent="red" />
        <KpiCard title="Active CAPAs" value={CAPAS.filter((c) => c.status !== 'CLOSED').length} subtitle="1 overdue" icon={CheckCircle2} accent="amber" />
        <KpiCard title="Avg Audit Score" value="94.5%" subtitle="ISO 9001 internal" delta="+2.1%" icon={ShieldCheck} accent="green" />
        <KpiCard title="Expiring Certs" value={CERTIFICATIONS.filter((c) => c.status === 'EXPIRING_SOON').length} subtitle="Within 30 days" icon={Award} accent="blue" />
      </div>

      <Tabs tabs={tabs} active={tab} onChange={setTab} />

      {tab === 'ncrs' && (
        <DataTable
          columns={ncrCols}
          data={ncrs}
          searchPlaceholder="Search NCRs by number, title, customer..."
          onRowClick={(row) => setSelectedNcr(row)}
        />
      )}

      {tab === 'capa' && (
        <DataTable
          columns={[
            { key: 'id', label: 'CAPA #', render: (r) => <span className="font-mono text-xs font-semibold">{r.id}</span> },
            { key: 'title', label: 'Action Plan', render: (r) => <div><p className="font-semibold text-ink">{r.title}</p><p className="text-[11px] text-ink-subtle">Linked NCR: {r.ncr}</p></div> },
            { key: 'type', label: 'Type' },
            { key: 'owner', label: 'Owner' },
            { key: 'targetDate', label: 'Target Date', render: (r) => formatDate(r.targetDate) },
            { key: 'status', label: 'Status', render: (r) => <StatusBadge status={r.status} /> },
          ]}
          data={CAPAS}
        />
      )}

      {tab === 'audits' && (
        <DataTable
          columns={[
            { key: 'id', label: 'Audit #', render: (r) => <span className="font-mono text-xs font-semibold">{r.id}</span> },
            { key: 'title', label: 'Title', render: (r) => <span className="font-semibold text-ink">{r.title}</span> },
            { key: 'type', label: 'Type' },
            { key: 'facility', label: 'Facility' },
            { key: 'lead', label: 'Lead Auditor' },
            { key: 'date', label: 'Scheduled', render: (r) => formatDate(r.date) },
            { key: 'score', label: 'Score', render: (r) => (r.score ? `${r.score}%` : '—') },
            { key: 'status', label: 'Status', render: (r) => <StatusBadge status={r.status} /> },
          ]}
          data={AUDITS}
        />
      )}

      {tab === 'certs' && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {CERTIFICATIONS.map((c) => (
            <div key={c.id} className="fiq-card-hover p-5">
              <div className="flex items-start justify-between gap-2 mb-3">
                <div>
                  <span className="font-mono text-xs font-bold text-brand-600">{c.standard}</span>
                  <h3 className="text-base font-bold text-ink">{c.name}</h3>
                  <p className="text-xs text-ink-muted">{c.facility} · Issued by {c.issuer}</p>
                </div>
                <StatusBadge status={c.status} />
              </div>
              <div className="flex items-center justify-between border-t border-slate-100 pt-3 text-xs">
                <span className="text-ink-muted">Expires: <strong className="text-ink">{formatDate(c.expiryDate)}</strong></span>
                <span className={`font-semibold ${c.daysLeft <= 30 ? 'text-amber-600' : 'text-emerald-600'}`}>
                  {c.daysLeft} days remaining
                </span>
              </div>
            </div>
          ))}
        </div>
      )}

      {tab === 'spc' && (
        <div className="fiq-card p-6">
          <h3 className="text-base font-bold text-ink mb-1">Statistical Process Control (Defect Rate Control Chart)</h3>
          <p className="text-xs text-ink-muted mb-4">Monthly defect rate vs Upper Control Limit (UCL 3.0%) and Lower Control Limit (LCL 0.5%)</p>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={QUALITY_TREND_DATA}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                <XAxis dataKey="month" tick={{ fill: '#64748B', fontSize: 12 }} axisLine={false} tickLine={false} />
                <YAxis domain={[0, 3.6]} unit="%" tick={{ fill: '#64748B', fontSize: 12 }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ borderRadius: 10, border: '1px solid #e2e8f0', fontSize: 12 }} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <ReferenceLine y={3.0} stroke="#DC2626" strokeDasharray="4 4" label={{ value: 'UCL 3.0%', fill: '#DC2626', fontSize: 11 }} />
                <ReferenceLine y={0.5} stroke="#16A34A" strokeDasharray="4 4" label={{ value: 'LCL 0.5%', fill: '#16A34A', fontSize: 11 }} />
                <Line type="monotone" dataKey="defectRate" name="Defect Rate %" stroke="#2563EB" strokeWidth={2.5} dot={{ r: 5 }} />
                <Line type="monotone" dataKey="rework" name="Rework %" stroke="#F59E0B" strokeWidth={2} dot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* NCR Detail Modal (5-Why, CAPA, Evidence) */}
      <Modal
        open={Boolean(selectedNcr)}
        onClose={() => setSelectedNcr(null)}
        title={selectedNcr ? `${selectedNcr.id} — ${selectedNcr.title}` : ''}
        subtitle={selectedNcr ? `${selectedNcr.project} · ${selectedNcr.customer} · Verification: ${selectedNcr.verificationStatus}` : ''}
        size="xl"
      >
        {selectedNcr && (
          <div className="space-y-5 text-sm">
            <div className="flex flex-wrap gap-2">
              <StatusBadge status={selectedNcr.severity} />
              <StatusBadge status={selectedNcr.status} />
              <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-medium text-ink-muted">
                Affected Qty: {selectedNcr.affectedQty}
              </span>
            </div>

            <div className="rounded-xl bg-slate-50 p-4 border border-slate-100">
              <p className="text-xs font-semibold uppercase text-ink-muted mb-1">Issue Description</p>
              <p className="text-ink">{selectedNcr.description}</p>
            </div>

            <div>
              <p className="text-xs font-semibold uppercase text-ink-muted mb-1">Root Cause Analysis</p>
              <p className="text-ink">{selectedNcr.rootCause}</p>
            </div>

            <div>
              <p className="text-xs font-semibold uppercase text-ink-muted mb-2">5-Why Analysis</p>
              <ol className="space-y-2">
                {(selectedNcr.fiveWhy || []).map((step, i) => (
                  <li key={i} className="flex items-start gap-2.5 rounded-lg border border-slate-100 bg-white p-2.5 text-xs">
                    <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-brand-600 text-[10px] font-bold text-white">
                      {i + 1}
                    </span>
                    <span className="text-ink">{step}</span>
                  </li>
                ))}
              </ol>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div className="rounded-xl border border-emerald-200 bg-emerald-50/50 p-4">
                <p className="text-xs font-bold text-emerald-800 mb-1">Corrective Action</p>
                <p className="text-xs text-emerald-900">{selectedNcr.correctiveAction}</p>
              </div>
              <div className="rounded-xl border border-blue-200 bg-blue-50/50 p-4">
                <p className="text-xs font-bold text-brand-800 mb-1">Preventive Action</p>
                <p className="text-xs text-brand-900">{selectedNcr.preventiveAction}</p>
              </div>
            </div>

            <div>
              <p className="text-xs font-semibold uppercase text-ink-muted mb-2">Evidence Attachments</p>
              {selectedNcr.evidence?.length ? (
                <div className="flex flex-wrap gap-2">
                  {selectedNcr.evidence.map((f) => (
                    <span key={f} className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-medium text-ink">
                      <Paperclip className="h-3.5 w-3.5 text-ink-subtle" />
                      {f}
                    </span>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-ink-subtle">No attachments uploaded yet.</p>
              )}
            </div>
          </div>
        )}
      </Modal>

      {/* Create NCR Modal */}
      <Modal open={createOpen} onClose={() => setCreateOpen(false)} title="Log Non-Conformance Report" size="lg">
        <form onSubmit={handleCreate} className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div className="sm:col-span-2">
            <label className="fiq-label">Issue Title *</label>
            <input required className="fiq-input" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} placeholder="Concise defect summary" />
          </div>
          <div>
            <label className="fiq-label">Severity</label>
            <select className="fiq-input" value={form.severity} onChange={(e) => setForm({ ...form, severity: e.target.value })}>
              <option value="MINOR">Minor</option>
              <option value="MAJOR">Major</option>
              <option value="CRITICAL">Critical</option>
            </select>
          </div>
          <div>
            <label className="fiq-label">Affected Qty</label>
            <input type="number" min={1} className="fiq-input" value={form.affectedQty} onChange={(e) => setForm({ ...form, affectedQty: Number(e.target.value) })} />
          </div>
          <div className="sm:col-span-2">
            <label className="fiq-label">Description *</label>
            <textarea required rows={3} className="fiq-input" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
          </div>
          <div className="sm:col-span-2">
            <label className="fiq-label">Preliminary Root Cause</label>
            <textarea rows={2} className="fiq-input" value={form.rootCause} onChange={(e) => setForm({ ...form, rootCause: e.target.value })} />
          </div>
          <div className="sm:col-span-2 flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setCreateOpen(false)} className="fiq-btn-secondary">Cancel</button>
            <button type="submit" className="fiq-btn-primary">Submit NCR</button>
          </div>
        </form>
      </Modal>
    </div>
  );
}

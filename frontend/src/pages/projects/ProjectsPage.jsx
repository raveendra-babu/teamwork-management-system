import React, { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Plus, Download } from 'lucide-react';
import { useApp } from '../../context/AppContext';
import { Modal, PageHeader, ProgressBar, StatusBadge } from '../../components/common/UI';
import { DataTable } from '../../components/tables/DataTable';
import { exportToCsv, formatDate } from '../../utils/formatters';

export function ProjectsPage() {
  const { projects, selectedOrg, addProject, showToast } = useApp();
  const navigate = useNavigate();
  const [stageFilter, setStageFilter] = useState('ALL');
  const [healthFilter, setHealthFilter] = useState('ALL');
  const [modalOpen, setModalOpen] = useState(false);

  const [form, setForm] = useState({
    name: '',
    customer: 'AeroDyne Systems Ltd',
    orgId: 'aero',
    program: 'Next-Gen Avionics Control Suite',
    owner: 'Priya Nair',
    facility: 'Bengaluru Plant 1',
    stage: 'R_AND_D',
    health: 'GREEN',
    priority: 'HIGH',
    targetDate: '2027-06-30',
    budget: 250000,
    spent: 0,
    description: '',
  });

  const filtered = useMemo(() => {
    return projects.filter((p) => {
      if (selectedOrg.id !== 'all' && p.orgId !== selectedOrg.id) return false;
      if (stageFilter !== 'ALL' && p.stage !== stageFilter) return false;
      if (healthFilter !== 'ALL' && p.health !== healthFilter) return false;
      return true;
    });
  }, [projects, selectedOrg, stageFilter, healthFilter]);

  const columns = [
    {
      key: 'name',
      label: 'Project',
      render: (r) => (
        <div>
          <p className="font-semibold text-ink">{r.name}</p>
          <p className="text-[11px] font-mono text-ink-subtle">{r.id}</p>
        </div>
      ),
    },
    { key: 'customer', label: 'Customer' },
    { key: 'program', label: 'Program', render: (r) => <span className="text-xs text-ink-muted">{r.program}</span> },
    { key: 'owner', label: 'Owner' },
    { key: 'facility', label: 'Facility' },
    { key: 'stage', label: 'Stage', render: (r) => <StatusBadge status={r.stage} /> },
    {
      key: 'progress',
      label: 'Progress',
      render: (r) => (
        <div className="w-28">
          <ProgressBar
            value={r.progress}
            tone={r.health === 'GREEN' ? 'green' : r.health === 'YELLOW' ? 'amber' : 'red'}
            showLabel
          />
        </div>
      ),
    },
    { key: 'health', label: 'Health', render: (r) => <StatusBadge status={r.health} /> },
    { key: 'targetDate', label: 'Target Date', render: (r) => <span className="whitespace-nowrap text-xs">{formatDate(r.targetDate)}</span> },
  ];

  const handleCreate = (e) => {
    e.preventDefault();
    if (!form.name.trim()) return;
    addProject({ ...form, startDate: new Date().toISOString().slice(0, 10) });
    setModalOpen(false);
    setForm((f) => ({ ...f, name: '', description: '' }));
  };

  return (
    <div>
      <PageHeader
        eyebrow="Portfolio Management"
        title="Programs & Projects"
        subtitle="Track R&D, NPI, and Production lifecycle builds, milestones, and RAG health."
        actions={
          <>
            <button
              onClick={() => {
                exportToCsv('FactoryIQ_Projects', filtered);
                showToast('Projects list exported.');
              }}
              className="fiq-btn-secondary"
            >
              <Download className="h-4 w-4" />
              Export
            </button>
            <button onClick={() => setModalOpen(true)} className="fiq-btn-primary">
              <Plus className="h-4 w-4" />
              Add Project
            </button>
          </>
        }
      />

      <DataTable
        columns={columns}
        data={filtered}
        searchPlaceholder="Search by name, ID, customer, owner..."
        onRowClick={(row) => navigate(`/projects/${row.id}`)}
        toolbarRight={
          <>
            <select
              value={stageFilter}
              onChange={(e) => setStageFilter(e.target.value)}
              className="fiq-input w-auto py-1.5 text-xs"
            >
              <option value="ALL">All Stages</option>
              <option value="R_AND_D">R&D</option>
              <option value="NPI">NPI</option>
              <option value="PRODUCTION">Production</option>
            </select>
            <select
              value={healthFilter}
              onChange={(e) => setHealthFilter(e.target.value)}
              className="fiq-input w-auto py-1.5 text-xs"
            >
              <option value="ALL">All Health</option>
              <option value="GREEN">On Track</option>
              <option value="YELLOW">At Risk</option>
              <option value="RED">Delayed</option>
            </select>
          </>
        }
      />

      <Modal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        title="Create New Project"
        subtitle="Add a manufacturing project to the portfolio lifecycle tracker."
        size="lg"
      >
        <form onSubmit={handleCreate} className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div className="sm:col-span-2">
            <label className="fiq-label">Project Name *</label>
            <input required className="fiq-input" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="e.g. AV-980 Guidance Sensor Board" />
          </div>
          <div>
            <label className="fiq-label">Customer</label>
            <select
              className="fiq-input"
              value={form.orgId}
              onChange={(e) => {
                const map = { aero: 'AeroDyne Systems Ltd', med: 'MedCore Diagnostics Inc', apex: 'Apex Robotics Corp' };
                setForm({ ...form, orgId: e.target.value, customer: map[e.target.value] });
              }}
            >
              <option value="aero">AeroDyne Systems Ltd</option>
              <option value="med">MedCore Diagnostics Inc</option>
              <option value="apex">Apex Robotics Corp</option>
            </select>
          </div>
          <div>
            <label className="fiq-label">Program</label>
            <input className="fiq-input" value={form.program} onChange={(e) => setForm({ ...form, program: e.target.value })} />
          </div>
          <div>
            <label className="fiq-label">Project Owner</label>
            <input className="fiq-input" value={form.owner} onChange={(e) => setForm({ ...form, owner: e.target.value })} />
          </div>
          <div>
            <label className="fiq-label">Facility</label>
            <select className="fiq-input" value={form.facility} onChange={(e) => setForm({ ...form, facility: e.target.value })}>
              <option>Bengaluru Plant 1</option>
              <option>Pune Cleanroom 2</option>
              <option>Chennai Auto Plant</option>
            </select>
          </div>
          <div>
            <label className="fiq-label">Initial Stage</label>
            <select className="fiq-input" value={form.stage} onChange={(e) => setForm({ ...form, stage: e.target.value })}>
              <option value="R_AND_D">R&D</option>
              <option value="NPI">NPI</option>
              <option value="PRODUCTION">Production</option>
            </select>
          </div>
          <div>
            <label className="fiq-label">Target Completion Date</label>
            <input type="date" className="fiq-input" value={form.targetDate} onChange={(e) => setForm({ ...form, targetDate: e.target.value })} />
          </div>
          <div className="sm:col-span-2">
            <label className="fiq-label">Description</label>
            <textarea rows={3} className="fiq-input" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} placeholder="Scope, manufacturing processes, and key deliverables..." />
          </div>
          <div className="sm:col-span-2 flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setModalOpen(false)} className="fiq-btn-secondary">Cancel</button>
            <button type="submit" className="fiq-btn-primary">Create Project</button>
          </div>
        </form>
      </Modal>
    </div>
  );
}

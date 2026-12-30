import React, { useMemo, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, CheckCircle2, ChevronRight, FileText } from 'lucide-react';
import { useApp } from '../../context/AppContext';
import { PageHeader, ProgressBar, StatusBadge, Tabs } from '../../components/common/UI';
import { RECENT_ACTIVITIES, WORK_ORDERS } from '../../data/mockData';
import { formatCurrency, formatDate } from '../../utils/formatters';

const LIFECYCLE_STAGES = [
  { key: 'R_AND_D', label: 'R&D', desc: 'Design & EVT Prototyping' },
  { key: 'NPI', label: 'NPI', desc: 'DVT / PVT Pilot Builds' },
  { key: 'PRODUCTION', label: 'Production', desc: 'Mass Manufacturing Ramp' },
];

export function ProjectDetailPage() {
  const { id } = useParams();
  const { projects, setProjects, documents, ncrs, showToast } = useApp();
  const [activeTab, setActiveTab] = useState('overview');

  const project = useMemo(() => projects.find((p) => p.id === id) || projects[0], [projects, id]);
  const projectDocs = documents.filter((d) => d.project === project.id);
  const projectWOs = WORK_ORDERS.filter((w) => w.project === project.id);
  const projectNcrs = ncrs.filter((n) => n.project === project.id);
  const activeStageIdx = LIFECYCLE_STAGES.findIndex((s) => s.key === project.stage);

  const advanceStage = (nextStage) => {
    setProjects((prev) => prev.map((p) => (p.id === project.id ? { ...p, stage: nextStage } : p)));
    showToast(`${project.id} transitioned to ${nextStage.replace(/_/g, ' ')}.`);
  };

  // Gantt calculations
  const ganttRange = useMemo(() => {
    const ms = project.milestones || [];
    if (!ms.length) return { min: 0, span: 1 };
    const times = ms.flatMap((m) => [new Date(m.start).getTime(), new Date(m.end).getTime()]);
    const min = Math.min(...times);
    const max = Math.max(...times);
    return { min, span: Math.max(1, max - min) };
  }, [project.milestones]);

  const tabs = [
    { id: 'overview', label: 'Overview' },
    { id: 'milestones', label: 'Milestones', count: project.milestones.length },
    { id: 'work-orders', label: 'Work Orders', count: projectWOs.length },
    { id: 'documents', label: 'Engineering Documents', count: projectDocs.length },
    { id: 'bom', label: 'BOM' },
    { id: 'quality', label: 'Quality', count: projectNcrs.length },
    { id: 'activity', label: 'Activity History' },
  ];

  return (
    <div className="space-y-6">
      <Link to="/projects" className="inline-flex items-center gap-1.5 text-xs font-semibold text-ink-muted hover:text-brand-600 transition">
        <ArrowLeft className="h-3.5 w-3.5" />
        Back to Programs & Projects
      </Link>

      <PageHeader
        eyebrow={`${project.id} · ${project.program}`}
        title={project.name}
        subtitle={`${project.customer} · ${project.facility} · Owner: ${project.owner}`}
        actions={
          <>
            <StatusBadge status={project.health} />
            <StatusBadge status={project.priority} />
          </>
        }
      />

      {/* Lifecycle Stepper: R&D -> NPI -> Production */}
      <div className="fiq-card p-5">
        <div className="mb-3 flex items-center justify-between">
          <p className="text-xs font-semibold uppercase tracking-wider text-ink-muted">Project Lifecycle Gate</p>
          <span className="text-xs font-semibold text-brand-600">{project.progress}% overall complete</span>
        </div>
        <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
          {LIFECYCLE_STAGES.map((stg, idx) => {
            const done = idx < activeStageIdx;
            const current = idx === activeStageIdx;
            return (
              <button
                key={stg.key}
                onClick={() => advanceStage(stg.key)}
                className={`flex items-center justify-between rounded-xl border p-4 text-left transition ${
                  current
                    ? 'border-brand-500 bg-brand-50/70 ring-1 ring-brand-500/20'
                    : done
                    ? 'border-emerald-200 bg-emerald-50/60'
                    : 'border-slate-200 bg-slate-50/60 hover:bg-slate-100'
                }`}
              >
                <div className="flex items-center gap-3">
                  <div
                    className={`flex h-8 w-8 items-center justify-center rounded-full text-xs font-bold ${
                      current ? 'bg-brand-600 text-white' : done ? 'bg-emerald-600 text-white' : 'bg-slate-200 text-slate-600'
                    }`}
                  >
                    {done ? <CheckCircle2 className="h-4 w-4" /> : idx + 1}
                  </div>
                  <div>
                    <p className="text-sm font-bold text-ink">{stg.label}</p>
                    <p className="text-[11px] text-ink-muted">{stg.desc}</p>
                  </div>
                </div>
                {idx < 2 && <ChevronRight className="h-4 w-4 text-slate-400" />}
              </button>
            );
          })}
        </div>
      </div>

      {/* Tabs */}
      <Tabs tabs={tabs} active={activeTab} onChange={setActiveTab} />

      {activeTab === 'overview' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
            <div className="fiq-card p-4">
              <p className="text-xs text-ink-muted">Budget Allocated</p>
              <p className="mt-1 text-xl font-bold text-ink">{formatCurrency(project.budget)}</p>
            </div>
            <div className="fiq-card p-4">
              <p className="text-xs text-ink-muted">Budget Spent</p>
              <p className="mt-1 text-xl font-bold text-ink">{formatCurrency(project.spent)}</p>
            </div>
            <div className="fiq-card p-4">
              <p className="text-xs text-ink-muted">Start Date</p>
              <p className="mt-1 text-xl font-bold text-ink">{formatDate(project.startDate)}</p>
            </div>
            <div className="fiq-card p-4">
              <p className="text-xs text-ink-muted">Target Completion</p>
              <p className="mt-1 text-xl font-bold text-ink">{formatDate(project.targetDate)}</p>
            </div>
          </div>

          <div className="fiq-card p-6">
            <h3 className="text-sm font-bold text-ink mb-2">Project Scope & Description</h3>
            <p className="text-sm text-ink-muted leading-relaxed">{project.description}</p>
          </div>

          {/* Gantt-style Timeline */}
          <div className="fiq-card p-6">
            <h3 className="text-sm font-bold text-ink mb-1">Gantt Timeline</h3>
            <p className="text-xs text-ink-muted mb-5">Phase schedule across R&D, NPI, and Production milestones</p>
            <div className="space-y-4">
              {project.milestones.map((m) => {
                const startPct = ((new Date(m.start).getTime() - ganttRange.min) / ganttRange.span) * 100;
                const widthPct = Math.max(8, ((new Date(m.end).getTime() - new Date(m.start).getTime()) / ganttRange.span) * 100);
                const barColor =
                  m.status === 'COMPLETED' ? 'bg-emerald-500' : m.status === 'DELAYED' ? 'bg-red-500' : m.status === 'IN_PROGRESS' ? 'bg-brand-600' : 'bg-slate-300';
                return (
                  <div key={m.id} className="grid grid-cols-1 gap-2 sm:grid-cols-12 sm:items-center">
                    <div className="sm:col-span-4 pr-3">
                      <p className="text-xs font-semibold text-ink">{m.title}</p>
                      <p className="text-[11px] text-ink-subtle">{m.stage} · {formatDate(m.start)} – {formatDate(m.end)}</p>
                    </div>
                    <div className="sm:col-span-8">
                      <div className="relative h-7 rounded-lg bg-slate-100 overflow-hidden">
                        <div
                          className={`absolute top-1 bottom-1 rounded-md ${barColor} flex items-center px-2 text-[10px] font-semibold text-white transition-all`}
                          style={{ left: `${startPct}%`, width: `${Math.min(100 - startPct, widthPct)}%` }}
                        >
                          {m.progress}%
                        </div>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {activeTab === 'milestones' && (
        <div className="fiq-card overflow-hidden">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 border-b border-slate-100 text-[11px] font-semibold uppercase text-ink-muted">
              <tr>
                <th className="px-4 py-3">Milestone</th>
                <th className="px-4 py-3">Stage</th>
                <th className="px-4 py-3">Owner</th>
                <th className="px-4 py-3">Due</th>
                <th className="px-4 py-3">Progress</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {project.milestones.map((m) => (
                <tr key={m.id}>
                  <td className="px-4 py-3 font-medium text-ink">{m.title}</td>
                  <td className="px-4 py-3"><StatusBadge status={m.stage} /></td>
                  <td className="px-4 py-3 text-ink-muted">{m.owner}</td>
                  <td className="px-4 py-3 text-xs">{formatDate(m.end)}</td>
                  <td className="px-4 py-3 w-36"><ProgressBar value={m.progress} tone={m.status === 'DELAYED' ? 'red' : m.status === 'COMPLETED' ? 'green' : 'blue'} showLabel /></td>
                  <td className="px-4 py-3"><StatusBadge status={m.status} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {activeTab === 'work-orders' && (
        <div className="fiq-card divide-y divide-slate-100">
          {projectWOs.length === 0 ? (
            <p className="p-8 text-center text-sm text-ink-subtle">No active work orders linked yet.</p>
          ) : (
            projectWOs.map((wo) => (
              <div key={wo.id} className="flex flex-wrap items-center justify-between gap-3 p-4">
                <div>
                  <p className="text-sm font-semibold text-ink">{wo.id} — {wo.name}</p>
                  <p className="text-xs text-ink-muted">{wo.sku} · {wo.line} · Planned {wo.planned} / Actual {wo.actual}</p>
                </div>
                <StatusBadge status={wo.status} />
              </div>
            ))
          )}
        </div>
      )}

      {activeTab === 'documents' && (
        <div className="fiq-card divide-y divide-slate-100">
          {projectDocs.length === 0 ? (
            <p className="p-8 text-center text-sm text-ink-subtle">No engineering documents linked.</p>
          ) : (
            projectDocs.map((d) => (
              <div key={d.id} className="flex items-center justify-between p-4">
                <div className="flex items-center gap-3">
                  <FileText className="h-5 w-5 text-brand-600" />
                  <div>
                    <p className="text-sm font-semibold text-ink">{d.title}</p>
                    <p className="text-xs text-ink-muted">{d.folder} · v{d.version} · {d.fileSize}</p>
                  </div>
                </div>
                <StatusBadge status={d.status} />
              </div>
            ))
          )}
        </div>
      )}

      {activeTab === 'bom' && (
        <div className="fiq-card overflow-hidden">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 border-b border-slate-100 text-[11px] font-semibold uppercase text-ink-muted">
              <tr>
                <th className="px-4 py-3">Line</th>
                <th className="px-4 py-3">Part Number</th>
                <th className="px-4 py-3">Description</th>
                <th className="px-4 py-3">Ref Des</th>
                <th className="px-4 py-3">Qty</th>
                <th className="px-4 py-3">Unit Cost</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              <tr><td className="px-4 py-3">1</td><td className="px-4 py-3 font-mono text-xs">MCU-ARM-M7</td><td className="px-4 py-3">32-bit Automotive Grade Microcontroller</td><td className="px-4 py-3">U1</td><td className="px-4 py-3">1</td><td className="px-4 py-3">$14.50</td></tr>
              <tr><td className="px-4 py-3">2</td><td className="px-4 py-3 font-mono text-xs">PCB-AV900-8L</td><td className="px-4 py-3">8-Layer Flight Controller Bare PCB</td><td className="px-4 py-3">PCB1</td><td className="px-4 py-3">1</td><td className="px-4 py-3">$22.00</td></tr>
              <tr><td className="px-4 py-3">3</td><td className="px-4 py-3 font-mono text-xs">CON-MIL-389</td><td className="px-4 py-3">Mil-Spec Circular Connector</td><td className="px-4 py-3">J1, J2</td><td className="px-4 py-3">2</td><td className="px-4 py-3">$29.50</td></tr>
            </tbody>
          </table>
        </div>
      )}

      {activeTab === 'quality' && (
        <div className="fiq-card divide-y divide-slate-100">
          {projectNcrs.length === 0 ? (
            <p className="p-8 text-center text-sm text-ink-subtle">Zero NCR issues linked to this project.</p>
          ) : (
            projectNcrs.map((n) => (
              <div key={n.id} className="flex items-center justify-between p-4">
                <div>
                  <p className="text-sm font-semibold text-ink">{n.id} — {n.title}</p>
                  <p className="text-xs text-ink-muted">Severity: {n.severity} · Affected: {n.affectedQty} units</p>
                </div>
                <StatusBadge status={n.status} />
              </div>
            ))
          )}
        </div>
      )}

      {activeTab === 'activity' && (
        <div className="fiq-card p-6 space-y-4">
          {RECENT_ACTIVITIES.map((a) => (
            <div key={a.id} className="flex items-start justify-between border-b border-slate-100 pb-3 last:border-0">
              <div>
                <p className="text-sm font-medium text-ink">{a.title}</p>
                <p className="text-xs text-ink-muted">{a.meta}</p>
              </div>
              <span className="text-xs text-ink-subtle">{a.time}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

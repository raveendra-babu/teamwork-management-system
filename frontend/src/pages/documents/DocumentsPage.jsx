import React, { useMemo, useState } from 'react';
import {
  FileText,
  Folder,
  MessageSquare,
  Search,
  Send,
  Upload,
} from 'lucide-react';
import { useApp } from '../../context/AppContext';
import { Modal, PageHeader, StatusBadge } from '../../components/common/UI';
import { DOCUMENT_FOLDERS } from '../../data/mockData';
import { formatDate } from '../../utils/formatters';

export function DocumentsPage() {
  const { documents, addDocument, addDocumentComment, showToast } = useApp();
  const [folder, setFolder] = useState('All Documents');
  const [query, setQuery] = useState('');
  const [selectedId, setSelectedId] = useState(documents[0]?.id || null);
  const [commentText, setCommentText] = useState('');
  const [uploadOpen, setUploadOpen] = useState(false);
  const [form, setForm] = useState({
    title: '',
    folder: 'Specifications',
    project: 'PRJ-2026-0001',
    fileSize: '320 KB',
    mimeType: 'application/pdf',
    summary: '',
  });

  const filtered = useMemo(() => {
    return documents.filter((d) => {
      if (folder !== 'All Documents' && d.folder !== folder) return false;
      if (query.trim()) {
        const q = query.toLowerCase();
        return d.title.toLowerCase().includes(q) || d.id.toLowerCase().includes(q) || d.folder.toLowerCase().includes(q);
      }
      return true;
    });
  }, [documents, folder, query]);

  const selectedDoc = documents.find((d) => d.id === selectedId) || filtered[0] || null;

  const handleUpload = (e) => {
    e.preventDefault();
    const created = addDocument(form);
    setSelectedId(created.id);
    setUploadOpen(false);
    setForm((f) => ({ ...f, title: '', summary: '' }));
  };

  const handleComment = (e) => {
    e.preventDefault();
    if (!commentText.trim() || !selectedDoc) return;
    addDocumentComment(selectedDoc.id, commentText.trim());
    setCommentText('');
    showToast('Comment posted to document thread.');
  };

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Engineering Vault"
        title="Documents & Collaboration"
        subtitle="Controlled repository for BOMs, drawings, specs, test reports, certifications, and ECO/ECR packages."
        actions={
          <button onClick={() => setUploadOpen(true)} className="fiq-btn-primary">
            <Upload className="h-4 w-4" />
            Upload Document
          </button>
        }
      />

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
        {/* Folders sidebar */}
        <div className="fiq-card p-3 xl:col-span-3 h-fit">
          <p className="px-2.5 pb-2 pt-1 text-[10px] font-semibold uppercase tracking-wider text-ink-subtle">
            Categories
          </p>
          <div className="space-y-0.5">
            {DOCUMENT_FOLDERS.map((f) => {
              const count = f === 'All Documents' ? documents.length : documents.filter((d) => d.folder === f).length;
              const active = folder === f;
              return (
                <button
                  key={f}
                  onClick={() => setFolder(f)}
                  className={`flex w-full items-center justify-between rounded-lg px-2.5 py-2 text-xs font-medium transition ${
                    active ? 'bg-brand-50 text-brand-700 font-semibold' : 'text-ink-muted hover:bg-slate-50 hover:text-ink'
                  }`}
                >
                  <span className="flex items-center gap-2 truncate">
                    <Folder className={`h-4 w-4 shrink-0 ${active ? 'text-brand-600' : 'text-ink-subtle'}`} />
                    <span className="truncate">{f}</span>
                  </span>
                  <span className="rounded-full bg-slate-100 px-1.5 py-0.5 text-[10px] font-semibold text-ink-muted">
                    {count}
                  </span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Document list */}
        <div className="fiq-card overflow-hidden xl:col-span-4 flex flex-col">
          <div className="border-b border-slate-100 p-3">
            <div className="relative">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-subtle" />
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search documents..."
                className="fiq-input pl-9"
              />
            </div>
          </div>
          <div className="divide-y divide-slate-100 max-h-[600px] overflow-y-auto">
            {filtered.length === 0 ? (
              <p className="p-8 text-center text-xs text-ink-subtle">No documents match this category.</p>
            ) : (
              filtered.map((doc) => {
                const active = selectedDoc?.id === doc.id;
                return (
                  <button
                    key={doc.id}
                    onClick={() => setSelectedId(doc.id)}
                    className={`w-full p-4 text-left transition hover:bg-slate-50 ${
                      active ? 'bg-blue-50/60 border-l-2 border-l-brand-600' : ''
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <span className="font-mono text-[10px] font-semibold text-ink-subtle">{doc.id} · v{doc.version}</span>
                      <StatusBadge status={doc.status} />
                    </div>
                    <p className="mt-1 text-sm font-semibold text-ink line-clamp-1">{doc.title}</p>
                    <p className="mt-1 text-[11px] text-ink-muted">
                      {doc.folder} · {doc.fileSize} · {formatDate(doc.updatedAt)}
                    </p>
                  </button>
                );
              })
            )}
          </div>
        </div>

        {/* Preview + Revision + Thread */}
        <div className="fiq-card p-6 xl:col-span-5 space-y-5">
          {!selectedDoc ? (
            <p className="py-16 text-center text-sm text-ink-subtle">Select a document to preview.</p>
          ) : (
            <>
              <div className="border-b border-slate-100 pb-4">
                <div className="flex items-center justify-between gap-2 mb-2">
                  <span className="font-mono text-xs font-semibold text-brand-600">{selectedDoc.id} · Rev {selectedDoc.version}</span>
                  <StatusBadge status={selectedDoc.status} />
                </div>
                <h2 className="text-lg font-bold text-ink">{selectedDoc.title}</h2>
                <p className="mt-1 text-xs text-ink-muted">
                  {selectedDoc.folder} · {selectedDoc.project} · Owner: {selectedDoc.owner}
                </p>
              </div>

              {/* Document preview panel */}
              <div className="rounded-xl border border-slate-200 bg-slate-50 p-5 flex items-center gap-4">
                <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-white border border-slate-200 text-brand-600 shadow-sm">
                  <FileText className="h-6 w-6" />
                </div>
                <div className="min-w-0 flex-1">
                  <p className="text-xs font-semibold text-ink truncate">{selectedDoc.title}.{selectedDoc.mimeType.split('/')[1] || 'pdf'}</p>
                  <p className="text-[11px] text-ink-muted mt-0.5">{selectedDoc.fileSize} · {selectedDoc.mimeType}</p>
                  <p className="text-xs text-ink-muted mt-2 leading-relaxed">{selectedDoc.summary}</p>
                </div>
              </div>

              {/* Revision history */}
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-ink-muted mb-2.5">Version History</h3>
                <div className="space-y-2">
                  {selectedDoc.revisions.map((rev) => (
                    <div key={rev.rev} className="flex items-start justify-between gap-2 rounded-lg border border-slate-100 bg-slate-50/50 p-3 text-xs">
                      <div>
                        <p className="font-semibold text-ink">Rev {rev.rev} <span className="font-normal text-ink-subtle">· {rev.author}</span></p>
                        <p className="text-ink-muted mt-0.5">{rev.note}</p>
                      </div>
                      <StatusBadge status={rev.status} />
                    </div>
                  ))}
                </div>
              </div>

              {/* Communication thread */}
              <div className="border-t border-slate-100 pt-4">
                <h3 className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-ink-muted mb-3">
                  <MessageSquare className="h-3.5 w-3.5" />
                  Discussion Thread ({selectedDoc.comments.length})
                </h3>
                <div className="space-y-2.5 mb-3 max-h-40 overflow-y-auto">
                  {selectedDoc.comments.length === 0 ? (
                    <p className="text-xs text-ink-subtle">No comments yet. Start a review discussion below.</p>
                  ) : (
                    selectedDoc.comments.map((c) => (
                      <div key={c.id} className="rounded-lg bg-slate-50 p-3 text-xs">
                        <div className="flex justify-between">
                          <span className="font-semibold text-ink">{c.author} <span className="font-normal text-ink-subtle">({c.role})</span></span>
                          <span className="text-[10px] text-ink-subtle">{c.time}</span>
                        </div>
                        <p className="mt-1 text-ink-muted">{c.text}</p>
                      </div>
                    ))
                  )}
                </div>
                <form onSubmit={handleComment} className="flex gap-2">
                  <input
                    className="fiq-input flex-1 text-xs"
                    placeholder="Add a review comment..."
                    value={commentText}
                    onChange={(e) => setCommentText(e.target.value)}
                  />
                  <button type="submit" className="fiq-btn-primary px-3 py-2">
                    <Send className="h-3.5 w-3.5" />
                  </button>
                </form>
              </div>
            </>
          )}
        </div>
      </div>

      {/* Upload Modal */}
      <Modal open={uploadOpen} onClose={() => setUploadOpen(false)} title="Upload New Document" size="md">
        <form onSubmit={handleUpload} className="space-y-4">
          <div>
            <label className="fiq-label">Document Title *</label>
            <input required className="fiq-input" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} placeholder="e.g. AV-950 Schematic Rev 1.0" />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="fiq-label">Category</label>
              <select className="fiq-input" value={form.folder} onChange={(e) => setForm({ ...form, folder: e.target.value })}>
                {DOCUMENT_FOLDERS.filter((f) => f !== 'All Documents').map((f) => (
                  <option key={f}>{f}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="fiq-label">Project ID</label>
              <input className="fiq-input" value={form.project} onChange={(e) => setForm({ ...form, project: e.target.value })} />
            </div>
          </div>
          <div>
            <label className="fiq-label">Select File (metadata simulated in demo mode)</label>
            <input
              type="file"
              className="fiq-input text-xs"
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) {
                  setForm((f) => ({
                    ...f,
                    fileSize: `${Math.max(1, Math.round(file.size / 1024))} KB`,
                    mimeType: file.type || 'application/octet-stream',
                  }));
                }
              }}
            />
          </div>
          <div>
            <label className="fiq-label">Revision Summary</label>
            <textarea rows={2} className="fiq-input" value={form.summary} onChange={(e) => setForm({ ...form, summary: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setUploadOpen(false)} className="fiq-btn-secondary">Cancel</button>
            <button type="submit" className="fiq-btn-primary">Upload & Submit</button>
          </div>
        </form>
      </Modal>
    </div>
  );
}

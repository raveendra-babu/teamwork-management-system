import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { DEFAULT_ROLE, DEMO_ROLES } from '../data/roles';
import {
  INITIAL_DOCUMENTS,
  INITIAL_NCRS,
  INITIAL_NOTIFICATIONS,
  INITIAL_PROJECTS,
  INITIAL_RMAS,
  ORGANIZATIONS,
} from '../data/mockData';
import { authService } from '../services/authService';
import { analyticsService, notificationsService, projectsService } from '../services/domainServices';
import { tokenStorage } from '../services/api';

const AppContext = createContext(null);

export function AppProvider({ children }) {
  const [activeRole, setActiveRole] = useState(DEFAULT_ROLE);
  const [selectedOrg, setSelectedOrg] = useState(ORGANIZATIONS[0]);
  const [dateRange, setDateRange] = useState('30D');
  const [globalSearch, setGlobalSearch] = useState('');

  // Live Django API integration state
  const [liveUser, setLiveUser] = useState(() => tokenStorage.getUser());
  const [liveConnected, setLiveConnected] = useState(false);
  const [liveStats, setLiveStats] = useState(null);
  const [apiError, setApiError] = useState('');
  const [isConnecting, setIsConnecting] = useState(false);

  // Stateful working datasets (interactive CRUD in demo + synced with live API when connected)
  const [projects, setProjects] = useState(INITIAL_PROJECTS);
  const [ncrs, setNcrs] = useState(INITIAL_NCRS);
  const [rmas, setRmas] = useState(INITIAL_RMAS);
  const [documents, setDocuments] = useState(INITIAL_DOCUMENTS);
  const [notifications, setNotifications] = useState(INITIAL_NOTIFICATIONS);
  const [toast, setToast] = useState(null);

  const showToast = useCallback((message, tone = 'success') => {
    setToast({ message, tone, id: Date.now() });
    setTimeout(() => {
      setToast((prev) => (prev && Date.now() - prev.id >= 2900 ? null : prev));
    }, 3200);
  }, []);

  const syncFromLiveBackend = useCallback(async () => {
    if (!tokenStorage.getAccess()) return false;
    try {
      const [dashboard, liveNotifs, liveProjects] = await Promise.all([
        analyticsService.getDashboard(),
        notificationsService.list().catch(() => []),
        projectsService.list().catch(() => []),
      ]);
      setLiveStats(dashboard);
      setLiveConnected(true);
      setApiError('');

      if (liveNotifs.length > 0) {
        setNotifications(
          liveNotifs.map((n) => ({
            id: String(n.id),
            type: n.notification_type,
            severity: n.severity,
            title: n.title,
            message: n.message,
            time: new Date(n.created_at).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
            read: n.is_read,
            live: true,
          }))
        );
      }

      if (liveProjects.length > 0) {
        const healthMap = { ON_TRACK: 'GREEN', AT_RISK: 'YELLOW', DELAYED: 'RED', CRITICAL: 'RED', COMPLETED: 'GREEN' };
        setProjects((prev) => {
          const existingCodes = new Set(prev.map((p) => p.id));
          const merged = prev.map((p) => {
            const match = liveProjects.find((lp) => lp.code === p.id);
            if (!match) return p;
            return {
              ...p,
              dbId: match.id,
              progress: match.progress_percent,
              stage: match.stage,
              health: healthMap[match.health_status] || p.health,
            };
          });
          liveProjects.forEach((lp) => {
            if (!existingCodes.has(lp.code)) {
              merged.unshift({
                id: lp.code,
                dbId: lp.id,
                name: lp.name,
                customer: lp.customer_org_name || 'Nexgile Customer',
                orgId: 'all',
                program: lp.program_name || 'Active Program',
                owner: lp.project_manager_email || 'Program Manager',
                facility: 'Bengaluru Plant 1',
                stage: lp.stage,
                progress: lp.progress_percent,
                health: healthMap[lp.health_status] || 'GREEN',
                priority: lp.priority,
                targetDate: lp.target_date,
                startDate: lp.start_date,
                budget: Number(lp.budget || 0),
                spent: Number(lp.spent_budget || 0),
                description: lp.description || '',
                milestones: [],
              });
            }
          });
          return merged;
        });
      }
      return true;
    } catch {
      setLiveConnected(false);
      return false;
    }
  }, []);

  useEffect(() => {
    if (tokenStorage.getAccess()) {
      syncFromLiveBackend();
    }
  }, [syncFromLiveBackend]);

  const loginToBackend = useCallback(
    async (email, password) => {
      setIsConnecting(true);
      setApiError('');
      try {
        const data = await authService.login(email, password);
        setLiveUser(data.user);
        await syncFromLiveBackend();
        showToast(`Connected to Django API as ${data.user.email}`, 'success');
        return { ok: true, user: data.user };
      } catch (err) {
        const msg =
          err.response?.data?.errors?.detail ||
          err.response?.data?.detail ||
          'Unable to reach Django API. Start the backend server at http://127.0.0.1:8000.';
        setApiError(msg);
        showToast(msg, 'danger');
        return { ok: false, error: msg };
      } finally {
        setIsConnecting(false);
      }
    },
    [showToast, syncFromLiveBackend]
  );

  const logoutBackend = useCallback(async () => {
    await authService.logout();
    setLiveUser(null);
    setLiveConnected(false);
    setLiveStats(null);
    showToast('Disconnected from live API — using demo mode.', 'info');
  }, [showToast]);

  const markNotificationRead = useCallback(
    async (id) => {
      setNotifications((prev) => prev.map((n) => (n.id === id ? { ...n, read: true } : n)));
      if (liveConnected && /^\d+$/.test(String(id))) {
        notificationsService.markRead(id).catch(() => {});
      }
    },
    [liveConnected]
  );

  const markAllNotificationsRead = useCallback(async () => {
    setNotifications((prev) => prev.map((n) => ({ ...n, read: true })));
    if (liveConnected) {
      notificationsService.markAllRead().catch(() => {});
    }
    showToast('All notifications marked as read.');
  }, [liveConnected, showToast]);

  const addProject = useCallback(
    (payload) => {
      const id = `PRJ-2026-${String(projects.length + 1).padStart(4, '0')}`;
      const next = {
        id,
        ...payload,
        progress: Number(payload.progress || 10),
        milestones: [
          { id: `m-${Date.now()}`, title: 'Kickoff & Design Baseline', stage: payload.stage === 'R_AND_D' ? 'R&D' : payload.stage, owner: payload.owner, start: new Date().toISOString().slice(0, 10), end: payload.targetDate, progress: 15, status: 'IN_PROGRESS' },
        ],
      };
      setProjects((prev) => [next, ...prev]);
      showToast(`Project ${id} created.`);
      return next;
    },
    [projects.length, showToast]
  );

  const addNCR = useCallback(
    (payload) => {
      const id = `NCR-2026-${String(ncrs.length + 1).padStart(4, '0')}`;
      const next = {
        id,
        ...payload,
        status: 'OPEN',
        fiveWhy: ['Initial containment initiated — 5-Why investigation underway.'],
        correctiveAction: 'Pending root cause confirmation.',
        preventiveAction: 'Pending CAPA plan.',
        evidence: [],
        verificationStatus: 'Open',
      };
      setNcrs((prev) => [next, ...prev]);
      showToast(`${id} logged and assigned to Quality Engineering.`);
      return next;
    },
    [ncrs.length, showToast]
  );

  const addRMA = useCallback(
    (payload) => {
      const id = `RMA-2026-${String(rmas.length + 1).padStart(4, '0')}`;
      const next = {
        id,
        ...payload,
        status: 'REQUESTED',
        requested: new Date().toISOString().slice(0, 10),
      };
      setRmas((prev) => [next, ...prev]);
      showToast(`${id} submitted successfully.`);
      return next;
    },
    [rmas.length, showToast]
  );

  const addDocument = useCallback(
    (payload) => {
      const id = `DOC-2026-${String(documents.length + 1).padStart(4, '0')}`;
      const next = {
        id,
        ...payload,
        version: '1.0',
        status: 'IN_REVIEW',
        owner: activeRole.userName,
        updatedAt: new Date().toISOString().slice(0, 10),
        revisions: [{ rev: '1.0', date: new Date().toISOString().slice(0, 10), author: activeRole.userName, note: 'Initial upload', status: 'PENDING_APPROVAL' }],
        comments: [],
      };
      setDocuments((prev) => [next, ...prev]);
      showToast(`Document "${payload.title}" uploaded for approval.`);
      return next;
    },
    [activeRole.userName, documents.length, showToast]
  );

  const addDocumentComment = useCallback(
    (docId, text) => {
      setDocuments((prev) =>
        prev.map((d) =>
          d.id === docId
            ? {
                ...d,
                comments: [
                  ...d.comments,
                  { id: `c-${Date.now()}`, author: activeRole.userName, role: activeRole.label, time: 'Just now', text },
                ],
              }
            : d
        )
      );
    },
    [activeRole.label, activeRole.userName]
  );

  const unreadCount = useMemo(() => notifications.filter((n) => !n.read).length, [notifications]);

  const value = {
    roles: DEMO_ROLES,
    activeRole,
    setActiveRole,
    organizations: ORGANIZATIONS,
    selectedOrg,
    setSelectedOrg,
    dateRange,
    setDateRange,
    globalSearch,
    setGlobalSearch,
    liveUser,
    liveConnected,
    liveStats,
    apiError,
    isConnecting,
    loginToBackend,
    logoutBackend,
    syncFromLiveBackend,
    projects,
    setProjects,
    addProject,
    ncrs,
    setNcrs,
    addNCR,
    rmas,
    setRmas,
    addRMA,
    documents,
    setDocuments,
    addDocument,
    addDocumentComment,
    notifications,
    unreadCount,
    markNotificationRead,
    markAllNotificationsRead,
    toast,
    showToast,
  };

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used within AppProvider');
  return ctx;
}

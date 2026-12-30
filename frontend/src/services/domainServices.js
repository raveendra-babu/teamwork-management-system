import { api, unwrapList } from './api';

export const projectsService = {
  list: (params) => api.get('/projects/', { params }).then((r) => unwrapList(r.data)),
  listPrograms: (params) => api.get('/projects/programs/', { params }).then((r) => unwrapList(r.data)),
  listMilestones: (params) => api.get('/projects/milestones/', { params }).then((r) => unwrapList(r.data)),
  listActivities: (params) => api.get('/projects/activities/', { params }).then((r) => unwrapList(r.data)),
  getById: (id) => api.get(`/projects/${id}/`).then((r) => r.data),
  create: (payload) => api.post('/projects/', payload).then((r) => r.data),
  update: (id, payload) => api.patch(`/projects/${id}/`, payload).then((r) => r.data),
  transitionStage: (id, stage, note = '') =>
    api.post(`/projects/${id}/transition-stage/`, { stage, note }).then((r) => r.data),
};

export const productionService = {
  listFacilities: () => api.get('/production/facilities/').then((r) => unwrapList(r.data)),
  listLines: (params) => api.get('/production/lines/', { params }).then((r) => unwrapList(r.data)),
  listWorkOrders: (params) => api.get('/production/work-orders/', { params }).then((r) => unwrapList(r.data)),
  listOutputLogs: (params) => api.get('/production/output-logs/', { params }).then((r) => unwrapList(r.data)),
  listInspections: (params) => api.get('/production/inspections/', { params }).then((r) => unwrapList(r.data)),
  logOutput: (woId, payload) => api.post(`/production/work-orders/${woId}/log-output/`, payload).then((r) => r.data),
};

export const qualityService = {
  listNCRs: (params) => api.get('/quality/ncrs/', { params }).then((r) => unwrapList(r.data)),
  createNCR: (payload) => api.post('/quality/ncrs/', payload).then((r) => r.data),
  transitionNCR: (id, status) => api.post(`/quality/ncrs/${id}/transition-status/`, { status }).then((r) => r.data),
  listCAPAs: (params) => api.get('/quality/capas/', { params }).then((r) => unwrapList(r.data)),
  listAudits: (params) => api.get('/quality/audits/', { params }).then((r) => unwrapList(r.data)),
  listCertifications: (params) => api.get('/quality/certifications/', { params }).then((r) => unwrapList(r.data)),
  listDefects: (params) => api.get('/quality/defects/', { params }).then((r) => unwrapList(r.data)),
};

export const supplyChainService = {
  listSuppliers: (params) => api.get('/supply-chain/suppliers/', { params }).then((r) => unwrapList(r.data)),
  listPurchaseOrders: (params) => api.get('/supply-chain/purchase-orders/', { params }).then((r) => unwrapList(r.data)),
  listInventory: (params) => api.get('/supply-chain/inventory/', { params }).then((r) => unwrapList(r.data)),
  listLowStock: () => api.get('/supply-chain/inventory/low-stock/').then((r) => unwrapList(r.data)),
  listShipments: (params) => api.get('/supply-chain/shipments/', { params }).then((r) => unwrapList(r.data)),
};

export const afterSalesService = {
  listSpareParts: (params) => api.get('/after-sales/spare-parts/', { params }).then((r) => unwrapList(r.data)),
  listRMAs: (params) => api.get('/after-sales/rmas/', { params }).then((r) => unwrapList(r.data)),
  createRMA: (payload) => api.post('/after-sales/rmas/', payload).then((r) => r.data),
  listRepairs: (params) => api.get('/after-sales/repairs/', { params }).then((r) => unwrapList(r.data)),
  listWarrantyClaims: (params) => api.get('/after-sales/warranty-claims/', { params }).then((r) => unwrapList(r.data)),
  listEOLNotices: (params) => api.get('/after-sales/eol-notices/', { params }).then((r) => unwrapList(r.data)),
};

export const documentsService = {
  listDocuments: (params) => api.get('/documents/', { params }).then((r) => unwrapList(r.data)),
  listRevisions: (params) => api.get('/documents/revisions/', { params }).then((r) => unwrapList(r.data)),
  listBOMs: (params) => api.get('/documents/boms/', { params }).then((r) => unwrapList(r.data)),
  listDrawings: (params) => api.get('/documents/drawings/', { params }).then((r) => unwrapList(r.data)),
  uploadRevision: (formData) =>
    api.post('/documents/revisions/', formData, { headers: { 'Content-Type': 'multipart/form-data' } }).then((r) => r.data),
};

export const analyticsService = {
  getDashboard: () => api.get('/analytics/dashboard/').then((r) => r.data),
  getProjects: () => api.get('/analytics/projects/').then((r) => r.data),
  getProduction: () => api.get('/analytics/production/').then((r) => r.data),
  getQuality: () => api.get('/analytics/quality/').then((r) => r.data),
  getDelivery: () => api.get('/analytics/delivery/').then((r) => r.data),
  getAfterSales: () => api.get('/analytics/after-sales/').then((r) => r.data),
};

export const notificationsService = {
  list: (params) => api.get('/notifications/', { params }).then((r) => unwrapList(r.data)),
  unreadCount: () => api.get('/notifications/unread-count/').then((r) => r.data.unread_count),
  markRead: (id) => api.post(`/notifications/${id}/mark-read/`).then((r) => r.data),
  markAllRead: () => api.post('/notifications/mark-all-read/').then((r) => r.data),
  generateAlerts: () => api.post('/notifications/generate-alerts/').then((r) => r.data),
};

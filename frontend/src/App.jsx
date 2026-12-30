import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AppProvider } from './context/AppContext';
import { AppLayout } from './components/layouts/AppLayout';
import { OverviewPage } from './pages/dashboard/OverviewPage';
import { ProjectsPage } from './pages/projects/ProjectsPage';
import { ProjectDetailPage } from './pages/projects/ProjectDetailPage';
import { ProductionPage } from './pages/production/ProductionPage';
import { QualityPage } from './pages/quality/QualityPage';
import { SupplyChainPage } from './pages/supply-chain/SupplyChainPage';
import { AfterSalesPage } from './pages/after-sales/AfterSalesPage';
import { DocumentsPage } from './pages/documents/DocumentsPage';
import { AnalyticsPage } from './pages/analytics/AnalyticsPage';
import { HelpPage, NotificationsPage, SettingsPage } from './pages/SupportPages';

export default function App() {
  return (
    <AppProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<AppLayout />}>
            <Route index element={<OverviewPage />} />
            <Route path="/projects" element={<ProjectsPage />} />
            <Route path="/projects/:id" element={<ProjectDetailPage />} />
            <Route path="/production" element={<ProductionPage />} />
            <Route path="/quality" element={<QualityPage />} />
            <Route path="/supply-chain" element={<SupplyChainPage />} />
            <Route path="/after-sales" element={<AfterSalesPage />} />
            <Route path="/documents" element={<DocumentsPage />} />
            <Route path="/analytics" element={<AnalyticsPage />} />
            <Route path="/notifications" element={<NotificationsPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="/help" element={<HelpPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AppProvider>
  );
}

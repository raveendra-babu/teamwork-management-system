import React, { useState } from 'react';
import { AlertTriangle, Boxes, PackageCheck, ShoppingCart, Truck } from 'lucide-react';
import { KpiCard, PageHeader, ProgressBar, StatusBadge, Tabs } from '../../components/common/UI';
import { DataTable } from '../../components/tables/DataTable';
import { INVENTORY_ITEMS, PURCHASE_ORDERS, SHIPMENTS, SUPPLIERS } from '../../data/mockData';
import { formatCurrency, formatDate } from '../../utils/formatters';

export function SupplyChainPage() {
  const [tab, setTab] = useState('pos');
  const delayed = SHIPMENTS.filter((s) => s.status === 'DELAYED');

  const tabs = [
    { id: 'pos', label: 'Purchase Orders', count: PURCHASE_ORDERS.length },
    { id: 'suppliers', label: 'Suppliers & Scorecards', count: SUPPLIERS.length },
    { id: 'inventory', label: 'Inventory Stock', count: INVENTORY_ITEMS.length },
    { id: 'shipments', label: 'Shipment Tracking', count: SHIPMENTS.length },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Procurement & Logistics"
        title="Supply Chain"
        subtitle="Manage suppliers, purchase orders, warehouse stock availability, and live shipment ETAs."
      />

      {delayed.length > 0 && (
        <div className="flex items-start gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm">
          <AlertTriangle className="h-5 w-5 shrink-0 text-amber-600 mt-0.5" />
          <div>
            <p className="font-semibold text-amber-900">{delayed.length} Delayed Shipment Alert</p>
            <p className="text-xs text-amber-800 mt-0.5">
              {delayed[0].id} ({delayed[0].carrier}, {delayed[0].origin} → {delayed[0].destination}): {delayed[0].alert}.
            </p>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard title="Open PO Value" value={formatCurrency(PURCHASE_ORDERS.reduce((s, p) => s + p.value, 0))} subtitle={`${PURCHASE_ORDERS.length} active POs`} icon={ShoppingCart} accent="navy" />
        <KpiCard title="Approved Suppliers" value={SUPPLIERS.length} subtitle="3 ISO certified" icon={PackageCheck} accent="blue" />
        <KpiCard title="Low / Out Stock SKUs" value={INVENTORY_ITEMS.filter((i) => i.status !== 'IN_STOCK').length} subtitle="Action required" icon={Boxes} accent="amber" />
        <KpiCard title="Delayed Shipments" value={delayed.length} subtitle="Customs exception" icon={Truck} accent="red" />
      </div>

      <Tabs tabs={tabs} active={tab} onChange={setTab} />

      {tab === 'pos' && (
        <DataTable
          columns={[
            { key: 'id', label: 'PO #', render: (r) => <span className="font-mono text-xs font-semibold">{r.id}</span> },
            { key: 'supplier', label: 'Supplier', render: (r) => <span className="font-semibold text-ink">{r.supplier}</span> },
            { key: 'project', label: 'Project' },
            { key: 'orderDate', label: 'Ordered', render: (r) => formatDate(r.orderDate) },
            { key: 'expectedDate', label: 'Expected Delivery', render: (r) => formatDate(r.expectedDate) },
            { key: 'value', label: 'Value', align: 'right', render: (r) => <span className="font-semibold">{formatCurrency(r.value)}</span> },
            { key: 'status', label: 'Status', render: (r) => <StatusBadge status={r.status} /> },
          ]}
          data={PURCHASE_ORDERS}
        />
      )}

      {tab === 'suppliers' && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {SUPPLIERS.map((s) => (
            <div key={s.id} className="fiq-card-hover p-5">
              <div className="flex items-start justify-between gap-2 mb-4">
                <div>
                  <p className="font-mono text-[11px] text-ink-subtle">{s.id} · {s.country}</p>
                  <h3 className="text-base font-bold text-ink">{s.name}</h3>
                  <p className="text-xs text-ink-muted">{s.category} · Lead time: {s.leadTime} days</p>
                </div>
                <StatusBadge status={s.status} />
              </div>
              <div className="grid grid-cols-3 gap-3 text-xs border-t border-slate-100 pt-3">
                <div><p className="text-ink-subtle text-[10px]">Rating</p><p className="font-bold text-ink">{s.rating} / 5.0</p></div>
                <div><p className="text-ink-subtle text-[10px]">OTD Score</p><p className="font-bold text-brand-600">{s.otd}%</p></div>
                <div><p className="text-ink-subtle text-[10px]">Quality</p><p className="font-bold text-emerald-600">{s.quality}%</p></div>
              </div>
              <div className="mt-3">
                <ProgressBar value={s.otd} tone={s.otd >= 95 ? 'green' : s.otd >= 88 ? 'amber' : 'red'} showLabel />
              </div>
            </div>
          ))}
        </div>
      )}

      {tab === 'inventory' && (
        <DataTable
          columns={[
            { key: 'sku', label: 'SKU', render: (r) => <span className="font-mono text-xs font-semibold">{r.sku}</span> },
            { key: 'name', label: 'Item', render: (r) => <div><p className="font-medium text-ink">{r.name}</p><p className="text-[11px] text-ink-subtle">{r.category}</p></div> },
            { key: 'warehouse', label: 'Location', render: (r) => <span className="font-mono text-xs">{r.warehouse}</span> },
            { key: 'onHand', label: 'On Hand', align: 'right' },
            { key: 'reserved', label: 'Allocated', align: 'right' },
            { key: 'available', label: 'Available', align: 'right', render: (r) => <span className="font-bold text-ink">{Math.max(0, r.onHand - r.reserved)}</span> },
            { key: 'reorder', label: 'Reorder Pt', align: 'right' },
            { key: 'status', label: 'Status', render: (r) => <StatusBadge status={r.status} /> },
          ]}
          data={INVENTORY_ITEMS}
        />
      )}

      {tab === 'shipments' && (
        <DataTable
          columns={[
            { key: 'id', label: 'Tracking #', render: (r) => <span className="font-mono text-xs font-semibold">{r.id}</span> },
            { key: 'direction', label: 'Direction' },
            { key: 'carrier', label: 'Carrier' },
            { key: 'origin', label: 'Route', render: (r) => <span className="text-xs">{r.origin} → {r.destination}</span> },
            { key: 'weight', label: 'Weight' },
            { key: 'eta', label: 'ETA', render: (r) => formatDate(r.eta) },
            { key: 'status', label: 'Status', render: (r) => <StatusBadge status={r.status} /> },
          ]}
          data={SHIPMENTS}
        />
      )}
    </div>
  );
}

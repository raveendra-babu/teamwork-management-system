export const ORGANIZATIONS = [
  { id: 'all', name: 'All Organizations', code: 'ALL' },
  { id: 'aero', name: 'AeroDyne Systems Ltd', code: 'CUST-AERO', industry: 'Aerospace & Defense', country: 'USA' },
  { id: 'med', name: 'MedCore Diagnostics Inc', code: 'CUST-MED', industry: 'Medical Devices', country: 'Germany' },
  { id: 'apex', name: 'Apex Robotics Corp', code: 'CUST-APEX', industry: 'Industrial Automation', country: 'Japan' },
];

export const INITIAL_PROJECTS = [
  {
    id: 'PRJ-2026-0001',
    dbId: 1,
    name: 'AV-900 Flight Controller Board',
    customer: 'AeroDyne Systems Ltd',
    orgId: 'aero',
    program: 'Next-Gen Avionics Control Suite',
    owner: 'Priya Nair',
    facility: 'Bengaluru Plant 1',
    stage: 'PRODUCTION',
    progress: 82,
    health: 'GREEN',
    priority: 'CRITICAL',
    targetDate: '2027-03-30',
    startDate: '2026-09-10',
    budget: 450000,
    spent: 280000,
    description: 'High-reliability SMT assembly, conformal coating, and environmental stress screening for Series-900 flight controllers.',
    milestones: [
      { id: 'm1', title: 'Design Freeze & DFM Review', stage: 'R&D', owner: 'Priya Nair', start: '2026-09-10', end: '2026-10-12', progress: 100, status: 'COMPLETED' },
      { id: 'm2', title: 'EVT Prototype Sign-Off', stage: 'R&D', owner: 'Karthik Reddy', start: '2026-10-10', end: '2026-11-05', progress: 100, status: 'COMPLETED' },
      { id: 'm3', title: 'NPI Pilot Run (50 units)', stage: 'NPI', owner: 'Vikram Rao', start: '2026-11-01', end: '2026-12-08', progress: 100, status: 'COMPLETED' },
      { id: 'm4', title: 'Full Production Ramp Batch 1', stage: 'Production', owner: 'Vikram Rao', start: '2026-12-05', end: '2027-02-15', progress: 65, status: 'IN_PROGRESS' },
      { id: 'm5', title: 'Final Qualification & Handover', stage: 'Production', owner: 'Ananya Iyer', start: '2027-02-10', end: '2027-03-30', progress: 15, status: 'PENDING' },
    ],
  },
  {
    id: 'PRJ-2026-0002',
    dbId: 2,
    name: 'MD-400 Optical Sensor Module',
    customer: 'MedCore Diagnostics Inc',
    orgId: 'med',
    program: 'Portable Diagnostic Analyzer Series',
    owner: 'Priya Nair',
    facility: 'Pune Cleanroom 2',
    stage: 'NPI',
    progress: 58,
    health: 'RED',
    priority: 'HIGH',
    targetDate: '2027-02-14',
    startDate: '2026-10-15',
    budget: 320000,
    spent: 245000,
    description: 'ISO 13485 cleanroom pilot build for high-precision optical diagnostic head assembly with automated laser alignment.',
    milestones: [
      { id: 'm21', title: 'Optical Architecture Freeze', stage: 'R&D', owner: 'Priya Nair', start: '2026-10-15', end: '2026-11-10', progress: 100, status: 'COMPLETED' },
      { id: 'm22', title: 'EVT Prototype Validation', stage: 'R&D', owner: 'Ananya Iyer', start: '2026-11-08', end: '2026-12-02', progress: 100, status: 'COMPLETED' },
      { id: 'm23', title: 'DVT Optical Calibration Gate', stage: 'NPI', owner: 'Ananya Iyer', start: '2026-12-01', end: '2026-12-23', progress: 40, status: 'DELAYED' },
      { id: 'm24', title: 'PVT Cleanroom Run', stage: 'NPI', owner: 'Vikram Rao', start: '2027-01-05', end: '2027-02-14', progress: 0, status: 'PENDING' },
    ],
  },
  {
    id: 'PRJ-2026-0003',
    dbId: 3,
    name: 'AV-950 Redundant Power Bus',
    customer: 'AeroDyne Systems Ltd',
    orgId: 'aero',
    program: 'Next-Gen Avionics Control Suite',
    owner: 'Karthik Reddy',
    facility: 'Bengaluru Plant 1',
    stage: 'R&D',
    progress: 34,
    health: 'YELLOW',
    priority: 'MEDIUM',
    targetDate: '2027-05-29',
    startDate: '2026-11-28',
    budget: 180000,
    spent: 52000,
    description: 'Early-stage thermal modeling, dual-rail redundancy validation, and schematic capture for next-gen power bus.',
    milestones: [
      { id: 'm31', title: 'Schematic Capture & BOM Draft', stage: 'R&D', owner: 'Karthik Reddy', start: '2026-11-28', end: '2027-01-10', progress: 75, status: 'IN_PROGRESS' },
      { id: 'm32', title: 'Thermal Simulation Report', stage: 'R&D', owner: 'Karthik Reddy', start: '2026-12-20', end: '2027-02-05', progress: 30, status: 'IN_PROGRESS' },
      { id: 'm33', title: 'NPI Readiness Review', stage: 'NPI', owner: 'Priya Nair', start: '2027-02-15', end: '2027-04-01', progress: 0, status: 'PENDING' },
    ],
  },
  {
    id: 'PRJ-2026-0004',
    dbId: 4,
    name: 'AR-720 Servo Actuator Driver',
    customer: 'Apex Robotics Corp',
    orgId: 'apex',
    program: 'Autonomous Cobot Platform Gen-4',
    owner: 'Vikram Rao',
    facility: 'Chennai Auto Plant',
    stage: 'PRODUCTION',
    progress: 91,
    health: 'GREEN',
    priority: 'HIGH',
    targetDate: '2027-01-31',
    startDate: '2026-08-01',
    budget: 540000,
    spent: 472000,
    description: 'Closed-loop brushless servo drive controller with EtherCAT telemetry and high-density heatsink enclosure.',
    milestones: [
      { id: 'm41', title: 'DFM & Thermal Sign-Off', stage: 'R&D', owner: 'Karthik Reddy', start: '2026-08-01', end: '2026-09-12', progress: 100, status: 'COMPLETED' },
      { id: 'm42', title: 'NPI Pilot Build (100 units)', stage: 'NPI', owner: 'Vikram Rao', start: '2026-09-15', end: '2026-11-01', progress: 100, status: 'COMPLETED' },
      { id: 'm43', title: 'Mass Production Batch 2', stage: 'Production', owner: 'Vikram Rao', start: '2026-11-05', end: '2027-01-31', progress: 88, status: 'IN_PROGRESS' },
    ],
  },
  {
    id: 'PRJ-2026-0005',
    dbId: 5,
    name: 'MD-610 Microfluidic Cartridge',
    customer: 'MedCore Diagnostics Inc',
    orgId: 'med',
    program: 'Portable Diagnostic Analyzer Series',
    owner: 'Priya Nair',
    facility: 'Pune Cleanroom 2',
    stage: 'R&D',
    progress: 26,
    health: 'YELLOW',
    priority: 'MEDIUM',
    targetDate: '2027-07-15',
    startDate: '2026-12-01',
    budget: 260000,
    spent: 64000,
    description: 'Precision injection-molded microfluidic assay cartridge prototyping and biocompatibility screening.',
    milestones: [
      { id: 'm51', title: 'Material Compatibility Study', stage: 'R&D', owner: 'Ananya Iyer', start: '2026-12-01', end: '2027-02-01', progress: 50, status: 'IN_PROGRESS' },
      { id: 'm52', title: 'Soft Tooling Mold Trial', stage: 'R&D', owner: 'Vikram Rao', start: '2027-02-05', end: '2027-04-15', progress: 0, status: 'PENDING' },
    ],
  },
  {
    id: 'PRJ-2026-0006',
    dbId: 6,
    name: 'AR-805 Vision Sensor Pod',
    customer: 'Apex Robotics Corp',
    orgId: 'apex',
    program: 'Autonomous Cobot Platform Gen-4',
    owner: 'Priya Nair',
    facility: 'Chennai Auto Plant',
    stage: 'NPI',
    progress: 69,
    health: 'GREEN',
    priority: 'HIGH',
    targetDate: '2027-03-10',
    startDate: '2026-09-20',
    budget: 390000,
    spent: 258000,
    description: 'Stereo depth camera housing, optical calibration rig, and IP67 sealing qualification.',
    milestones: [
      { id: 'm61', title: 'Mechanical Enclosure Freeze', stage: 'R&D', owner: 'Karthik Reddy', start: '2026-09-20', end: '2026-10-30', progress: 100, status: 'COMPLETED' },
      { id: 'm62', title: 'IP67 Ingress Qualification', stage: 'NPI', owner: 'Ananya Iyer', start: '2026-11-02', end: '2027-01-12', progress: 72, status: 'IN_PROGRESS' },
      { id: 'm63', title: 'Production Release Gate', stage: 'Production', owner: 'Vikram Rao', start: '2027-01-20', end: '2027-03-10', progress: 0, status: 'PENDING' },
    ],
  },
];

export const PRODUCTION_FACILITIES = [
  { id: 'FAC-BLR-01', name: 'Bengaluru Plant 1', city: 'Bengaluru', utilization: 87, linesActive: 5, linesTotal: 6, yield: 98.4, outputToday: 1310 },
  { id: 'FAC-PUN-02', name: 'Pune Cleanroom 2', city: 'Pune', utilization: 72, linesActive: 3, linesTotal: 4, yield: 96.2, outputToday: 590 },
  { id: 'FAC-CHN-03', name: 'Chennai Auto Plant', city: 'Chennai', utilization: 91, linesActive: 4, linesTotal: 4, yield: 99.1, outputToday: 1120 },
];

export const PRODUCTION_LINES = [
  { id: 'LINE-SMT-01', name: 'High-Speed SMT Line 1', facility: 'Bengaluru Plant 1', type: 'SMT', status: 'ACTIVE', utilization: 92, outputHr: 118, capacityHr: 120, yield: 98.8, activeWO: 'WO-2026-0001' },
  { id: 'LINE-SMT-02', name: 'Precision SMT Line 2', facility: 'Bengaluru Plant 1', type: 'SMT', status: 'ACTIVE', utilization: 84, outputHr: 96, capacityHr: 110, yield: 98.1, activeWO: 'WO-2026-0003' },
  { id: 'LINE-TST-01', name: 'ESS Burn-In & Test Bay', facility: 'Bengaluru Plant 1', type: 'TESTING', status: 'MAINTENANCE', utilization: 40, outputHr: 28, capacityHr: 60, yield: 97.6, activeWO: '—' },
  { id: 'LINE-ASM-02', name: 'Medical Optical Cleanroom', facility: 'Pune Cleanroom 2', type: 'ASSEMBLY', status: 'IDLE', utilization: 58, outputHr: 32, capacityHr: 45, yield: 93.4, activeWO: 'WO-2026-0002' },
  { id: 'LINE-CNC-01', name: '5-Axis CNC Machining', facility: 'Chennai Auto Plant', type: 'CNC', status: 'ACTIVE', utilization: 94, outputHr: 44, capacityHr: 45, yield: 99.2, activeWO: 'WO-2026-0004' },
  { id: 'LINE-ASM-03', name: 'Robotics Servo Final Line', facility: 'Chennai Auto Plant', type: 'ASSEMBLY', status: 'ACTIVE', utilization: 89, outputHr: 64, capacityHr: 70, yield: 99.0, activeWO: 'WO-2026-0005' },
];

export const WORK_ORDERS = [
  { id: 'WO-2026-0001', project: 'PRJ-2026-0001', sku: 'AV-900-PCB', name: 'Flight Controller Main PCB', facility: 'Bengaluru Plant 1', line: 'LINE-SMT-01', planned: 500, actual: 420, scrap: 8, rework: 5, status: 'IN_PROGRESS', priority: 'HIGH', due: '2027-01-04' },
  { id: 'WO-2026-0002', project: 'PRJ-2026-0002', sku: 'MD-400-OPT', name: 'Optical Sensor Sub-Assembly', facility: 'Pune Cleanroom 2', line: 'LINE-ASM-02', planned: 120, actual: 85, scrap: 6, rework: 4, status: 'ON_HOLD', priority: 'URGENT', due: '2026-12-29' },
  { id: 'WO-2026-0003', project: 'PRJ-2026-0001', sku: 'AV-900-PWR', name: 'Avionics Power Stage Module', facility: 'Bengaluru Plant 1', line: 'LINE-SMT-02', planned: 300, actual: 288, scrap: 3, rework: 2, status: 'COMPLETED', priority: 'MEDIUM', due: '2026-12-24' },
  { id: 'WO-2026-0004', project: 'PRJ-2026-0004', sku: 'AR-720-HSG', name: 'Servo Actuator Housing CNC', facility: 'Chennai Auto Plant', line: 'LINE-CNC-01', planned: 400, actual: 376, scrap: 2, rework: 1, status: 'IN_PROGRESS', priority: 'HIGH', due: '2027-01-12' },
  { id: 'WO-2026-0005', project: 'PRJ-2026-0006', sku: 'AR-805-POD', name: 'Vision Sensor Pod Assembly', facility: 'Chennai Auto Plant', line: 'LINE-ASM-03', planned: 180, actual: 142, scrap: 1, rework: 3, status: 'RELEASED', priority: 'MEDIUM', due: '2027-01-19' },
];

export const PLANNED_VS_ACTUAL_DATA = [
  { period: 'Jul', planned: 2400, actual: 2290, efficiency: 95.4 },
  { period: 'Aug', planned: 2650, actual: 2580, efficiency: 97.3 },
  { period: 'Sep', planned: 2800, actual: 2740, efficiency: 97.8 },
  { period: 'Oct', planned: 3100, actual: 2945, efficiency: 95.0 },
  { period: 'Nov', planned: 3050, actual: 2990, efficiency: 98.0 },
  { period: 'Dec', planned: 3300, actual: 3120, efficiency: 94.5 },
];

export const SHIFT_PERFORMANCE = [
  { shift: 'Morning (06:00–14:00)', output: 1120, target: 1150, yield: 98.7, downtime: 18 },
  { shift: 'Afternoon (14:00–22:00)', output: 1065, target: 1100, yield: 98.1, downtime: 26 },
  { shift: 'Night (22:00–06:00)', output: 935, target: 1000, yield: 96.9, downtime: 42 },
];

export const QUALITY_TREND_DATA = [
  { month: 'Jul', fpy: 96.8, defectRate: 2.1, rework: 1.4, ucl: 3.0, lcl: 0.5 },
  { month: 'Aug', fpy: 97.4, defectRate: 1.8, rework: 1.2, ucl: 3.0, lcl: 0.5 },
  { month: 'Sep', fpy: 97.9, defectRate: 1.4, rework: 1.0, ucl: 3.0, lcl: 0.5 },
  { month: 'Oct', fpy: 96.5, defectRate: 2.3, rework: 1.6, ucl: 3.0, lcl: 0.5 },
  { month: 'Nov', fpy: 98.1, defectRate: 1.2, rework: 0.9, ucl: 3.0, lcl: 0.5 },
  { month: 'Dec', fpy: 97.7, defectRate: 1.6, rework: 1.1, ucl: 3.0, lcl: 0.5 },
];

export const INITIAL_NCRS = [
  {
    id: 'NCR-2026-0001',
    title: 'Optical lens misalignment on MD-400 batch',
    project: 'PRJ-2026-0002',
    customer: 'MedCore Diagnostics Inc',
    workOrder: 'WO-2026-0002',
    source: 'INTERNAL',
    severity: 'CRITICAL',
    status: 'CAPA_REQUIRED',
    affectedQty: 6,
    dueDate: '2027-01-06',
    owner: 'Ananya Iyer',
    description: '6 of 30 units failed FQC focal calibration; observed optical focal shift of +0.08mm outside ±0.05mm specification.',
    rootCause: 'Cumulative wear on hardened dowel pins inside alignment jig #2 causing angular drift after 2,400 cycles.',
    fiveWhy: [
      'Why 1: Focal distance exceeded ±0.05mm tolerance during FQC.',
      'Why 2: Optical housing sat 0.04° tilted during UV adhesive curing.',
      'Why 3: Alignment jig #2 dowel pins allowed micro-play during clamping.',
      'Why 4: Dowel pins exceeded rated cycle count without replacement.',
      'Why 5: Preventive maintenance schedule lacked a jig pin gauge verification step.',
    ],
    correctiveAction: 'Replaced alignment jig #2 dowel pins with carbide-coated inserts and re-qualified fixture on CMM (Cpk > 1.67).',
    preventiveAction: 'Updated PM-OPT-04 checklist to include bi-weekly optical datum check and 1,500-cycle pin replacement.',
    evidence: ['FQC_Report_MD400_Batch12.pdf', 'CMM_Jig2_PostRepair.xlsx', 'Microscope_Shift_Photo.png'],
    verificationStatus: 'Pending Quality Director Sign-Off',
  },
  {
    id: 'NCR-2026-0002',
    title: 'Solder bridging on U14 QFN package',
    project: 'PRJ-2026-0001',
    customer: 'AeroDyne Systems Ltd',
    workOrder: 'WO-2026-0001',
    source: 'INTERNAL',
    severity: 'MAJOR',
    status: 'UNDER_INVESTIGATION',
    affectedQty: 4,
    dueDate: '2027-01-10',
    owner: 'Ananya Iyer',
    description: 'Automated optical inspection flagged fine-pitch solder bridges between pins 22–23 on four AV-900 PCBs.',
    rootCause: 'Preliminary finding indicates stencil aperture tension drop after prolonged shift run.',
    fiveWhy: [
      'Why 1: Solder paste bridged adjacent QFN pads after reflow.',
      'Why 2: Excess solder volume deposited at pad 22–23.',
      'Why 3: Incomplete stencil release during high-speed print stroke.',
      'Why 4: Under-stencil wipe interval drifted beyond 10 boards.',
      'Why 5: Automated cleaner solvent reservoir hit low level warning silently.',
    ],
    correctiveAction: 'Reworked affected boards under IPC-A-610 Class 3; refilled solvent and cleaned stencil.',
    preventiveAction: 'Enable automatic SMT line pause on solvent low-level sensor.',
    evidence: ['AOI_Bridge_Scan_04.png'],
    verificationStatus: 'In Progress',
  },
  {
    id: 'NCR-2026-0003',
    title: 'Anodize color variance on CNC actuator housing',
    project: 'PRJ-2026-0004',
    customer: 'Apex Robotics Corp',
    workOrder: 'WO-2026-0004',
    source: 'SUPPLIER',
    severity: 'MINOR',
    status: 'CLOSED',
    affectedQty: 12,
    dueDate: '2026-12-20',
    owner: 'Vikram Rao',
    description: 'Cosmetic shade delta (ΔE 1.9 vs spec 1.5) observed on incoming anodized aluminum shells.',
    rootCause: 'Supplier bath temperature fluctuated during holiday run.',
    fiveWhy: ['Bath chiller sensor drift caused slight dye absorption shift.'],
    correctiveAction: 'Cosmetic concession granted by Apex Robotics; parts cleared for production.',
    preventiveAction: 'Supplier added continuous bath temp logging to certificate of conformance.',
    evidence: ['Supplier_CoC_2026_88.pdf'],
    verificationStatus: 'Verified & Closed',
  },
];

export const CAPAS = [
  { id: 'CAPA-2026-0001', ncr: 'NCR-2026-0001', title: 'Replace jig #2 and add bi-weekly gauge cycle', type: 'CORRECTIVE', owner: 'Ananya Iyer', targetDate: '2026-12-28', status: 'OVERDUE' },
  { id: 'CAPA-2026-0002', ncr: 'NCR-2026-0002', title: 'Add SMT solvent low-level auto-interlock', type: 'PREVENTIVE', owner: 'Vikram Rao', targetDate: '2027-01-14', status: 'IN_PROGRESS' },
  { id: 'CAPA-2026-0003', ncr: 'NCR-2026-0003', title: 'Supplier anodize bath CoC requirement', type: 'PREVENTIVE', owner: 'Rohan Kulkarni', targetDate: '2026-12-22', status: 'CLOSED' },
];

export const AUDITS = [
  { id: 'AUD-2026-0001', title: 'Q4 ISO 9001 Internal Process Audit', type: 'ISO', facility: 'Bengaluru Plant 1', lead: 'Ananya Iyer', date: '2026-12-10', score: 94.5, status: 'COMPLETED' },
  { id: 'AUD-2026-0002', title: 'MedCore ISO 13485 Surveillance Audit', type: 'CUSTOMER', facility: 'Pune Cleanroom 2', lead: 'Ananya Iyer', date: '2027-01-22', score: null, status: 'PLANNED' },
  { id: 'AUD-2026-0003', title: 'Vertex Semi Annual Supplier Audit', type: 'SUPPLIER', facility: 'Vendor Site (HYD)', lead: 'Rohan Kulkarni', date: '2027-02-05', score: null, status: 'PLANNED' },
];

export const CERTIFICATIONS = [
  { id: 'CERT-ISO9001-BLR', standard: 'ISO 9001:2015', name: 'Quality Management System', issuer: 'TUV SUD', facility: 'Bengaluru Plant 1', issueDate: '2026-01-24', expiryDate: '2027-01-19', daysLeft: 20, status: 'EXPIRING_SOON' },
  { id: 'CERT-ISO13485-PUN', standard: 'ISO 13485:2016', name: 'Medical Devices Quality', issuer: 'BSI Assurance', facility: 'Pune Cleanroom 2', issueDate: '2026-06-13', expiryDate: '2028-06-12', daysLeft: 530, status: 'ACTIVE' },
  { id: 'CERT-AS9100-BLR', standard: 'AS9100D', name: 'Aerospace Quality Management', issuer: 'DNV Business Assurance', facility: 'Bengaluru Plant 1', issueDate: '2025-11-01', expiryDate: '2027-10-31', daysLeft: 305, status: 'ACTIVE' },
  { id: 'CERT-IATF-CHN', standard: 'IATF 16949', name: 'Automotive Quality Standard', issuer: 'SGS India', facility: 'Chennai Auto Plant', issueDate: '2025-04-12', expiryDate: '2027-04-11', daysLeft: 102, status: 'ACTIVE' },
];

export const SUPPLIERS = [
  { id: 'SUP-SEMI-01', name: 'Vertex Semiconductors Pvt Ltd', category: 'ELECTRONICS', country: 'India', leadTime: 21, rating: 4.7, otd: 96.4, quality: 99.1, status: 'PREFERRED', iso: true },
  { id: 'SUP-OPT-02', name: 'Lumina Precision Optics GmbH', category: 'MECHANICAL', country: 'Germany', leadTime: 28, rating: 4.3, otd: 89.2, quality: 97.6, status: 'ACTIVE', iso: true },
  { id: 'SUP-PCB-03', name: 'Kestrel Multilayer Circuits', category: 'ELECTRONICS', country: 'Taiwan', leadTime: 18, rating: 4.8, otd: 97.8, quality: 99.4, status: 'PREFERRED', iso: true },
  { id: 'SUP-ENC-04', name: 'MechaForm Precision Alloys', category: 'MECHANICAL', country: 'India', leadTime: 12, rating: 3.9, otd: 84.5, quality: 95.8, status: 'PROBATION', iso: false },
];

export const PURCHASE_ORDERS = [
  { id: 'PO-2026-0001', supplier: 'Vertex Semiconductors Pvt Ltd', project: 'PRJ-2026-0001', orderDate: '2026-11-30', expectedDate: '2027-01-04', value: 8700, status: 'PARTIALLY_RECEIVED' },
  { id: 'PO-2026-0002', supplier: 'Lumina Precision Optics GmbH', project: 'PRJ-2026-0002', orderDate: '2026-12-05', expectedDate: '2027-01-02', value: 14400, status: 'APPROVED' },
  { id: 'PO-2026-0003', supplier: 'Kestrel Multilayer Circuits', project: 'PRJ-2026-0004', orderDate: '2026-11-18', expectedDate: '2026-12-16', value: 22800, status: 'RECEIVED' },
  { id: 'PO-2026-0004', supplier: 'MechaForm Precision Alloys', project: 'PRJ-2026-0006', orderDate: '2026-12-19', expectedDate: '2027-01-09', value: 9650, status: 'SUBMITTED' },
];

export const INVENTORY_ITEMS = [
  { sku: 'MCU-ARM-M7', name: 'ARM Cortex-M7 MCU', category: 'Electronics', warehouse: 'BLR-A-12-03', onHand: 420, reserved: 180, reorder: 150, cost: 14.5, status: 'IN_STOCK' },
  { sku: 'LENS-OPT-400', name: 'Precision Quartz Focusing Lens', category: 'Optics', warehouse: 'PUN-CR-02-01', onHand: 35, reserved: 20, reorder: 25, cost: 48.0, status: 'LOW_STOCK' },
  { sku: 'PCB-AV900-8L', name: '8-Layer Flight Controller Bare PCB', category: 'PCB', warehouse: 'BLR-B-04-02', onHand: 640, reserved: 500, reorder: 200, cost: 22.0, status: 'LOW_STOCK' },
  { sku: 'HSG-AR720-AL', name: 'CNC Aluminum Servo Housing', category: 'Mechanical', warehouse: 'CHN-M-01-05', onHand: 290, reserved: 110, reorder: 100, cost: 34.0, status: 'IN_STOCK' },
  { sku: 'CON-MIL-389', name: 'Mil-Spec Circular Connector', category: 'Electronics', warehouse: 'BLR-A-09-01', onHand: 18, reserved: 18, reorder: 50, cost: 29.5, status: 'OUT_OF_STOCK' },
];

export const SHIPMENTS = [
  { id: 'SHP-2026-0001', po: 'PO-2026-0001', direction: 'INBOUND', carrier: 'DHL Express', origin: 'Hyderabad, IN', destination: 'Bengaluru, IN', eta: '2026-12-22', status: 'DELIVERED', weight: '42.5 kg' },
  { id: 'SHP-2026-0002', po: 'PO-2026-0002', direction: 'INBOUND', carrier: 'FedEx Priority', origin: 'Munich, DE', destination: 'Pune, IN', eta: '2026-12-29', status: 'DELAYED', weight: '18.2 kg', alert: 'Held at customs inspection' },
  { id: 'SHP-2026-0003', po: '—', direction: 'OUTBOUND', carrier: 'UPS Supply Chain', origin: 'Chennai, IN', destination: 'Tokyo, JP', eta: '2027-01-08', status: 'IN_TRANSIT', weight: '126.0 kg' },
  { id: 'SHP-2026-0004', po: '—', direction: 'OUTBOUND', carrier: 'DHL Global', origin: 'Bengaluru, IN', destination: 'Seattle, US', eta: '2027-01-11', status: 'CUSTOMS', weight: '84.0 kg' },
];

export const INITIAL_RMAS = [
  { id: 'RMA-2026-0001', customer: 'MedCore Diagnostics Inc', sku: 'MD-400-OPT', serial: 'MD400-SN-00192', category: 'WARRANTY', status: 'REPAIRING', resolution: 'REPAIR', requested: '2026-12-18', description: 'Intermittent calibration error code E-14 in field clinic.' },
  { id: 'RMA-2026-0002', customer: 'AeroDyne Systems Ltd', sku: 'AV-900-PCB', serial: 'AV900-SN-01044', category: 'DEFECT', status: 'APPROVED', resolution: 'REPLACE', requested: '2026-12-26', description: 'Telemetry CAN bus dropout above 65°C ambient.' },
  { id: 'RMA-2026-0003', customer: 'Apex Robotics Corp', sku: 'AR-720-DRV', serial: 'AR720-SN-00511', category: 'PERFORMANCE', status: 'CLOSED', resolution: 'REPAIR', requested: '2026-12-02', description: 'Encoder feedback jitter on axis 4 during rapid deceleration.' },
];

export const REPAIR_CASES = [
  { id: 'RPR-2026-0001', rma: 'RMA-2026-0001', technician: 'Neha Sharma', status: 'IN_PROGRESS', laborHours: 2.5, cost: 190, diagnosis: 'Drifted optical element inside sealed housing.' },
  { id: 'RPR-2026-0002', rma: 'RMA-2026-0003', technician: 'Neha Sharma', status: 'COMPLETED', laborHours: 3.0, cost: 245, diagnosis: 'Replaced encoder differential receiver IC.' },
];

export const WARRANTY_CLAIMS = [
  { id: 'WRN-2026-0001', customer: 'MedCore Diagnostics Inc', sku: 'MD-400-OPT', expiry: '2027-07-02', amount: 450, status: 'APPROVED' },
  { id: 'WRN-2026-0002', customer: 'AeroDyne Systems Ltd', sku: 'AV-900-PCB', expiry: '2027-11-15', amount: 1280, status: 'UNDER_REVIEW' },
];

export const SPARE_PARTS = [
  { sku: 'SP-LENS-400', name: 'MD-400 Replacement Lens Kit', stock: 17, reorder: 5, price: 65, leadDays: 10, status: 'AVAILABLE' },
  { sku: 'SP-PWR-900', name: 'AV-900 Power Regulator Module', stock: 4, reorder: 6, price: 145, leadDays: 14, status: 'LOW_STOCK' },
  { sku: 'SP-ENC-720', name: 'AR-720 Optical Encoder Board', stock: 22, reorder: 8, price: 92, leadDays: 9, status: 'AVAILABLE' },
  { sku: 'SP-CBL-805', name: 'Vision Pod IP67 Harness', stock: 0, reorder: 10, price: 38, leadDays: 21, status: 'BACKORDER' },
];

export const EOL_NOTICES = [
  { id: 'EOL-2026-0001', title: 'End-of-Life Notice: AV-800 Legacy Power Module', sku: 'AV-800-PWR', ltbDate: '2027-04-29', eosDate: '2028-04-23', replacement: 'AV-950-PWR', status: 'PUBLISHED' },
  { id: 'EOL-2026-0002', title: 'Transition Notice: MD-200 Halogen Illuminator', sku: 'MD-200-ILL', ltbDate: '2027-06-15', eosDate: '2028-06-30', replacement: 'MD-400-LED', status: 'PUBLISHED' },
];

export const DOCUMENT_FOLDERS = [
  'All Documents',
  'BOM',
  'Drawings',
  'Specifications',
  'Test Plans',
  'Test Results',
  'Certifications',
  'Compliance Documents',
  'ECO/ECR',
];

export const INITIAL_DOCUMENTS = [
  {
    id: 'DOC-2026-0001',
    title: 'AV-900 Flight Controller Assembly Specification',
    folder: 'Specifications',
    project: 'PRJ-2026-0001',
    version: '2.0',
    status: 'APPROVED',
    owner: 'Karthik Reddy',
    updatedAt: '2026-12-20',
    fileSize: '248 KB',
    mimeType: 'application/pdf',
    summary: 'Complete electrical, conformal coating, and environmental test specification for AV-900 production ramp.',
    revisions: [
      { rev: '2.0', date: '2026-12-20', author: 'Karthik Reddy', note: 'Updated conformal coating thickness tolerance.', status: 'APPROVED' },
      { rev: '1.1', date: '2026-11-04', author: 'Karthik Reddy', note: 'Clarified JTAG programming fixture pins.', status: 'SUPERSEDED' },
      { rev: '1.0', date: '2026-09-28', author: 'Karthik Reddy', note: 'Initial R&D release.', status: 'SUPERSEDED' },
    ],
    comments: [
      { id: 'c1', author: 'Ananya Iyer', role: 'Quality Engineering', time: '2 days ago', text: 'Verified against IPC-A-610 Class 3 requirements. Approved.' },
      { id: 'c2', author: 'Elena Vance', role: 'AeroDyne Engineering', time: '1 day ago', text: 'Thanks — synced with our internal receiving inspection sheet.' },
    ],
  },
  {
    id: 'DOC-2026-0002',
    title: 'AV-900 Production Bill of Materials (Rev 1.2)',
    folder: 'BOM',
    project: 'PRJ-2026-0001',
    version: '1.2',
    status: 'APPROVED',
    owner: 'Karthik Reddy',
    updatedAt: '2026-12-18',
    fileSize: '182 KB',
    mimeType: 'application/xlsx',
    summary: 'Indented BOM covering 48 electrical and mechanical line items with approved alternate suppliers.',
    revisions: [
      { rev: '1.2', date: '2026-12-18', author: 'Karthik Reddy', note: 'Added alternate MCU distributor code.', status: 'APPROVED' },
    ],
    comments: [],
  },
  {
    id: 'DOC-2026-0003',
    title: 'AV-900 Enclosure Mechanical Outline (STEP)',
    folder: 'Drawings',
    project: 'PRJ-2026-0001',
    version: '3.1',
    status: 'IN_REVIEW',
    owner: 'Karthik Reddy',
    updatedAt: '2026-12-27',
    fileSize: '4.6 MB',
    mimeType: 'model/step',
    summary: '3D CAD envelope drawing with mounting hole tolerances and connector keep-out zones.',
    revisions: [
      { rev: '3.1', date: '2026-12-27', author: 'Karthik Reddy', note: 'Adjusted boss clearance by +0.2mm per DFM feedback.', status: 'PENDING_APPROVAL' },
    ],
    comments: [
      { id: 'c3', author: 'Vikram Rao', role: 'Manufacturing Ops', time: '5 hours ago', text: 'CNC team confirmed toolpath clearance is clean.' },
    ],
  },
  {
    id: 'DOC-2026-0004',
    title: 'ECO-2026-19 Optical Jig Dowel Pin Upgrade',
    folder: 'ECO/ECR',
    project: 'PRJ-2026-0002',
    version: '1.0',
    status: 'IN_REVIEW',
    owner: 'Ananya Iyer',
    updatedAt: '2026-12-28',
    fileSize: '310 KB',
    mimeType: 'application/pdf',
    summary: 'Engineering change order mandating carbide-coated alignment pins on MD-400 cleanroom fixture.',
    revisions: [
      { rev: '1.0', date: '2026-12-28', author: 'Ananya Iyer', note: 'Initial ECO draft linked to NCR-2026-0001.', status: 'PENDING_APPROVAL' },
    ],
    comments: [],
  },
  {
    id: 'DOC-2026-0005',
    title: 'ISO 9001:2015 Certificate – Bengaluru Plant',
    folder: 'Certifications',
    project: 'PRJ-2026-0001',
    version: '2026',
    status: 'APPROVED',
    owner: 'Ananya Iyer',
    updatedAt: '2026-01-24',
    fileSize: '520 KB',
    mimeType: 'application/pdf',
    summary: 'Accredited certificate issued by TUV SUD; renewal audit scheduled for January 2027.',
    revisions: [{ rev: '2026', date: '2026-01-24', author: 'Ananya Iyer', note: 'Annual certified copy.', status: 'APPROVED' }],
    comments: [],
  },
  {
    id: 'DOC-2026-0006',
    title: 'MD-400 FQC Optical Calibration Test Plan',
    folder: 'Test Plans',
    project: 'PRJ-2026-0002',
    version: '1.4',
    status: 'APPROVED',
    owner: 'Ananya Iyer',
    updatedAt: '2026-12-12',
    fileSize: '412 KB',
    mimeType: 'application/pdf',
    summary: 'Step-by-step laser interferometry calibration procedure and pass/fail limits.',
    revisions: [{ rev: '1.4', date: '2026-12-12', author: 'Ananya Iyer', note: 'Added ±0.05mm focal drift alarm rule.', status: 'APPROVED' }],
    comments: [],
  },
  {
    id: 'DOC-2026-0007',
    title: 'Batch 12 Environmental Stress Screening Results',
    folder: 'Test Results',
    project: 'PRJ-2026-0001',
    version: '1.0',
    status: 'APPROVED',
    owner: 'Vikram Rao',
    updatedAt: '2026-12-23',
    fileSize: '690 KB',
    mimeType: 'application/pdf',
    summary: 'Thermal cycling (-40°C to +85°C) and random vibration summary showing 100% pass across 50 sampled units.',
    revisions: [{ rev: '1.0', date: '2026-12-23', author: 'Vikram Rao', note: 'Uploaded raw chamber logs.', status: 'APPROVED' }],
    comments: [],
  },
  {
    id: 'DOC-2026-0008',
    title: 'RoHS & REACH Compliance Declaration 2026',
    folder: 'Compliance Documents',
    project: 'PRJ-2026-0004',
    version: '2026.2',
    status: 'APPROVED',
    owner: 'Ananya Iyer',
    updatedAt: '2026-11-29',
    fileSize: '215 KB',
    mimeType: 'application/pdf',
    summary: 'Full material declaration confirming zero restricted substances above threshold across active SKUs.',
    revisions: [{ rev: '2026.2', date: '2026-11-29', author: 'Ananya Iyer', note: 'Updated supplier declarations.', status: 'APPROVED' }],
    comments: [],
  },
];

export const INITIAL_NOTIFICATIONS = [
  { id: 'n1', type: 'QUALITY_ISSUE', severity: 'CRITICAL', title: 'CRITICAL NCR Open: NCR-2026-0001', message: 'Optical lens misalignment on MD-400 batch (6 units affected). CAPA required.', time: '18 mins ago', read: false },
  { id: 'n2', type: 'SHIPMENT_ALERT', severity: 'WARNING', title: 'Shipment Delayed: SHP-2026-0002', message: 'FedEx Priority from Munich to Pune held at customs inspection.', time: '1 hour ago', read: false },
  { id: 'n3', type: 'CERT_EXPIRY', severity: 'WARNING', title: 'Certification Expiring Soon: ISO 9001:2015', message: 'Bengaluru Plant 1 certificate expires in 20 days (Jan 19, 2027).', time: '3 hours ago', read: false },
  { id: 'n4', type: 'PROJECT_DELAY', severity: 'HIGH', title: 'Milestone Delayed: DVT Optical Calibration Gate', message: 'PRJ-2026-0002 missed target gate date by 7 days.', time: '5 hours ago', read: false },
  { id: 'n5', type: 'APPROVAL_REQUIRED', severity: 'INFO', title: 'Document Pending Approval: ECO-2026-19', message: 'Optical Jig Dowel Pin Upgrade awaits engineering sign-off.', time: 'Yesterday', read: true },
];

export const RECENT_ACTIVITIES = [
  { id: 'a1', category: 'QUALITY', title: 'NCR-2026-0001 escalated to CAPA Required', meta: 'Ananya Iyer · MD-400 Optical Sensor', time: '18m ago' },
  { id: 'a2', category: 'SHIPMENT', title: 'SHP-2026-0002 flagged delayed at Pune Customs', meta: 'FedEx Priority · Lumina Optics', time: '1h ago' },
  { id: 'a3', category: 'DOCUMENT', title: 'AV-900 Mechanical Outline Rev 3.1 submitted', meta: 'Karthik Reddy · Pending Approval', time: '4h ago' },
  { id: 'a4', category: 'PROJECT', title: 'AV-900 Flight Controller hit 82% progress', meta: 'Priya Nair · Production Batch 1', time: '6h ago' },
  { id: 'a5', category: 'PRODUCTION', title: 'WO-2026-0003 completed (288/300 yield 99%)', meta: 'Bengaluru Plant 1 · LINE-SMT-02', time: 'Yesterday' },
];

export const UPCOMING_DEADLINES = [
  { id: 'd1', type: 'DELIVERY', title: 'WO-2026-0001 Batch 1 Completion', subtitle: 'AeroDyne · AV-900-PCB', date: '2027-01-04', urgency: 'HIGH' },
  { id: 'd2', type: 'QUALITY', title: 'NCR-2026-0001 Containment Review', subtitle: 'MedCore · Optical Jig #2', date: '2027-01-06', urgency: 'CRITICAL' },
  { id: 'd3', type: 'CERT', title: 'ISO 9001:2015 Certificate Renewal', subtitle: 'Bengaluru Plant 1 · TUV SUD', date: '2027-01-19', urgency: 'WARNING' },
  { id: 'd4', type: 'MILESTONE', title: 'AR-720 Mass Production Batch 2', subtitle: 'Apex Robotics · Chennai Plant', date: '2027-01-31', urgency: 'NORMAL' },
];

export const PORTFOLIO_ANALYTICS_SERIES = [
  { month: 'Jul', otd: 93.2, capacity: 78, quality: 96.8, serviceSla: 92.0 },
  { month: 'Aug', otd: 94.8, capacity: 81, quality: 97.4, serviceSla: 93.4 },
  { month: 'Sep', otd: 95.6, capacity: 84, quality: 97.9, serviceSla: 94.8 },
  { month: 'Oct', otd: 92.9, capacity: 86, quality: 96.5, serviceSla: 91.5 },
  { month: 'Nov', otd: 96.4, capacity: 83, quality: 98.1, serviceSla: 95.9 },
  { month: 'Dec', otd: 95.1, capacity: 85, quality: 97.7, serviceSla: 95.2 },
];

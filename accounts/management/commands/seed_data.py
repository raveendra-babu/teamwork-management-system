from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import Organization, User, UserProfile
from after_sales.models import EOLNotice, RMARequest, RepairCase, SparePart, WarrantyClaim
from after_sales.services import consume_spare_part_for_repair
from documents.models import BOMItem, BOMRecord, Document, DocumentApproval, DocumentRevision, EngineeringDrawing
from notifications.models import AlertRule
from notifications.services import generate_system_alerts
from production.models import Facility, ProductionLine, ProductionOutputLog, QualityInspection, WorkOrder
from projects.models import Program, Project, ProjectActivity, ProjectMilestone
from projects.services import recalculate_project_progress
from quality.models import Audit, CAPARecord, Certification, DefectRecord, NonConformanceReport
from quality.services import refresh_certification_statuses
from supply_chain.models import InventoryItem, PurchaseOrder, PurchaseOrderItem, Shipment, Supplier
from supply_chain.services import recalculate_po_total


class Command(BaseCommand):
    help = 'Seed realistic sample data for Nexgile – FactoryIQ across all 9 apps (idempotent).'

    @transaction.atomic
    def handle(self, *args, **options):
        today = timezone.now().date()
        now = timezone.now()

        # 1. Organizations
        nexgile, _ = Organization.objects.get_or_create(
            code='NEXGILE',
            defaults={
                'name': 'Nexgile Manufacturing Corp',
                'org_type': Organization.OrgType.INTERNAL,
                'industry': 'Precision Electronics & Industrial Manufacturing',
                'contact_email': 'ops@nexgile.example',
                'country': 'India',
            },
        )
        aerodyne, _ = Organization.objects.get_or_create(
            code='CUST-AERO',
            defaults={
                'name': 'AeroDyne Systems Ltd',
                'org_type': Organization.OrgType.CUSTOMER,
                'industry': 'Aerospace & Defense',
                'contact_email': 'supply@aerodyne.example',
                'country': 'USA',
            },
        )
        medcore, _ = Organization.objects.get_or_create(
            code='CUST-MED',
            defaults={
                'name': 'MedCore Diagnostics Inc',
                'org_type': Organization.OrgType.CUSTOMER,
                'industry': 'Medical Devices',
                'contact_email': 'quality@medcore.example',
                'country': 'Germany',
            },
        )

        # 2. Users across all roles
        def make_user(email, username, first, last, role, org, dept, title, emp_id='', superuser=False):
            user_type = User.UserType.INTERNAL if role in User.INTERNAL_ROLE_SET else User.UserType.CUSTOMER
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'username': username,
                    'first_name': first,
                    'last_name': last,
                    'role': role,
                    'user_type': user_type,
                    'organization': org,
                    'department': dept,
                    'job_title': title,
                    'employee_id': emp_id,
                    'is_verified': True,
                    'is_staff': superuser,
                    'is_superuser': superuser,
                },
            )
            if created:
                user.set_password('FactoryIQ@2026')
                user.save()
            UserProfile.objects.get_or_create(user=user, defaults={'timezone': 'Asia/Kolkata'})
            return user

        admin_user = make_user('admin@nexgile.example', 'admin', 'Arjun', 'Mehta', User.Role.ADMIN, nexgile, 'IT', 'Platform Admin', 'EMP-001', superuser=True)
        pm_user = make_user('pm@nexgile.example', 'priya_pm', 'Priya', 'Nair', User.Role.PROGRAM_MANAGER, nexgile, 'Programs', 'Senior Program Manager', 'EMP-002')
        prod_user = make_user('production@nexgile.example', 'vikram_prod', 'Vikram', 'Rao', User.Role.PRODUCTION_MANAGER, nexgile, 'Manufacturing', 'Plant Manager', 'EMP-003')
        qa_user = make_user('quality@nexgile.example', 'ananya_qa', 'Ananya', 'Iyer', User.Role.QUALITY_ENGINEER, nexgile, 'Quality', 'Lead Quality Engineer', 'EMP-004')
        sc_user = make_user('supply@nexgile.example', 'rohan_sc', 'Rohan', 'Kulkarni', User.Role.SUPPLY_CHAIN_MANAGER, nexgile, 'Supply Chain', 'Procurement Lead', 'EMP-005')
        sup_user = make_user('support@nexgile.example', 'neha_sup', 'Neha', 'Sharma', User.Role.SUPPORT_ENGINEER, nexgile, 'After-Sales', 'RMA Engineer', 'EMP-006')
        doc_user = make_user('docs@nexgile.example', 'karthik_doc', 'Karthik', 'Reddy', User.Role.DOCUMENT_CONTROLLER, nexgile, 'Engineering', 'Document Controller', 'EMP-007')
        cust_aero = make_user('buyer@aerodyne.example', 'elena_aero', 'Elena', 'Vance', User.Role.CUSTOMER_ADMIN, aerodyne, 'Procurement', 'Supplier Quality Director')
        cust_med = make_user('viewer@medcore.example', 'lukas_med', 'Lukas', 'Weber', User.Role.CUSTOMER_VIEWER, medcore, 'Operations', 'Program Coordinator')

        # 3. Programs & Projects
        prog_aero, _ = Program.objects.get_or_create(
            code='PRG-2026-0001',
            defaults={
                'name': 'Next-Gen Avionics Control Suite',
                'description': 'High-reliability avionics power & telemetry controller program.',
                'customer_org': aerodyne,
                'manager': pm_user,
                'status': Program.Status.ACTIVE,
                'start_date': today - timedelta(days=120),
                'target_end_date': today + timedelta(days=180),
            },
        )
        prog_med, _ = Program.objects.get_or_create(
            code='PRG-2026-0002',
            defaults={
                'name': 'Portable Diagnostic Analyzer Series',
                'description': 'ISO 13485 compliant clinical diagnostic analyzer manufacturing.',
                'customer_org': medcore,
                'manager': pm_user,
                'status': Program.Status.ACTIVE,
                'start_date': today - timedelta(days=90),
                'target_end_date': today + timedelta(days=210),
            },
        )

        prj1, _ = Project.objects.get_or_create(
            code='PRJ-2026-0001',
            defaults={
                'program': prog_aero,
                'customer_org': aerodyne,
                'name': 'AV-900 Flight Controller Board',
                'description': 'SMT assembly, conformal coating, and environmental stress screening.',
                'stage': Project.Stage.PRODUCTION,
                'health_status': Project.HealthStatus.ON_TRACK,
                'priority': Project.Priority.CRITICAL,
                'project_manager': pm_user,
                'start_date': today - timedelta(days=110),
                'target_date': today + timedelta(days=90),
                'budget': Decimal('450000.00'),
                'spent_budget': Decimal('280000.00'),
            },
        )
        prj1.team_members.add(pm_user, prod_user, qa_user, doc_user)

        prj2, _ = Project.objects.get_or_create(
            code='PRJ-2026-0002',
            defaults={
                'program': prog_med,
                'customer_org': medcore,
                'name': 'MD-400 Optical Sensor Module',
                'description': 'NPI pilot build for high-precision optical diagnostic head.',
                'stage': Project.Stage.NPI,
                'health_status': Project.HealthStatus.DELAYED,
                'priority': Project.Priority.HIGH,
                'project_manager': pm_user,
                'start_date': today - timedelta(days=75),
                'target_date': today + timedelta(days=45),
                'budget': Decimal('320000.00'),
                'spent_budget': Decimal('245000.00'),
            },
        )
        prj2.team_members.add(pm_user, qa_user, sc_user)

        prj3, _ = Project.objects.get_or_create(
            code='PRJ-2026-0003',
            defaults={
                'program': prog_aero,
                'customer_org': aerodyne,
                'name': 'AV-950 Redundant Power Bus',
                'description': 'Early-stage R&D thermal modeling and schematic capture.',
                'stage': Project.Stage.R_AND_D,
                'health_status': Project.HealthStatus.AT_RISK,
                'priority': Project.Priority.MEDIUM,
                'project_manager': pm_user,
                'start_date': today - timedelta(days=30),
                'target_date': today + timedelta(days=150),
                'budget': Decimal('180000.00'),
                'spent_budget': Decimal('52000.00'),
            },
        )

        # Milestones
        milestones_spec = [
            (prj1, 'Design Freeze & DFM Review', Project.Stage.R_AND_D, ProjectMilestone.Status.COMPLETED, today - timedelta(days=80), 2, 100),
            (prj1, 'NPI Pilot Run (50 units)', Project.Stage.NPI, ProjectMilestone.Status.COMPLETED, today - timedelta(days=40), 3, 100),
            (prj1, 'Full Production Ramp Batch 1', Project.Stage.PRODUCTION, ProjectMilestone.Status.IN_PROGRESS, today + timedelta(days=20), 5, 65),
            (prj2, 'EVT Prototype Sign-Off', Project.Stage.R_AND_D, ProjectMilestone.Status.COMPLETED, today - timedelta(days=45), 2, 100),
            (prj2, 'DVT Optical Calibration Gate', Project.Stage.NPI, ProjectMilestone.Status.DELAYED, today - timedelta(days=7), 4, 40),
            (prj3, 'Thermal Simulation Report', Project.Stage.R_AND_D, ProjectMilestone.Status.IN_PROGRESS, today + timedelta(days=14), 3, 30),
        ]
        for proj, title, stage, st, due, weight, pct in milestones_spec:
            ProjectMilestone.objects.get_or_create(
                project=proj,
                title=title,
                defaults={
                    'stage': stage,
                    'status': st,
                    'due_date': due,
                    'completed_date': due if st == ProjectMilestone.Status.COMPLETED else None,
                    'owner': pm_user,
                    'weight': weight,
                    'completion_percent': pct,
                },
            )
        for p in (prj1, prj2, prj3):
            recalculate_project_progress(p)
            if not p.activities.exists():
                ProjectActivity.objects.create(
                    project=p, actor=pm_user,
                    action_type=ProjectActivity.ActionType.CREATED,
                    summary=f'Initial seed activity for {p.code} ({p.stage}).',
                )

        # 4. Facilities, Production Lines, Work Orders & Inspections
        fac_blr, _ = Facility.objects.get_or_create(
            code='FAC-BLR-01',
            defaults={
                'name': 'Nexgile Bengaluru Precision Plant',
                'location': 'Peenya Industrial Area, Phase IV',
                'city': 'Bengaluru',
                'country': 'India',
                'timezone': 'Asia/Kolkata',
                'capacity_per_day': 1500,
                'manager': prod_user,
                'status': Facility.Status.OPERATIONAL,
            },
        )
        fac_pun, _ = Facility.objects.get_or_create(
            code='FAC-PUN-02',
            defaults={
                'name': 'Nexgile Pune Cleanroom Facility',
                'location': 'Chakan MIDC Zone II',
                'city': 'Pune',
                'country': 'India',
                'timezone': 'Asia/Kolkata',
                'capacity_per_day': 800,
                'manager': prod_user,
                'status': Facility.Status.OPERATIONAL,
            },
        )
        line_smt1, _ = ProductionLine.objects.get_or_create(
            code='LINE-SMT-01',
            defaults={
                'facility': fac_blr, 'name': 'High-Speed SMT Line 1',
                'line_type': ProductionLine.LineType.SMT, 'capacity_per_hour': 120,
                'supervisor': prod_user, 'status': ProductionLine.Status.ACTIVE,
            },
        )
        line_asm2, _ = ProductionLine.objects.get_or_create(
            code='LINE-ASM-02',
            defaults={
                'facility': fac_pun, 'name': 'Medical Optical Cleanroom Line',
                'line_type': ProductionLine.LineType.ASSEMBLY, 'capacity_per_hour': 45,
                'supervisor': prod_user, 'status': ProductionLine.Status.ACTIVE,
            },
        )

        wo1, _ = WorkOrder.objects.get_or_create(
            order_number='WO-2026-0001',
            defaults={
                'project': prj1, 'facility': fac_blr, 'production_line': line_smt1,
                'product_sku': 'AV-900-PCB', 'product_name': 'Flight Controller Main PCB',
                'planned_quantity': 500, 'actual_quantity': 420, 'scrap_quantity': 8, 'rework_quantity': 5,
                'status': WorkOrder.Status.IN_PROGRESS, 'priority': WorkOrder.Priority.HIGH,
                'planned_start': now - timedelta(days=10), 'planned_end': now + timedelta(days=5),
                'actual_start': now - timedelta(days=10), 'assigned_to': prod_user,
            },
        )
        wo2, _ = WorkOrder.objects.get_or_create(
            order_number='WO-2026-0002',
            defaults={
                'project': prj2, 'facility': fac_pun, 'production_line': line_asm2,
                'product_sku': 'MD-400-OPT', 'product_name': 'Optical Sensor Sub-Assembly',
                'planned_quantity': 120, 'actual_quantity': 85, 'scrap_quantity': 6, 'rework_quantity': 4,
                'status': WorkOrder.Status.ON_HOLD, 'priority': WorkOrder.Priority.URGENT,
                'planned_start': now - timedelta(days=15), 'planned_end': now - timedelta(days=1),
                'actual_start': now - timedelta(days=14), 'assigned_to': prod_user,
                'notes': 'Held pending optical lens alignment NCR investigation.',
            },
        )
        ProductionOutputLog.objects.get_or_create(
            work_order=wo1, log_date=today - timedelta(days=1), shift=ProductionOutputLog.Shift.MORNING,
            defaults={'good_quantity': 210, 'defect_quantity': 3, 'downtime_minutes': 15, 'operator': prod_user},
        )
        ins1, _ = QualityInspection.objects.get_or_create(
            inspection_number='INS-2026-0001',
            defaults={
                'work_order': wo1, 'production_line': line_smt1,
                'inspection_type': QualityInspection.InspectionType.IPQC,
                'inspector': qa_user, 'inspected_at': now - timedelta(days=2),
                'sample_size': 50, 'passed_quantity': 49, 'failed_quantity': 1,
                'result': QualityInspection.Result.PASS,
                'remarks': 'AOI check passed within tolerance.',
            },
        )
        ins2, _ = QualityInspection.objects.get_or_create(
            inspection_number='INS-2026-0002',
            defaults={
                'work_order': wo2, 'production_line': line_asm2,
                'inspection_type': QualityInspection.InspectionType.FQC,
                'inspector': qa_user, 'inspected_at': now - timedelta(days=1),
                'sample_size': 30, 'passed_quantity': 24, 'failed_quantity': 6,
                'result': QualityInspection.Result.FAIL,
                'remarks': 'Optical focal shift observed outside ±0.05mm spec.',
            },
        )

        # 5. Quality: NCR, CAPA, Audit, Certification, Defects
        ncr1, _ = NonConformanceReport.objects.get_or_create(
            ncr_number='NCR-2026-0001',
            defaults={
                'title': 'Optical lens misalignment on MD-400 batch',
                'description': '6 of 30 units failed FQC focal calibration.',
                'project': prj2, 'work_order': wo2, 'inspection': ins2,
                'reported_by': qa_user, 'assigned_to': qa_user,
                'source': NonConformanceReport.Source.INTERNAL,
                'severity': NonConformanceReport.Severity.CRITICAL,
                'status': NonConformanceReport.Status.CAPA_REQUIRED,
                'affected_quantity': 6,
                'containment_action': 'Lot quarantined in hold cage #3.',
                'root_cause': 'Fixture wear on alignment jig #2.',
                'due_date': today + timedelta(days=7),
            },
        )
        CAPARecord.objects.get_or_create(
            capa_number='CAPA-2026-0001',
            defaults={
                'ncr': ncr1, 'project': prj2,
                'title': 'Replace jig #2 and implement preventive calibration cycle',
                'capa_type': CAPARecord.CAPAType.CORRECTIVE,
                'problem_statement': 'Excessive focal drift detected during FQC.',
                'root_cause_analysis': '5-Why identified worn dowel pins in alignment fixture.',
                'corrective_action': 'Install hardened pins and re-qualify fixture.',
                'preventive_action': 'Add bi-weekly fixture gauge check to PM schedule.',
                'owner': qa_user,
                'status': CAPARecord.Status.IN_PROGRESS,
                'target_date': today - timedelta(days=2),
            },
        )
        aud1, _ = Audit.objects.get_or_create(
            audit_number='AUD-2026-0001',
            defaults={
                'title': 'Q4 ISO 9001 Internal Process Audit',
                'audit_type': Audit.AuditType.ISO,
                'facility': fac_blr, 'project': prj1, 'lead_auditor': qa_user,
                'scheduled_date': today - timedelta(days=20),
                'completed_date': today - timedelta(days=18),
                'score': Decimal('94.50'), 'status': Audit.Status.COMPLETED,
                'findings_summary': 'Minor observation on ESD mat log retention.',
            },
        )
        aud1.auditors.add(qa_user, doc_user)

        Certification.objects.get_or_create(
            cert_number='CERT-ISO9001-BLR',
            defaults={
                'name': 'ISO 9001:2015 Quality Management',
                'standard': 'ISO 9001:2015', 'issuing_body': 'TUV SUD',
                'facility': fac_blr,
                'issue_date': today - timedelta(days=340),
                'expiry_date': today + timedelta(days=20),
                'status': Certification.Status.EXPIRING_SOON,
                'scope': 'Design and assembly of industrial electronics.',
            },
        )
        Certification.objects.get_or_create(
            cert_number='CERT-ISO13485-PUN',
            defaults={
                'name': 'ISO 13485:2016 Medical Devices',
                'standard': 'ISO 13485:2016', 'issuing_body': 'BSI Assurance',
                'facility': fac_pun,
                'issue_date': today - timedelta(days=200),
                'expiry_date': today + timedelta(days=530),
                'status': Certification.Status.ACTIVE,
                'scope': 'Cleanroom assembly of diagnostic optical modules.',
            },
        )
        refresh_certification_statuses()

        DefectRecord.objects.get_or_create(
            defect_code='DEF-OPT-001',
            defaults={
                'category': DefectRecord.Category.DIMENSIONAL,
                'description': 'Lens housing focal offset > 0.05mm.',
                'work_order': wo2, 'ncr': ncr1, 'quantity': 6,
                'severity': DefectRecord.Severity.CRITICAL,
                'detected_by': qa_user, 'detected_at': now - timedelta(days=1),
            },
        )

        # 6. Supply Chain: Suppliers, PO, Inventory, Shipments
        sup1, _ = Supplier.objects.get_or_create(
            code='SUP-SEMI-01',
            defaults={
                'name': 'Vertex Semiconductors Pvt Ltd',
                'contact_person': 'Suresh Menon', 'email': 'sales@vertexsemi.example',
                'country': 'India', 'category': Supplier.Category.ELECTRONICS,
                'lead_time_days': 21, 'rating': Decimal('4.70'),
                'status': Supplier.Status.PREFERRED, 'is_iso_certified': True,
            },
        )
        sup2, _ = Supplier.objects.get_or_create(
            code='SUP-OPT-02',
            defaults={
                'name': 'Lumina Precision Optics GmbH',
                'contact_person': 'Hannah Becker', 'email': 'orders@luminaoptics.example',
                'country': 'Germany', 'category': Supplier.Category.MECHANICAL,
                'lead_time_days': 28, 'rating': Decimal('4.35'),
                'status': Supplier.Status.ACTIVE, 'is_iso_certified': True,
            },
        )

        po1, _ = PurchaseOrder.objects.get_or_create(
            po_number='PO-2026-0001',
            defaults={
                'supplier': sup1, 'project': prj1, 'created_by': sc_user,
                'status': PurchaseOrder.Status.PARTIALLY_RECEIVED,
                'order_date': today - timedelta(days=30),
                'expected_delivery_date': today + timedelta(days=5),
                'currency': 'USD',
            },
        )
        PurchaseOrderItem.objects.get_or_create(
            purchase_order=po1, part_number='MCU-ARM-M7',
            defaults={
                'description': '32-bit Automotive Grade Microcontroller',
                'quantity_ordered': 600, 'quantity_received': 400,
                'unit_price': Decimal('14.50'),
            },
        )
        recalculate_po_total(po1)

        inv_mcu, _ = InventoryItem.objects.get_or_create(
            sku='MCU-ARM-M7',
            defaults={
                'name': 'ARM Cortex-M7 MCU', 'category': 'Electronics',
                'facility': fac_blr, 'supplier': sup1,
                'quantity_on_hand': 420, 'quantity_reserved': 180, 'reorder_level': 150,
                'unit_cost': Decimal('14.50'), 'storage_bin': 'A-12-03',
                'last_restocked_at': now - timedelta(days=5),
            },
        )
        inv_lens, _ = InventoryItem.objects.get_or_create(
            sku='LENS-OPT-400',
            defaults={
                'name': 'Precision Quartz Focusing Lens', 'category': 'Optics',
                'facility': fac_pun, 'supplier': sup2,
                'quantity_on_hand': 35, 'quantity_reserved': 20, 'reorder_level': 25,
                'unit_cost': Decimal('48.00'), 'storage_bin': 'CR-02-01',
                'last_restocked_at': now - timedelta(days=20),
            },
        )

        Shipment.objects.get_or_create(
            tracking_number='SHP-2026-0001',
            defaults={
                'purchase_order': po1, 'project': prj1, 'customer_org': aerodyne,
                'direction': Shipment.Direction.INBOUND, 'carrier': 'DHL Express',
                'origin': 'Hyderabad, India', 'destination': 'Bengaluru, India',
                'status': Shipment.Status.DELIVERED,
                'shipped_date': today - timedelta(days=12),
                'estimated_arrival': today - timedelta(days=8),
                'actual_arrival': today - timedelta(days=9),
                'weight_kg': Decimal('42.50'),
            },
        )
        Shipment.objects.get_or_create(
            tracking_number='SHP-2026-0002',
            defaults={
                'project': prj2, 'customer_org': medcore,
                'direction': Shipment.Direction.INBOUND, 'carrier': 'FedEx Priority',
                'origin': 'Munich, Germany', 'destination': 'Pune, India',
                'status': Shipment.Status.DELAYED,
                'shipped_date': today - timedelta(days=10),
                'estimated_arrival': today - timedelta(days=1),
                'weight_kg': Decimal('18.20'),
                'notes': 'Held at customs inspection.',
            },
        )

        # 7. After-Sales: Spare Parts, RMA, Repair, Warranty Claim, EOL Notice
        sp1, _ = SparePart.objects.get_or_create(
            part_number='SP-LENS-400',
            defaults={
                'name': 'MD-400 Replacement Lens Kit',
                'inventory_item': inv_lens, 'unit_price': Decimal('65.00'),
                'stock_quantity': 18, 'reorder_level': 5, 'status': SparePart.Status.AVAILABLE,
            },
        )
        sp1.compatible_projects.add(prj2)

        rma1, _ = RMARequest.objects.get_or_create(
            rma_number='RMA-2026-0001',
            defaults={
                'customer_org': medcore, 'project': prj2,
                'requested_by': cust_med, 'assigned_to': sup_user,
                'product_sku': 'MD-400-OPT', 'serial_number': 'MD400-SN-00192',
                'quantity': 1, 'issue_category': RMARequest.IssueCategory.WARRANTY,
                'description': 'Intermittent calibration error code E-14 in field clinic.',
                'status': RMARequest.Status.REPAIRING,
                'resolution_type': RMARequest.ResolutionType.REPAIR,
            },
        )
        repair1, repair_created = RepairCase.objects.get_or_create(
            case_number='RPR-2026-0001',
            defaults={
                'rma': rma1, 'technician': sup_user,
                'diagnosis': 'Drifted optical element inside sealed housing.',
                'labor_hours': Decimal('2.50'), 'status': RepairCase.Status.IN_PROGRESS,
                'started_at': now - timedelta(days=1),
            },
        )
        if repair_created:
            consume_spare_part_for_repair(repair1, sp1, 1)

        WarrantyClaim.objects.get_or_create(
            claim_number='WRN-2026-0001',
            defaults={
                'customer_org': medcore, 'project': prj2, 'rma': rma1,
                'product_sku': 'MD-400-OPT', 'serial_number': 'MD400-SN-00192',
                'purchase_date': today - timedelta(days=180),
                'warranty_expiry_date': today + timedelta(days=185),
                'claim_amount': Decimal('450.00'),
                'status': WarrantyClaim.Status.APPROVED,
                'reviewed_by': sup_user, 'reviewed_at': now - timedelta(days=1),
                'decision_notes': 'Covered under standard 12-month warranty.',
            },
        )
        EOLNotice.objects.get_or_create(
            notice_number='EOL-2026-0001',
            defaults={
                'title': 'End-of-Life Notice: AV-800 Legacy Power Module',
                'project': prj1, 'product_sku': 'AV-800-PWR',
                'description': 'Legacy module transitioning to AV-950 Redundant Power Bus.',
                'last_time_buy_date': today + timedelta(days=120),
                'end_of_service_date': today + timedelta(days=480),
                'replacement_sku': 'AV-950-PWR',
                'status': EOLNotice.Status.PUBLISHED,
                'issued_by': sup_user, 'published_at': now - timedelta(days=15),
            },
        )

        # 8. Documents, Revisions, Approvals, BOM, Engineering Drawing
        doc1, _ = Document.objects.get_or_create(
            doc_number='DOC-2026-0001',
            defaults={
                'title': 'AV-900 Flight Controller Assembly Specification',
                'doc_type': Document.DocType.SPEC, 'project': prj1,
                'customer_org': aerodyne, 'owner': doc_user,
                'current_version': '2.0', 'status': Document.Status.APPROVED,
                'tags': ['avionics', 'smt', 'ipc-class-3'], 'is_customer_visible': True,
            },
        )
        rev1, _ = DocumentRevision.objects.get_or_create(
            document=doc1, revision_number='2.0',
            defaults={
                'file_name': 'AV-900_Spec_v2.0.pdf', 'file_size': 248320,
                'mime_type': 'application/pdf',
                'change_summary': 'Updated conformal coating thickness tolerance.',
                'uploaded_by': doc_user,
                'approval_status': DocumentRevision.ApprovalStatus.APPROVED,
                'is_current': True,
            },
        )
        DocumentApproval.objects.get_or_create(
            revision=rev1, approver=qa_user,
            defaults={
                'decision': DocumentApproval.Decision.APPROVED,
                'comments': 'Verified against IPC-A-610 Class 3 requirements.',
                'decided_at': now - timedelta(days=10),
            },
        )
        bom1, _ = BOMRecord.objects.get_or_create(
            bom_number='BOM-2026-0001',
            defaults={
                'project': prj1, 'document': doc1,
                'product_sku': 'AV-900-PCB', 'product_name': 'Flight Controller Main PCB',
                'version': '1.2', 'status': BOMRecord.Status.ACTIVE,
                'created_by': doc_user,
            },
        )
        BOMItem.objects.get_or_create(
            bom=bom1, line_number=1,
            defaults={
                'part_number': 'MCU-ARM-M7', 'description': 'Main Flight Microcontroller',
                'reference_designator': 'U1', 'quantity_per_assembly': Decimal('1.0000'),
                'unit_cost': Decimal('14.50'), 'supplier': sup1, 'is_critical': True,
            },
        )
        EngineeringDrawing.objects.get_or_create(
            drawing_number='DRW-2026-0001',
            defaults={
                'title': 'AV-900 Enclosure Mechanical Outline',
                'project': prj1, 'cad_format': EngineeringDrawing.CADFormat.STEP,
                'scale': '1:2', 'sheet_size': 'A2',
                'drawn_by': doc_user, 'checked_by': qa_user,
                'status': EngineeringDrawing.Status.RELEASED,
            },
        )

        # 9. Alert Rules & Generated Notifications
        rules = [
            ('Project Delay Monitor', 'PROJECT_DELAY', 0, ['ADMIN', 'PROGRAM_MANAGER']),
            ('Critical Quality Issue Monitor', 'QUALITY_ISSUE', 0, ['ADMIN', 'QUALITY_ENGINEER', 'PRODUCTION_MANAGER']),
            ('Shipment Delay Monitor', 'SHIPMENT_ALERT', 0, ['ADMIN', 'SUPPLY_CHAIN_MANAGER']),
            ('Certification Expiry Monitor', 'CERT_EXPIRY', 30, ['ADMIN', 'QUALITY_ENGINEER']),
        ]
        for name, ntype, days, roles in rules:
            AlertRule.objects.get_or_create(
                name=name,
                defaults={'notification_type': ntype, 'threshold_days': days, 'target_roles': roles, 'is_active': True},
            )
        alert_summary = generate_system_alerts()

        self.stdout.write(self.style.SUCCESS(
            f'Seed complete! Demo password for all seeded accounts: FactoryIQ@2026. Alerts generated: {alert_summary}'
        ))
        self.stdout.write('Sample logins: admin@nexgile.example, pm@nexgile.example, quality@nexgile.example, buyer@aerodyne.example')

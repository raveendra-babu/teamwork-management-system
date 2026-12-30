from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from accounts.models import User
from documents.models import Document
from production.models import WorkOrder
from projects.models import Project
from quality.models import CAPARecord, NonConformanceReport
from after_sales.models import RMARequest


class FactoryIQAPISmokeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_data')

    def setUp(self):
        self.client = APIClient()

    def _login(self, email, password='FactoryIQ@2026'):
        resp = self.client.post(
            '/api/v1/accounts/auth/login/',
            {'email': email, 'password': password},
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK, resp.content)
        token = resp.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        return resp.data

    def test_health_and_openapi_schema(self):
        r1 = self.client.get('/api/health/')
        self.assertEqual(r1.status_code, status.HTTP_200_OK)
        r2 = self.client.get('/api/schema/')
        self.assertEqual(r2.status_code, status.HTTP_200_OK)

    def test_public_registration_enforces_customer_role(self):
        resp = self.client.post(
            '/api/v1/accounts/auth/register/',
            {
                'email': 'newcust@aerodyne.example',
                'password': 'SecurePassword@99',
                'password_confirm': 'SecurePassword@99',
                'first_name': 'Sam',
                'last_name': 'Tester',
                'organization_code': 'CUST-AERO',
                'role': 'ADMIN',  # Attempted privilege escalation must be ignored
            },
            format='json',
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED, resp.content)
        user = User.objects.get(email='newcust@aerodyne.example')
        self.assertEqual(user.role, User.Role.CUSTOMER_VIEWER)
        self.assertEqual(user.user_type, User.UserType.CUSTOMER)

    def test_customer_isolation_and_rbac(self):
        self._login('buyer@aerodyne.example')
        resp = self.client.get('/api/v1/projects/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        codes = {item['code'] for item in resp.data['results']}
        self.assertIn('PRJ-2026-0001', codes)
        self.assertNotIn('PRJ-2026-0002', codes)  # MedCore project hidden!

        # Customer cannot access internal suppliers list
        sup_resp = self.client.get('/api/v1/supply-chain/suppliers/')
        self.assertEqual(sup_resp.status_code, status.HTTP_403_FORBIDDEN)

        # Customer cannot create a project
        create_resp = self.client.post(
            '/api/v1/projects/',
            {'name': 'Blocked Project'},
            format='json',
        )
        self.assertEqual(create_resp.status_code, status.HTTP_403_FORBIDDEN)

        # Customer cannot view another org's defects or audits
        defect_resp = self.client.get('/api/v1/quality/defects/')
        self.assertEqual(defect_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(defect_resp.data['results']), 0)

        # Customer submitting an RMA cannot spoof another org's customer_org ID
        from accounts.models import Organization
        medcore = Organization.objects.get(code='CUST-MED')
        rma_resp = self.client.post(
            '/api/v1/after-sales/rmas/',
            {
                'customer_org': medcore.id,
                'product_sku': 'AV-900-PCB',
                'quantity': 1,
                'description': 'Board DOA on arrival',
            },
            format='json',
        )
        self.assertEqual(rma_resp.status_code, status.HTTP_201_CREATED, rma_resp.content)
        self.assertEqual(rma_resp.data['customer_org_name'], 'AeroDyne Systems Ltd')

    def test_internal_workflows_across_all_apps(self):
        self._login('admin@nexgile.example')

        # Projects: stage transition
        prj2 = Project.objects.get(code='PRJ-2026-0002')
        r = self.client.post(
            f'/api/v1/projects/{prj2.id}/transition-stage/',
            {'stage': 'PRODUCTION', 'note': 'Approved'},
            format='json',
        )
        self.assertEqual(r.status_code, status.HTTP_200_OK, r.content)
        self.assertEqual(r.data['stage'], 'PRODUCTION')

        # Production: log output updates work order actual_quantity
        wo1 = WorkOrder.objects.get(order_number='WO-2026-0001')
        before_qty = wo1.actual_quantity
        r = self.client.post(
            f'/api/v1/production/work-orders/{wo1.id}/log-output/',
            {
                'log_date': str(timezone.now().date()),
                'shift': 'AFTERNOON',
                'good_quantity': 25,
                'defect_quantity': 1,
                'downtime_minutes': 5,
            },
            format='json',
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED, r.content)
        wo1.refresh_from_db()
        self.assertEqual(wo1.actual_quantity, before_qty + 25)

        # Quality: NCR & CAPA transitions
        ncr = NonConformanceReport.objects.get(ncr_number='NCR-2026-0001')
        r = self.client.post(
            f'/api/v1/quality/ncrs/{ncr.id}/transition-status/',
            {'status': 'CLOSED'},
            format='json',
        )
        self.assertEqual(r.status_code, status.HTTP_200_OK, r.content)

        capa = CAPARecord.objects.get(capa_number='CAPA-2026-0001')
        r = self.client.post(
            f'/api/v1/quality/capas/{capa.id}/transition-status/',
            {'status': 'PENDING_VERIFICATION'},
            format='json',
        )
        self.assertEqual(r.status_code, status.HTTP_200_OK, r.content)

        # Supply chain: low-stock endpoint
        r = self.client.get('/api/v1/supply-chain/inventory/low-stock/')
        self.assertEqual(r.status_code, status.HTTP_200_OK)

        # After-sales: RMA transition
        rma = RMARequest.objects.get(rma_number='RMA-2026-0001')
        r = self.client.post(
            f'/api/v1/after-sales/rmas/{rma.id}/transition-status/',
            {'status': 'CLOSED', 'resolution_type': 'REPAIR'},
            format='json',
        )
        self.assertEqual(r.status_code, status.HTTP_200_OK, r.content)

        # Documents: multipart revision upload + approval workflow
        doc = Document.objects.get(doc_number='DOC-2026-0001')
        sample_pdf = SimpleUploadedFile('rev3.pdf', b'%PDF-1.4 test content', content_type='application/pdf')
        r = self.client.post(
            '/api/v1/documents/revisions/',
            {
                'document': doc.id,
                'revision_number': '3.0',
                'file': sample_pdf,
                'change_summary': 'Test upload revision',
            },
            format='multipart',
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED, r.content)
        self.assertEqual(r.data['file_name'], 'rev3.pdf')
        self.assertTrue(len(r.data['checksum_sha256']) == 64)

        # Analytics: dashboard & module endpoints
        for endpoint in ['dashboard', 'projects', 'production', 'quality', 'delivery', 'after-sales']:
            r = self.client.get(f'/api/v1/analytics/{endpoint}/')
            self.assertEqual(r.status_code, status.HTTP_200_OK, endpoint)

        # Notifications: unread count & mark-all-read
        r = self.client.get('/api/v1/notifications/unread-count/')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertGreater(r.data['unread_count'], 0)
        r = self.client.post('/api/v1/notifications/mark-all-read/')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        r = self.client.get('/api/v1/notifications/unread-count/')
        self.assertEqual(r.data['unread_count'], 0)

        # Verify refresh alerts still works
        r = self.client.post('/api/v1/notifications/generate-alerts/')
        self.assertEqual(r.status_code, status.HTTP_200_OK)

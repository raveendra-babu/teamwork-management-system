from rest_framework import serializers

from common.utils import generate_code

from .models import Audit, CAPARecord, Certification, DefectRecord, NonConformanceReport


class NonConformanceReportSerializer(serializers.ModelSerializer):
    project_code = serializers.CharField(source='project.code', read_only=True)
    work_order_number = serializers.CharField(source='work_order.order_number', read_only=True)
    reported_by_email = serializers.EmailField(source='reported_by.email', read_only=True)
    assigned_to_email = serializers.EmailField(source='assigned_to.email', read_only=True)
    capa_count = serializers.IntegerField(source='capas.count', read_only=True)

    class Meta:
        model = NonConformanceReport
        fields = [
            'id', 'ncr_number', 'title', 'description', 'project', 'project_code',
            'work_order', 'work_order_number', 'inspection', 'reported_by', 'reported_by_email',
            'assigned_to', 'assigned_to_email', 'source', 'severity', 'status',
            'affected_quantity', 'containment_action', 'root_cause',
            'due_date', 'closed_at', 'capa_count', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'reported_by', 'closed_at', 'created_at', 'updated_at']
        extra_kwargs = {'ncr_number': {'required': False}}

    def create(self, validated_data):
        if not validated_data.get('ncr_number'):
            validated_data['ncr_number'] = generate_code(
                'NCR', NonConformanceReport, field_name='ncr_number'
            )
        request = self.context.get('request')
        if request:
            validated_data['reported_by'] = request.user
        return super().create(validated_data)


class CAPARecordSerializer(serializers.ModelSerializer):
    ncr_number = serializers.CharField(source='ncr.ncr_number', read_only=True)
    project_code = serializers.CharField(source='project.code', read_only=True)
    owner_email = serializers.EmailField(source='owner.email', read_only=True)
    verified_by_email = serializers.EmailField(source='verified_by.email', read_only=True)

    class Meta:
        model = CAPARecord
        fields = [
            'id', 'capa_number', 'ncr', 'ncr_number', 'project', 'project_code',
            'title', 'capa_type', 'problem_statement', 'root_cause_analysis',
            'corrective_action', 'preventive_action', 'owner', 'owner_email',
            'verified_by', 'verified_by_email', 'status', 'target_date',
            'completed_date', 'effectiveness_notes', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'verified_by', 'created_at', 'updated_at']
        extra_kwargs = {'capa_number': {'required': False}}

    def create(self, validated_data):
        if not validated_data.get('capa_number'):
            validated_data['capa_number'] = generate_code('CAPA', CAPARecord, field_name='capa_number')
        return super().create(validated_data)


class AuditSerializer(serializers.ModelSerializer):
    facility_code = serializers.CharField(source='facility.code', read_only=True)
    lead_auditor_email = serializers.EmailField(source='lead_auditor.email', read_only=True)

    class Meta:
        model = Audit
        fields = [
            'id', 'audit_number', 'title', 'audit_type', 'facility', 'facility_code',
            'project', 'lead_auditor', 'lead_auditor_email', 'auditors',
            'scheduled_date', 'completed_date', 'score', 'status',
            'findings_summary', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {'audit_number': {'required': False}}

    def create(self, validated_data):
        if not validated_data.get('audit_number'):
            validated_data['audit_number'] = generate_code('AUD', Audit, field_name='audit_number')
        return super().create(validated_data)


class CertificationSerializer(serializers.ModelSerializer):
    facility_code = serializers.CharField(source='facility.code', read_only=True)
    facility_name = serializers.CharField(source='facility.name', read_only=True)

    class Meta:
        model = Certification
        fields = [
            'id', 'cert_number', 'name', 'standard', 'issuing_body',
            'facility', 'facility_code', 'facility_name',
            'issue_date', 'expiry_date', 'status', 'scope', 'certificate_url',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, attrs):
        issue = attrs.get('issue_date', getattr(self.instance, 'issue_date', None))
        expiry = attrs.get('expiry_date', getattr(self.instance, 'expiry_date', None))
        if issue and expiry and expiry <= issue:
            raise serializers.ValidationError({'expiry_date': 'Expiry date must be after issue date.'})
        return attrs


class DefectRecordSerializer(serializers.ModelSerializer):
    work_order_number = serializers.CharField(source='work_order.order_number', read_only=True)
    ncr_number = serializers.CharField(source='ncr.ncr_number', read_only=True)
    detected_by_email = serializers.EmailField(source='detected_by.email', read_only=True)

    class Meta:
        model = DefectRecord
        fields = [
            'id', 'defect_code', 'category', 'description', 'work_order',
            'work_order_number', 'ncr', 'ncr_number', 'quantity', 'severity',
            'detected_by', 'detected_by_email', 'detected_at',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'detected_by', 'created_at', 'updated_at']

    def create(self, validated_data):
        request = self.context.get('request')
        if request:
            validated_data['detected_by'] = request.user
        return super().create(validated_data)


class StatusTransitionSerializer(serializers.Serializer):
    status = serializers.CharField(max_length=32)

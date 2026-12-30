from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from common.utils import generate_code

from .models import (
    BOMItem,
    BOMRecord,
    Document,
    DocumentApproval,
    DocumentRevision,
    EngineeringDrawing,
)
from .services import extract_file_metadata, validate_uploaded_file

User = get_user_model()


class DocumentApprovalSerializer(serializers.ModelSerializer):
    approver_email = serializers.EmailField(source='approver.email', read_only=True)

    class Meta:
        model = DocumentApproval
        fields = ['id', 'revision', 'approver', 'approver_email', 'decision', 'comments', 'decided_at', 'created_at']
        read_only_fields = ['id', 'decided_at', 'created_at']


class DocumentRevisionSerializer(serializers.ModelSerializer):
    document_number = serializers.CharField(source='document.doc_number', read_only=True)
    uploaded_by_email = serializers.EmailField(source='uploaded_by.email', read_only=True)
    approvals = DocumentApprovalSerializer(many=True, read_only=True)

    class Meta:
        model = DocumentRevision
        fields = [
            'id', 'document', 'document_number', 'revision_number', 'file',
            'file_name', 'file_size', 'mime_type', 'checksum_sha256',
            'change_summary', 'uploaded_by', 'uploaded_by_email',
            'approval_status', 'is_current', 'approvals', 'created_at', 'updated_at',
        ]
        read_only_fields = [
            'id', 'file_name', 'file_size', 'mime_type', 'checksum_sha256',
            'uploaded_by', 'approval_status', 'is_current', 'created_at', 'updated_at',
        ]

    def validate_file(self, value):
        if value:
            try:
                validate_uploaded_file(value)
            except DjangoValidationError as exc:
                raise serializers.ValidationError(exc.message)
        return value

    def create(self, validated_data):
        uploaded_file = validated_data.get('file')
        if uploaded_file:
            validated_data.update(extract_file_metadata(uploaded_file))
        request = self.context.get('request')
        if request:
            validated_data['uploaded_by'] = request.user
        return super().create(validated_data)


class DocumentSerializer(serializers.ModelSerializer):
    project_code = serializers.CharField(source='project.code', read_only=True)
    customer_org_name = serializers.CharField(source='customer_org.name', read_only=True)
    owner_email = serializers.EmailField(source='owner.email', read_only=True)
    revision_count = serializers.IntegerField(source='revisions.count', read_only=True)

    class Meta:
        model = Document
        fields = [
            'id', 'doc_number', 'title', 'description', 'doc_type',
            'project', 'project_code', 'customer_org', 'customer_org_name',
            'owner', 'owner_email', 'current_version', 'status', 'tags',
            'is_customer_visible', 'revision_count', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'owner', 'created_at', 'updated_at']
        extra_kwargs = {'doc_number': {'required': False}}

    def create(self, validated_data):
        if not validated_data.get('doc_number'):
            validated_data['doc_number'] = generate_code('DOC', Document, field_name='doc_number')
        request = self.context.get('request')
        if request:
            validated_data['owner'] = request.user
        return super().create(validated_data)


class SubmitApprovalSerializer(serializers.Serializer):
    approver_ids = serializers.ListField(
        child=serializers.PrimaryKeyRelatedField(queryset=User.objects.all()),
        allow_empty=False,
    )


class ApprovalDecisionSerializer(serializers.Serializer):
    decision = serializers.ChoiceField(
        choices=[DocumentApproval.Decision.APPROVED, DocumentApproval.Decision.REJECTED]
    )
    comments = serializers.CharField(required=False, allow_blank=True, default='')


class BOMItemSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source='supplier.name', read_only=True)
    extended_cost = serializers.SerializerMethodField()

    class Meta:
        model = BOMItem
        fields = [
            'id', 'bom', 'line_number', 'part_number', 'description',
            'reference_designator', 'quantity_per_assembly', 'unit_of_measure',
            'unit_cost', 'extended_cost', 'supplier', 'supplier_name', 'is_critical',
        ]

    def get_extended_cost(self, obj):
        return round(float(obj.quantity_per_assembly * obj.unit_cost), 2)


class BOMRecordSerializer(serializers.ModelSerializer):
    project_code = serializers.CharField(source='project.code', read_only=True)
    items = BOMItemSerializer(many=True, read_only=True)
    total_estimated_cost = serializers.SerializerMethodField()

    class Meta:
        model = BOMRecord
        fields = [
            'id', 'bom_number', 'project', 'project_code', 'document',
            'product_sku', 'product_name', 'version', 'status',
            'created_by', 'notes', 'total_estimated_cost', 'items',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'updated_at']
        extra_kwargs = {'bom_number': {'required': False}}

    def get_total_estimated_cost(self, obj):
        return round(float(obj.total_estimated_cost), 2)

    def create(self, validated_data):
        if not validated_data.get('bom_number'):
            validated_data['bom_number'] = generate_code('BOM', BOMRecord, field_name='bom_number')
        request = self.context.get('request')
        if request:
            validated_data['created_by'] = request.user
        return super().create(validated_data)


class EngineeringDrawingSerializer(serializers.ModelSerializer):
    project_code = serializers.CharField(source='project.code', read_only=True)
    drawn_by_email = serializers.EmailField(source='drawn_by.email', read_only=True)
    checked_by_email = serializers.EmailField(source='checked_by.email', read_only=True)

    class Meta:
        model = EngineeringDrawing
        fields = [
            'id', 'drawing_number', 'title', 'project', 'project_code', 'document',
            'cad_format', 'scale', 'sheet_size', 'drawn_by', 'drawn_by_email',
            'checked_by', 'checked_by_email', 'status', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {'drawing_number': {'required': False}}

    def create(self, validated_data):
        if not validated_data.get('drawing_number'):
            validated_data['drawing_number'] = generate_code(
                'DRW', EngineeringDrawing, field_name='drawing_number'
            )
        request = self.context.get('request')
        if request and not validated_data.get('drawn_by'):
            validated_data['drawn_by'] = request.user
        return super().create(validated_data)

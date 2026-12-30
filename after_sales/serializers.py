from rest_framework import serializers

from common.utils import generate_code

from .models import EOLNotice, RMARequest, RepairCase, RepairPartUsage, SparePart, WarrantyClaim


class SparePartSerializer(serializers.ModelSerializer):
    class Meta:
        model = SparePart
        fields = [
            'id', 'part_number', 'name', 'description', 'compatible_projects',
            'inventory_item', 'unit_price', 'stock_quantity', 'reorder_level',
            'lead_time_days', 'status', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class RMARequestSerializer(serializers.ModelSerializer):
    customer_org_name = serializers.CharField(source='customer_org.name', read_only=True)
    project_code = serializers.CharField(source='project.code', read_only=True)
    requested_by_email = serializers.EmailField(source='requested_by.email', read_only=True)
    assigned_to_email = serializers.EmailField(source='assigned_to.email', read_only=True)

    class Meta:
        model = RMARequest
        fields = [
            'id', 'rma_number', 'customer_org', 'customer_org_name', 'project',
            'project_code', 'requested_by', 'requested_by_email',
            'assigned_to', 'assigned_to_email', 'product_sku', 'serial_number',
            'quantity', 'issue_category', 'description', 'status',
            'resolution_type', 'requested_at', 'resolved_at',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'requested_by', 'requested_at', 'resolved_at', 'created_at', 'updated_at']
        extra_kwargs = {
            'rma_number': {'required': False},
            'customer_org': {'required': False},
        }

    def create(self, validated_data):
        request = self.context.get('request')
        if not validated_data.get('rma_number'):
            validated_data['rma_number'] = generate_code('RMA', RMARequest, field_name='rma_number')
        if request:
            validated_data['requested_by'] = request.user
            if request.user.is_customer:
                validated_data['customer_org'] = request.user.organization
            elif not validated_data.get('customer_org') and request.user.organization:
                validated_data['customer_org'] = request.user.organization
        if not validated_data.get('customer_org'):
            raise serializers.ValidationError({'customer_org': 'Customer organization is required.'})
        return super().create(validated_data)


class RMATransitionSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=RMARequest.Status.choices)
    resolution_type = serializers.ChoiceField(
        choices=RMARequest.ResolutionType.choices, required=False, allow_blank=True
    )


class RepairPartUsageSerializer(serializers.ModelSerializer):
    part_number = serializers.CharField(source='spare_part.part_number', read_only=True)
    part_name = serializers.CharField(source='spare_part.name', read_only=True)

    class Meta:
        model = RepairPartUsage
        fields = ['id', 'repair_case', 'spare_part', 'part_number', 'part_name', 'quantity', 'unit_cost_snapshot']
        read_only_fields = ['id', 'unit_cost_snapshot']


class AddRepairPartSerializer(serializers.Serializer):
    spare_part = serializers.PrimaryKeyRelatedField(queryset=SparePart.objects.all())
    quantity = serializers.IntegerField(min_value=1)


class RepairCaseSerializer(serializers.ModelSerializer):
    rma_number = serializers.CharField(source='rma.rma_number', read_only=True)
    technician_email = serializers.EmailField(source='technician.email', read_only=True)
    part_usages = RepairPartUsageSerializer(many=True, read_only=True)

    class Meta:
        model = RepairCase
        fields = [
            'id', 'case_number', 'rma', 'rma_number', 'technician', 'technician_email',
            'diagnosis', 'repair_notes', 'labor_hours', 'repair_cost', 'status',
            'started_at', 'completed_at', 'part_usages', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {'case_number': {'required': False}}

    def create(self, validated_data):
        if not validated_data.get('case_number'):
            validated_data['case_number'] = generate_code('RPR', RepairCase, field_name='case_number')
        return super().create(validated_data)


class WarrantyClaimSerializer(serializers.ModelSerializer):
    customer_org_name = serializers.CharField(source='customer_org.name', read_only=True)
    rma_number = serializers.CharField(source='rma.rma_number', read_only=True)
    is_within_warranty = serializers.BooleanField(read_only=True)

    class Meta:
        model = WarrantyClaim
        fields = [
            'id', 'claim_number', 'customer_org', 'customer_org_name', 'project',
            'rma', 'rma_number', 'product_sku', 'serial_number',
            'purchase_date', 'warranty_expiry_date', 'is_within_warranty',
            'claim_amount', 'status', 'decision_notes', 'reviewed_by', 'reviewed_at',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'reviewed_by', 'reviewed_at', 'created_at', 'updated_at']
        extra_kwargs = {
            'claim_number': {'required': False},
            'customer_org': {'required': False},
        }

    def validate(self, attrs):
        purchase = attrs.get('purchase_date', getattr(self.instance, 'purchase_date', None))
        expiry = attrs.get('warranty_expiry_date', getattr(self.instance, 'warranty_expiry_date', None))
        if purchase and expiry and expiry < purchase:
            raise serializers.ValidationError({'warranty_expiry_date': 'Warranty expiry cannot precede purchase date.'})
        return attrs

    def create(self, validated_data):
        request = self.context.get('request')
        if not validated_data.get('claim_number'):
            validated_data['claim_number'] = generate_code(
                'WRN', WarrantyClaim, field_name='claim_number'
            )
        if request:
            if request.user.is_customer:
                validated_data['customer_org'] = request.user.organization
            elif not validated_data.get('customer_org') and request.user.organization:
                validated_data['customer_org'] = request.user.organization
        if not validated_data.get('customer_org'):
            raise serializers.ValidationError({'customer_org': 'Customer organization is required.'})
        return super().create(validated_data)


class WarrantyDecisionSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=[
            WarrantyClaim.Status.UNDER_REVIEW,
            WarrantyClaim.Status.APPROVED,
            WarrantyClaim.Status.PARTIALLY_APPROVED,
            WarrantyClaim.Status.REJECTED,
            WarrantyClaim.Status.PAID,
        ]
    )
    decision_notes = serializers.CharField(required=False, allow_blank=True, default='')


class EOLNoticeSerializer(serializers.ModelSerializer):
    project_code = serializers.CharField(source='project.code', read_only=True)
    issued_by_email = serializers.EmailField(source='issued_by.email', read_only=True)

    class Meta:
        model = EOLNotice
        fields = [
            'id', 'notice_number', 'title', 'project', 'project_code',
            'product_sku', 'description', 'last_time_buy_date', 'end_of_service_date',
            'replacement_sku', 'status', 'issued_by', 'issued_by_email',
            'published_at', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'issued_by', 'published_at', 'created_at', 'updated_at']
        extra_kwargs = {'notice_number': {'required': False}}

    def validate(self, attrs):
        ltb = attrs.get('last_time_buy_date', getattr(self.instance, 'last_time_buy_date', None))
        eos = attrs.get('end_of_service_date', getattr(self.instance, 'end_of_service_date', None))
        if ltb and eos and eos < ltb:
            raise serializers.ValidationError({'end_of_service_date': 'End of service date cannot precede last-time-buy date.'})
        return attrs

    def create(self, validated_data):
        if not validated_data.get('notice_number'):
            validated_data['notice_number'] = generate_code('EOL', EOLNotice, field_name='notice_number')
        request = self.context.get('request')
        if request:
            validated_data['issued_by'] = request.user
        return super().create(validated_data)

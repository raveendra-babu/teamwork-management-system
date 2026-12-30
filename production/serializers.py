from rest_framework import serializers

from common.utils import generate_code

from .models import Facility, ProductionLine, ProductionOutputLog, QualityInspection, WorkOrder


class FacilitySerializer(serializers.ModelSerializer):
    manager_email = serializers.EmailField(source='manager.email', read_only=True)
    line_count = serializers.IntegerField(source='lines.count', read_only=True)

    class Meta:
        model = Facility
        fields = [
            'id', 'code', 'name', 'location', 'city', 'country', 'timezone',
            'capacity_per_day', 'manager', 'manager_email', 'status', 'line_count',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ProductionLineSerializer(serializers.ModelSerializer):
    facility_code = serializers.CharField(source='facility.code', read_only=True)
    facility_name = serializers.CharField(source='facility.name', read_only=True)
    supervisor_email = serializers.EmailField(source='supervisor.email', read_only=True)

    class Meta:
        model = ProductionLine
        fields = [
            'id', 'facility', 'facility_code', 'facility_name', 'code', 'name',
            'line_type', 'capacity_per_hour', 'supervisor', 'supervisor_email',
            'status', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class WorkOrderSerializer(serializers.ModelSerializer):
    project_code = serializers.CharField(source='project.code', read_only=True)
    facility_code = serializers.CharField(source='facility.code', read_only=True)
    line_code = serializers.CharField(source='production_line.code', read_only=True)
    variance = serializers.IntegerField(read_only=True)
    attainment_percent = serializers.FloatField(read_only=True)
    yield_rate = serializers.FloatField(read_only=True)

    class Meta:
        model = WorkOrder
        fields = [
            'id', 'order_number', 'project', 'project_code', 'facility', 'facility_code',
            'production_line', 'line_code', 'product_sku', 'product_name',
            'planned_quantity', 'actual_quantity', 'scrap_quantity', 'rework_quantity',
            'variance', 'attainment_percent', 'yield_rate',
            'status', 'priority', 'planned_start', 'planned_end',
            'actual_start', 'actual_end', 'assigned_to', 'notes',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {'order_number': {'required': False}}

    def validate(self, attrs):
        start = attrs.get('planned_start', getattr(self.instance, 'planned_start', None))
        end = attrs.get('planned_end', getattr(self.instance, 'planned_end', None))
        if start and end and end < start:
            raise serializers.ValidationError({'planned_end': 'Planned end cannot precede planned start.'})
        line = attrs.get('production_line', getattr(self.instance, 'production_line', None))
        facility = attrs.get('facility', getattr(self.instance, 'facility', None))
        if line and facility and line.facility_id != facility.id:
            raise serializers.ValidationError(
                {'production_line': 'Selected production line does not belong to the chosen facility.'}
            )
        return attrs

    def create(self, validated_data):
        if not validated_data.get('order_number'):
            validated_data['order_number'] = generate_code('WO', WorkOrder, field_name='order_number')
        return super().create(validated_data)


class WorkOrderStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=WorkOrder.Status.choices)


class ProductionOutputLogSerializer(serializers.ModelSerializer):
    work_order_number = serializers.CharField(source='work_order.order_number', read_only=True)
    operator_email = serializers.EmailField(source='operator.email', read_only=True)

    class Meta:
        model = ProductionOutputLog
        fields = [
            'id', 'work_order', 'work_order_number', 'log_date', 'shift',
            'good_quantity', 'defect_quantity', 'downtime_minutes',
            'operator', 'operator_email', 'notes', 'created_at',
        ]
        read_only_fields = ['id', 'operator', 'created_at']


class LogOutputInputSerializer(serializers.Serializer):
    log_date = serializers.DateField()
    shift = serializers.ChoiceField(choices=ProductionOutputLog.Shift.choices, default=ProductionOutputLog.Shift.MORNING)
    good_quantity = serializers.IntegerField(min_value=0)
    defect_quantity = serializers.IntegerField(min_value=0, default=0)
    downtime_minutes = serializers.IntegerField(min_value=0, default=0)
    notes = serializers.CharField(required=False, allow_blank=True, default='')


class QualityInspectionSerializer(serializers.ModelSerializer):
    work_order_number = serializers.CharField(source='work_order.order_number', read_only=True)
    inspector_email = serializers.EmailField(source='inspector.email', read_only=True)
    pass_rate = serializers.SerializerMethodField()

    class Meta:
        model = QualityInspection
        fields = [
            'id', 'inspection_number', 'work_order', 'work_order_number',
            'production_line', 'inspection_type', 'inspector', 'inspector_email',
            'inspected_at', 'sample_size', 'passed_quantity', 'failed_quantity',
            'pass_rate', 'result', 'remarks', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {'inspection_number': {'required': False}}

    def get_pass_rate(self, obj):
        if obj.sample_size == 0:
            return 0.0
        return round((obj.passed_quantity / obj.sample_size) * 100, 2)

    def validate(self, attrs):
        sample = attrs.get('sample_size', getattr(self.instance, 'sample_size', 0))
        passed = attrs.get('passed_quantity', getattr(self.instance, 'passed_quantity', 0))
        failed = attrs.get('failed_quantity', getattr(self.instance, 'failed_quantity', 0))
        if passed + failed > sample:
            raise serializers.ValidationError('passed_quantity + failed_quantity cannot exceed sample_size.')
        return attrs

    def create(self, validated_data):
        if not validated_data.get('inspection_number'):
            validated_data['inspection_number'] = generate_code(
                'INS', QualityInspection, field_name='inspection_number'
            )
        request = self.context.get('request')
        if request and not validated_data.get('inspector'):
            validated_data['inspector'] = request.user
        return super().create(validated_data)

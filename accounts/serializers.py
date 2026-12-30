from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Organization, User, UserProfile
from .services import create_managed_user, register_customer_user


class OrganizationSerializer(serializers.ModelSerializer):
    user_count = serializers.IntegerField(source='users.count', read_only=True)

    class Meta:
        model = Organization
        fields = [
            'id', 'code', 'name', 'org_type', 'industry', 'contact_email',
            'phone', 'address', 'country', 'is_active', 'user_count',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['timezone', 'receive_email_alerts', 'avatar_url', 'bio']


class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(required=False)
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'first_name', 'last_name', 'full_name',
            'user_type', 'role', 'organization', 'organization_name',
            'phone', 'department', 'job_title', 'employee_id',
            'is_active', 'is_verified', 'profile', 'date_joined', 'last_login',
        ]
        read_only_fields = ['id', 'date_joined', 'last_login', 'user_type']

    def get_full_name(self, obj):
        return obj.get_full_name() or obj.username

    def update(self, instance, validated_data):
        profile_data = validated_data.pop('profile', None)
        role = validated_data.get('role')
        if role:
            validated_data['user_type'] = (
                User.UserType.INTERNAL if role in User.INTERNAL_ROLE_SET else User.UserType.CUSTOMER
            )
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if profile_data is not None:
            UserProfile.objects.update_or_create(user=instance, defaults=profile_data)
        return instance


class AdminCreateUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    profile = UserProfileSerializer(required=False)

    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'password', 'first_name', 'last_name',
            'role', 'organization', 'phone', 'department', 'job_title',
            'employee_id', 'is_active', 'is_verified', 'profile',
        ]
        extra_kwargs = {'username': {'required': False}}

    def create(self, validated_data):
        return create_managed_user(validated_data)


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    organization_code = serializers.CharField(write_only=True, required=False, allow_blank=True)
    organization_name = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = [
            'email', 'username', 'password', 'password_confirm',
            'first_name', 'last_name', 'phone', 'job_title',
            'organization_code', 'organization_name',
        ]
        extra_kwargs = {'username': {'required': False}}

    def validate(self, attrs):
        if attrs['password'] != attrs.pop('password_confirm'):
            raise serializers.ValidationError({'password_confirm': 'Passwords do not match.'})
        return attrs

    def create(self, validated_data):
        return register_customer_user(validated_data)


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('Current password is incorrect.')
        return value


class SelfUpdateUserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(required=False)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone', 'job_title', 'profile']

    def update(self, instance, validated_data):
        profile_data = validated_data.pop('profile', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if profile_data is not None:
            UserProfile.objects.update_or_create(user=instance, defaults=profile_data)
        return instance


class FactoryIQTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['email'] = user.email
        token['role'] = user.role
        token['user_type'] = user.user_type
        token['organization_id'] = user.organization_id
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = UserSerializer(self.user).data
        return data

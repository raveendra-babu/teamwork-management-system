from django.db import transaction

from .models import Organization, User, UserProfile


def ensure_unique_username(base_value):
    candidate = (base_value or 'user').split('@')[0][:120]
    if not User.objects.filter(username=candidate).exists():
        return candidate
    idx = 1
    while User.objects.filter(username=f'{candidate}{idx}').exists():
        idx += 1
    return f'{candidate}{idx}'


@transaction.atomic
def register_customer_user(validated_data):
    """
    Public self-registration creates a CUSTOMER user safely (preventing
    privilege escalation to internal staff roles).
    """
    password = validated_data.pop('password')
    org_code = validated_data.pop('organization_code', None)
    org_name = validated_data.pop('organization_name', None)

    organization = None
    if org_code:
        organization = Organization.objects.filter(
            code__iexact=org_code, org_type=Organization.OrgType.CUSTOMER, is_active=True
        ).first()
    if not organization and org_name:
        organization = Organization.objects.create(
            code=f'CUST-{Organization.objects.count() + 1:04d}',
            name=org_name,
            org_type=Organization.OrgType.CUSTOMER,
            contact_email=validated_data.get('email', ''),
        )

    username = validated_data.pop('username', None) or ensure_unique_username(validated_data['email'])
    user = User(
        username=username,
        user_type=User.UserType.CUSTOMER,
        role=User.Role.CUSTOMER_VIEWER,
        organization=organization,
        is_verified=False,
        **validated_data,
    )
    user.set_password(password)
    user.save()
    UserProfile.objects.get_or_create(user=user)
    return user


def create_managed_user(validated_data):
    """Admin-only creation supporting both internal and customer accounts."""
    password = validated_data.pop('password')
    profile_data = validated_data.pop('profile', None)
    if not validated_data.get('username'):
        validated_data['username'] = ensure_unique_username(validated_data['email'])
    role = validated_data.get('role', User.Role.CUSTOMER_VIEWER)
    validated_data['user_type'] = (
        User.UserType.INTERNAL if role in User.INTERNAL_ROLE_SET else User.UserType.CUSTOMER
    )
    user = User(**validated_data)
    user.set_password(password)
    user.full_clean()
    user.save()
    UserProfile.objects.update_or_create(user=user, defaults=profile_data or {})
    return user

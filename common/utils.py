from django.utils import timezone


def generate_code(prefix, model_cls, field_name='code', width=4):
    """Generate a sequential human-readable identifier like PRJ-2026-0001."""
    year = timezone.now().year
    full_prefix = f'{prefix}-{year}-'
    last = (
        model_cls.objects.filter(**{f'{field_name}__startswith': full_prefix})
        .order_by(f'-{field_name}')
        .values_list(field_name, flat=True)
        .first()
    )
    if last:
        try:
            seq = int(last.split('-')[-1]) + 1
        except (ValueError, IndexError):
            seq = model_cls.objects.count() + 1
    else:
        seq = 1
    return f'{full_prefix}{seq:0{width}d}'

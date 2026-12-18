from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import AccessRequest


def create_access_request(user, resource, permission_type, duration_days, reason=""):
    if not resource.permission_types.filter(pk=permission_type.pk).exists():
        raise ValidationError("نوع الصلاحية المختار غير متاح لهذا المورد.")

    existing = AccessRequest.objects.filter(
        user=user,
        resource=resource,
        permission_type=permission_type,
        status__in=['pending', 'approved']
    )
    for req in existing:
        if req.status == 'pending' or req.is_active():
            raise ValidationError("لديك بالفعل طلب قيد الانتظار أو صلاحية فعّالة لهذا المورد.")

    access_request = AccessRequest(
        user=user,
        resource=resource,
        permission_type=permission_type,
        duration_days=duration_days,
        reason=reason,
        status='pending'
    )
    access_request.full_clean()
    access_request.save()
    return access_request


def get_user_requests(user):
    return AccessRequest.objects.filter(user=user).select_related(
        'resource', 'permission_type'
    ).order_by('-requested_at')


def get_user_active_access(user):
    now = timezone.now()
    return AccessRequest.objects.filter(
        user=user,
        status='approved',
        expires_at__gt=now
    ).select_related('resource', 'permission_type')
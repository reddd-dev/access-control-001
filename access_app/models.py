from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class PermissionType(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Resource(models.Model):
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    permission_types = models.ManyToManyField(PermissionType, blank=True)

    def __str__(self):
        return self.name


class AccessRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('expired', 'Expired'),
        ('revoked', 'Revoked'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name='access_requests')
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE,
                                 related_name='access_requests')
    permission_type = models.ForeignKey(PermissionType, on_delete=models.CASCADE)
    reason = models.TextField(blank=True)
    duration_days = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(365)]
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    requested_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    def clean(self):
        # لا يجوز طلب نوع صلاحية غير متاح لهذا المورد
        if self.resource_id and self.permission_type_id:
            if not self.resource.permission_types.filter(pk=self.permission_type_id).exists():
                raise ValidationError("هذا النوع من الصلاحية غير متاح لهذا المورد")

    def is_active(self):
        # الصلاحية فعالة فقط إذا كانت موافَق عليها ولم ينتهِ وقتها
        return (self.status == 'approved'
                and self.expires_at is not None
                and self.expires_at > timezone.now())

    def __str__(self):
        return f"{self.user} -> {self.resource} ({self.status})"


class DecisionLog(models.Model):
    DECISION_CHOICES = [
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('revoked', 'Revoked'),
        ('expired', 'Expired'),
    ]

    request = models.ForeignKey(AccessRequest, on_delete=models.PROTECT,
                                related_name='decisions')
    admin = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                              null=True, blank=True)  # فارغ عند الانتهاء التلقائي
    decision = models.CharField(max_length=10, choices=DECISION_CHOICES)
    reason = models.TextField(blank=True)
    decided_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.request_id}: {self.decision}"
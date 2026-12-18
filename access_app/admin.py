from django.contrib import admin
from .models import PermissionType, Resource, AccessRequest, DecisionLog


@admin.register(PermissionType)
class PermissionTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description')
    search_fields = ('name',)
    filter_horizontal = ('permission_types',)


@admin.register(AccessRequest)
class AccessRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'resource', 'permission_type', 'duration_days', 'status', 'requested_at', 'expires_at')
    list_filter = ('status', 'resource', 'permission_type')
    search_fields = ('user__username', 'resource__name', 'reason')
    readonly_fields = ('requested_at',)


@admin.register(DecisionLog)
class DecisionLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'request', 'admin', 'decision', 'decided_at')
    list_filter = ('decision',)
    readonly_fields = ('decided_at',)
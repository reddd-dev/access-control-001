from django.contrib import admin
from .models import Resource, PermissionType, AccessRequest, DecisionLog

admin.site.register(Resource)
admin.site.register(PermissionType)
admin.site.register(AccessRequest)
admin.site.register(DecisionLog) 
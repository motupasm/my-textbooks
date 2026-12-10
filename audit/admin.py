
from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):

    list_display = (
        "action",
        "actor",
        "entity_type",
        "entity_id",
        "created_at",
    )

    list_filter = ("action", "created_at")

    search_fields = (
        "actor__username",
        "entity_type",
        "entity_id",
        "description",
    )

    readonly_fields = (
        "id",
        "actor",
        "action",
        "description",
        "entity_type",
        "entity_id",
        "metadata",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return request.user.is_active and request.user.is_staff

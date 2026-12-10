
from django.contrib import admin

from .models import Borrowing, ReturnEvent, ConditionAssessment


class ReadOnlyAdmin(admin.ModelAdmin):

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return request.user.is_active and request.user.is_staff


@admin.register(Borrowing)
class BorrowingAdmin(ReadOnlyAdmin):
    list_display = (
        "book_copy",
        "enrollment",
        "issued_by",
        "issued_at",
        "due_date",
        "closed_at",
        "is_overdue",
    )

    list_filter = ("issued_at", "due_date")

    search_fields = (
        "book_copy__copy_code",
        "enrollment__student__learner_reference",
        "enrollment__student__first_name",
        "enrollment__student__surname",
    )

    readonly_fields = ("issued_at", "closed_at")


@admin.register(ReturnEvent)
class ReturnEventAdmin(ReadOnlyAdmin):
    list_display = (
        "borrowing",
        "received_by",
        "returned_at",
    )

    search_fields = (
        "borrowing__book_copy__copy_code",
        "borrowing__enrollment__student__learner_reference",
    )

    readonly_fields = ("returned_at",)


@admin.register(ConditionAssessment)
class ConditionAssessmentAdmin(ReadOnlyAdmin):
    list_display = (
        "borrowing",
        "stage",
        "condition",
        "assessed_by",
        "assessed_at",
    )

    list_filter = ("stage", "condition")

    search_fields = (
        "borrowing__book_copy__copy_code",
        "borrowing__enrollment__student__learner_reference",
    )

    readonly_fields = ("assessed_at",)

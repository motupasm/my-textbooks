from django.contrib import admin

from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        "learner_reference",
        "first_name",
        "surname",
        "is_active",
    )

    search_fields = (
        "learner_reference",
        "first_name",
        "surname",
    )

    list_filter = ("is_active",)

    readonly_fields = ("learner_reference", "created_at", "updated_at")

from django.contrib import admin
from .models import AcademicYear, Grade, SchoolClass, Enrollment


@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ("year", "start_date", "end_date", "is_active")
    list_filter = ("is_active",)
    ordering = ("-year",)


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ("name", "level")
    ordering = ("level",)


@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    list_display = ("name", "grade", "academic_year")
    list_filter = ("grade", "academic_year")
    search_fields = ("name",)


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "academic_year",
        "school_class",
        "status",
        "enrolled_at",
    )
    list_filter = ("academic_year", "school_class", "status")
    search_fields = (
        "student__learner_reference",
        "student__first_name",
        "student__surname",
    )
    autocomplete_fields = ("student",)

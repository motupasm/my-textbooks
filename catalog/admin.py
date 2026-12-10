
from django.contrib import admin

from .models import Subject, Book,BookCopy
from .services import create_book,create_book_copy


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "created_at")
    search_fields = ("name", "code")
    ordering = ("name",)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = (
        "book_code",
        "title",
        "isbn",
        "edition",
        "publisher",
        "subject",
        "grade",
        "created_at",
    )

    search_fields = (
        "book_code",
        "title",
        "isbn",
        "subject__name",
        "grade__name",
    )

    list_filter = ("subject", "grade")
    ordering = ("title",)

    def save_model(self, request, obj, form, change):
        if change:
            super().save_model(request, obj, form, change)
            return

        # Create new books through our service.
        created_book = create_book(
            title=obj.title,
            subject=obj.subject,
            grade=obj.grade,
            isbn=obj.isbn,
            edition=obj.edition,
            publisher=obj.publisher,
        )

        # Keep Django Admin's object in sync with the created record.
        obj.pk = created_book.pk
        obj.book_number = created_book.book_number
        obj.book_code = created_book.book_code
        obj._state.adding = False
        obj._state.db = created_book._state.db
        
    def get_readonly_fields(self, request, obj=None):
        if obj is None:
            return ("book_number", "book_code")

        return (
            "book_number",
            "book_code",
            "subject",
            "grade",
        )



@admin.register(BookCopy)
class BookCopyAdmin(admin.ModelAdmin):
    list_display = (
        "copy_code",
        "book",
        "status",
        "acquired_at",
        "created_at",
    )

    search_fields = (
        "copy_code",
        "book__title",
        "book__book_code",
    )

    list_filter = (
        "status",
        "book__subject",
        "book__grade",
    )

    ordering = ("book__title", "copy_number")

    def get_fields(self, request, obj=None):
        if obj is None:
            # Fields shown when registering a new physical copy.
            return ("book", "acquired_at")

        # Fields shown when viewing an existing copy.
        return (
            "book",
            "copy_number",
            "copy_code",
            "status",
            "acquired_at",
            "created_at",
            "updated_at",
        )

    def get_readonly_fields(self, request, obj=None):
        if obj is None:
            return ()

        # Existing copy identifiers and status cannot be
        # changed manually through the Admin.
        return (
            "book",
            "copy_number",
            "copy_code",
            "status",
            "created_at",
            "updated_at",
        )

    def save_model(self, request, obj, form, change):
        if change:
            super().save_model(request, obj, form, change)
            return

        created_copy = create_book_copy(
            book=obj.book,
            acquired_at=obj.acquired_at,
        )

        obj.pk = created_copy.pk
        obj.copy_number = created_copy.copy_number
        obj.copy_code = created_copy.copy_code
        obj._state.adding = False
        obj._state.db = created_copy._state.db
    def has_delete_permission(self, request, obj=None):
        return False


from django.utils import timezone

from circulation.models import Borrowing


def get_overdue_borrowings():
    today = timezone.localdate()

    return (
        Borrowing.objects
        .filter(
            closed_at__isnull=True,
            due_date__lt=today,
        )
        .select_related(
            "enrollment__student",
            "enrollment__academic_year",
            "enrollment__school_class",
            "book_copy__book",
            "issued_by",
        )
        .order_by("due_date")
    )
def get_outstanding_borrowings():
    return (
        Borrowing.objects
        .filter(closed_at__isnull=True)
        .select_related(
            "enrollment__student",
            "enrollment__academic_year",
            "enrollment__school_class",
            "book_copy__book",
            "issued_by",
        )
        .order_by("due_date")
    )